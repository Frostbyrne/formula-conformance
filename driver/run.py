#!/usr/bin/env python3
"""Conformance driver.

Runs every engine configuration registered in harness/*/impls.json against
cases/*.jsonl and classifies each result.

impls.json (list, or {"impls": [...]}) entries:
  {"name": "formulas-1.2.8",              # results/<name>.jsonl
   "cmd": ["python3", "harness.py", "--engine", "x"],   # argv; run under `nice -n 19`
   "cwd": "."                              # optional, relative to the impls.json directory
   "timeout": 120,                         # optional, seconds per batch
   "batch": 500}                           # optional, cases per eval request (<= 2000)

Categories
  PASS          matches the expected value of the case judged for this engine's dialect
  WRONG_VALUE   value of the right type but outside tolerance (rel_err reported), or wrong type
  WRONG_ERROR   error type differs, or error where a value is expected, or value where an error is expected
  UNSUPPORTED   engine returned #NAME? where something else was expected
  DIALECT_DIFF  does not match the judged basis but matches another basis for the same formula
                (e.g. excel-documented vs exact) or a documented alternative
  CONTESTED     the judged case is flagged contested in the oracle; `matched` says which candidate(s) it hit
  ERROR         harness returned "err:..." (harness/library failure, not a spreadsheet error value)
  CRASH         harness died / produced unparsable output for this case (after bisection retries)
  TIMEOUT       no answer within the timeout (after bisection retries)

Judged basis per dialect (first one present in the formula's group wins):
  excel       : excel-documented, exact, openformula
  openformula : openformula, exact, excel-documented
  own / other : exact, openformula, excel-documented
"""
import argparse
import collections
import glob
import json
import math
import os
import selectors
import signal
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORDER = {
    "excel": ["excel-documented", "exact", "openformula"],
    "openformula": ["openformula", "exact", "excel-documented"],
    "own": ["exact", "openformula", "excel-documented"],
}
STATUSES = ["PASS", "WRONG_VALUE", "WRONG_ERROR", "UNSUPPORTED", "DIALECT_DIFF", "CONTESTED", "ERROR", "CRASH", "TIMEOUT"]
FAMILIES = ["stats", "financial", "rounding", "date", "text", "numeric"]


# ------------------------------------------------------------------ cases
def load_cases(patterns):
    rows = []
    for pat in patterns:
        for f in sorted(glob.glob(os.path.join(ROOT, pat))):
            with open(f, encoding="utf-8") as fh:
                for line in fh:
                    line = line.strip()
                    if line:
                        rows.append(json.loads(line))
    return rows


def group_key(c):
    return c["formula"] + "\x00" + json.dumps(c.get("cells") or {}, sort_keys=True)


# ------------------------------------------------------------------ matching
def match(exp, got, tol):
    """exp: {"t","v"}; got: {"t","v"}.  Returns (ok, rel_err)."""
    if not isinstance(got, dict) or "t" not in got:
        return False, None
    et, gt = exp["t"], got["t"]
    if et == "e":
        if gt != "e":
            return False, None
        return (exp["v"] == "Error" or exp["v"] == got.get("v")), None
    if gt != et:
        return False, None
    if et == "n":
        try:
            g = float(got["v"])
        except (TypeError, ValueError):
            return False, None
        e = float(exp["v"])
        if math.isnan(g) or math.isinf(g):
            return False, None
        d = abs(g - e)
        rel = d / abs(e) if e != 0 else (0.0 if d == 0 else math.inf)
        lim = max(float(tol.get("abs", 0.0) or 0.0), float(tol.get("rel", 0.0) or 0.0) * abs(e))
        return d <= lim, rel
    return exp["v"] == got.get("v"), None


def classify(case, got, others):
    """others: list of (label, expected, tol) alternatives for DIALECT_DIFF / CONTESTED."""
    if isinstance(got, str):
        if got.startswith("TIMEOUT"):
            return "TIMEOUT", None, None
        if got.startswith("CRASH"):
            return "CRASH", None, None
        return "ERROR", None, None
    if not isinstance(got, dict) or "t" not in got:
        return "ERROR", None, None
    ok, rel = match(case["expected"], got, case["tol"])
    if case.get("contested"):
        hits = []
        if ok:
            hits.append(case["basis"])
        for label, exp, tol in others:
            if match(exp, got, tol)[0]:
                hits.append(label)
        return "CONTESTED", rel, sorted(set(hits)) or ["none"]
    if ok:
        return "PASS", rel, None
    if got["t"] == "e" and got.get("v") == "#NAME?" and not (case["expected"]["t"] == "e" and case["expected"]["v"] == "#NAME?"):
        return "UNSUPPORTED", None, None
    hits = [label for label, exp, tol in others if match(exp, got, tol)[0]]
    if hits:
        return "DIALECT_DIFF", rel, sorted(set(hits))
    exp = case["expected"]
    if exp["t"] == "e" or got["t"] == "e":
        return "WRONG_ERROR", None, None
    return "WRONG_VALUE", rel, None


# ------------------------------------------------------------------ harness process
class Harness:
    def __init__(self, cmd, cwd, timeout):
        self.cmd, self.cwd, self.timeout = cmd, cwd, timeout
        self.p = None
        self.buf = b""

    def start(self):
        self.p = subprocess.Popen(["nice", "-n", "19"] + list(self.cmd), cwd=self.cwd, stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, start_new_session=True)
        self.buf = b""

    def stop(self):
        if self.p and self.p.poll() is None:
            try:
                self.p.stdin.close()
            except Exception:
                pass
            try:
                self.p.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.kill()
        self.p = None

    def kill(self):
        # kill only the process group this driver created for this harness
        if self.p and self.p.poll() is None:
            try:
                os.killpg(self.p.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            self.p.wait()
        self.p = None

    def request(self, obj, timeout=None):
        if self.p is None or self.p.poll() is not None:
            self.start()
        data = (json.dumps(obj, ensure_ascii=True) + "\n").encode()
        try:
            self.p.stdin.write(data)
            self.p.stdin.flush()
        except (BrokenPipeError, OSError):
            self.kill()
            return "CRASH: broken pipe"
        deadline = time.time() + (timeout or self.timeout)
        sel = selectors.DefaultSelector()
        sel.register(self.p.stdout, selectors.EVENT_READ)
        try:
            while b"\n" not in self.buf:
                left = deadline - time.time()
                if left <= 0:
                    self.kill()
                    return "TIMEOUT"
                if not sel.select(timeout=left):
                    continue
                chunk = os.read(self.p.stdout.fileno(), 1 << 20)
                if not chunk:
                    self.kill()
                    return "CRASH: EOF"
                self.buf += chunk
        finally:
            sel.close()
        line, self.buf = self.buf.split(b"\n", 1)
        try:
            return json.loads(line)
        except json.JSONDecodeError:
            self.kill()
            return "CRASH: bad JSON"


def eval_batch(h, items, timeout, depth=0):
    """items: list of (formula, cells).  Returns list of results; bisects on failure."""
    resp = h.request({"op": "eval", "cases": [{"formula": f, "cells": c} for f, c in items]},
                     timeout=timeout if len(items) > 1 else min(timeout, 30))
    if isinstance(resp, dict) and isinstance(resp.get("r"), list) and len(resp["r"]) == len(items):
        return resp["r"]
    why = resp if isinstance(resp, str) else "CRASH: malformed response"
    if len(items) == 1:
        return [why]
    mid = len(items) // 2
    return eval_batch(h, items[:mid], timeout, depth + 1) + eval_batch(h, items[mid:], timeout, depth + 1)


# ------------------------------------------------------------------ main
def load_impls(pattern):
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, pattern))):
        d = os.path.dirname(f)
        with open(f, encoding="utf-8") as fh:
            j = json.load(fh)
        for it in (j["impls"] if isinstance(j, dict) else j):
            it = dict(it)
            it["cwd"] = os.path.normpath(os.path.join(d, it.get("cwd", ".")))
            it["source"] = os.path.relpath(f, ROOT)
            out.append(it)
    return out


def run_impl(impl, cases, groups, args):
    safe = "".join(ch if ch.isalnum() or ch in "-_." else "_" for ch in impl["name"])
    recorded = None
    if args.rejudge:
        with open(os.path.join(args.out, f"{safe}.summary.json"), encoding="utf-8") as f:
            info = json.load(f)
        with open(os.path.join(args.out, f"{safe}.jsonl"), encoding="utf-8") as f:
            recorded = {group_key(r): r["got"] for r in map(json.loads, f)}
    else:
        h = Harness(impl["cmd"], impl["cwd"], impl.get("timeout", args.timeout))
        info = h.request({"op": "info"}, timeout=120)
        if not isinstance(info, dict):
            h.kill()
            return {"name": impl["name"], "error": f"info failed: {info}"}
    dialect = info.get("dialect", "own")
    order = ORDER.get(dialect, ORDER["own"])
    # select judged cases
    judged = []
    for key, members in groups.items():
        bases = {c["basis"] for c in members}
        primary = next((b for b in order if b in bases), None)
        for c in members:
            if c["basis"] == primary:
                judged.append((key, c))
    keys = sorted({k for k, _ in judged})
    if args.limit:
        keys = keys[:args.limit]
        ks = set(keys)
        judged = [(k, c) for k, c in judged if k in ks]
    results = {}
    if recorded is not None:
        missing = [k for k in keys if k not in recorded]
        if missing:
            return {"name": impl["name"], "error": f"rejudge: {len(missing)} formulas have no recorded answer; run the engine"}
        results = recorded
    batch = min(int(impl.get("batch", args.batch)), 2000)
    t0 = time.time()
    for i in range(0, len(keys) if recorded is None else 0, batch):
        chunk = keys[i:i + batch]
        items = [(groups[k][0]["formula"], groups[k][0].get("cells") or {}) for k in chunk]
        res = eval_batch(h, items, impl.get("timeout", args.timeout))
        for k, r in zip(chunk, res):
            results[k] = r
    if recorded is None:
        h.stop()
        elapsed = time.time() - t0
    else:
        elapsed = info["seconds"]
    # classify
    rows = []
    counts = collections.Counter()
    fam_counts = collections.defaultdict(collections.Counter)
    basis_counts = collections.defaultdict(collections.Counter)
    fn_fail = collections.Counter()
    contested_hits = collections.Counter()
    for k, c in judged:
        got = results.get(k)
        others = []
        for o in groups[k]:
            if o is c:
                continue
            others.append((o["basis"], o["expected"], o["tol"]))
        for a in c.get("alt") or []:
            others.append((a["basis"], a["expected"], c["tol"]))
        st, rel, hit = classify(c, got, others)
        counts[st] += 1
        fam_counts[c["family"]][st] += 1
        basis_counts[c["basis"]][st] += 1
        if st not in ("PASS", "CONTESTED"):
            fn_fail[(c["family"], c["function"], st)] += 1
        if st == "CONTESTED":
            contested_hits[",".join(hit)] += 1
        row = {"id": c["id"], "family": c["family"], "function": c["function"], "formula": c["formula"],
               "basis": c["basis"], "status": st, "expected": c["expected"], "got": got}
        if c.get("cells"):
            row["cells"] = c["cells"]
        if rel is not None and st != "PASS":
            row["rel_err"] = rel if math.isfinite(rel) else "inf"
        if hit:
            row["matched"] = hit
        rows.append(row)
    os.makedirs(args.out, exist_ok=True)
    kept = [r for r in rows if r["status"] != "PASS" or args.all]
    with open(os.path.join(args.out, f"{safe}.jsonl"), "w", encoding="utf-8") as f:
        for r in kept[:args.cap]:
            f.write(json.dumps(r, ensure_ascii=True) + "\n")
    summary = {"name": impl["name"], "impl": info.get("impl"), "dialect": dialect, "source": impl["source"],
               "judged": len(judged), "unique_formulas": len(keys), "seconds": round(elapsed, 1),
               "counts": dict(counts), "by_family": {f: dict(v) for f, v in fam_counts.items()},
               "by_basis": {b: dict(v) for b, v in basis_counts.items()},
               "contested_matched": dict(contested_hits),
               "top_failures": [{"family": a, "function": b, "status": s, "n": n} for (a, b, s), n in fn_fail.most_common(40)],
               "rows_written": min(len(kept), args.cap), "rows_truncated": max(0, len(kept) - args.cap)}
    with open(os.path.join(args.out, f"{safe}.summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=1)
    return summary


def write_summary_md(summaries, path, ncases):
    L = ["# Conformance summary", "",
         f"Cases loaded: {ncases}. Each cell is PASS / judged (judged = cases of the basis selected for the engine's dialect;",
         "CONTESTED cases are counted in the denominator but never as PASS). See driver/run.py for category definitions.", ""]
    ok = [s for s in summaries if "counts" in s]
    if ok:
        L.append("| engine | dialect | " + " | ".join(FAMILIES) + " | all |")
        L.append("|---|---|" + "---|" * (len(FAMILIES) + 1))
        for s in ok:
            cells = []
            for fam in FAMILIES:
                c = s["by_family"].get(fam, {})
                n = sum(c.values())
                cells.append(f"{c.get('PASS', 0)}/{n}" if n else "-")
            n = sum(s["counts"].values())
            cells.append(f"{s['counts'].get('PASS', 0)}/{n}")
            L.append(f"| {s['name']} ({s.get('impl')}) | {s['dialect']} | " + " | ".join(cells) + " |")
        L += ["", "## Status totals", "", "| engine | " + " | ".join(STATUSES) + " |", "|---|" + "---|" * len(STATUSES)]
        for s in ok:
            L.append(f"| {s['name']} | " + " | ".join(str(s["counts"].get(x, 0)) for x in STATUSES) + " |")
        L += ["", "## Engine x family x status", ""]
        for s in ok:
            L.append(f"### {s['name']}")
            L.append("")
            L.append("| family | " + " | ".join(STATUSES) + " |")
            L.append("|---|" + "---|" * len(STATUSES))
            for fam in FAMILIES:
                c = s["by_family"].get(fam)
                if c:
                    L.append(f"| {fam} | " + " | ".join(str(c.get(x, 0)) for x in STATUSES) + " |")
            if s.get("top_failures"):
                L.append("")
                L.append("Top non-PASS functions: " + "; ".join(f"{t['function']} {t['status']} x{t['n']}" for t in s["top_failures"][:12]))
            if s.get("contested_matched"):
                L.append("")
                L.append("Contested cases matched: " + "; ".join(f"{k}: {v}" for k, v in sorted(s["contested_matched"].items())))
            L.append("")
    bad = [s for s in summaries if "counts" not in s]
    if bad:
        L += ["## Engines that failed to start", ""] + [f"- {s['name']}: {s['error']}" for s in bad]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--impls", default="harness/*/impls.json", help="glob relative to repo root")
    ap.add_argument("--cases", nargs="*", default=["cases/*.jsonl"])
    ap.add_argument("--only", nargs="*", help="impl names to run")
    ap.add_argument("--family", nargs="*", help="restrict to these families")
    ap.add_argument("--timeout", type=float, default=120.0)
    ap.add_argument("--batch", type=int, default=500)
    ap.add_argument("--cap", type=int, default=5000, help="max rows per results/<impl>.jsonl")
    ap.add_argument("--all", action="store_true", help="also write PASS rows")
    ap.add_argument("--rejudge", action="store_true",
                    help="re-classify the answers recorded in --out (written with --all) against the current cases; runs no engine")
    ap.add_argument("--limit", type=int, default=0, help="only the first N unique formulas (smoke test)")
    ap.add_argument("--out", default=os.path.join(ROOT, "results"))
    args = ap.parse_args()
    if args.rejudge:
        if args.family or args.limit:
            ap.error("--rejudge needs the full case set")
        args.all = True
    cases = load_cases(args.cases)
    if args.family:
        cases = [c for c in cases if c["family"] in set(args.family)]
    groups = collections.OrderedDict()
    for c in cases:
        groups.setdefault(group_key(c), []).append(c)
    impls = load_impls(args.impls)
    if args.only:
        impls = [i for i in impls if i["name"] in set(args.only)]
    if not impls:
        print("no impls found for", args.impls, file=sys.stderr)
    summaries = []
    for impl in impls:
        print(f"[run] {impl['name']} ...", file=sys.stderr, flush=True)
        try:
            s = run_impl(impl, cases, groups, args)
        except Exception as ex:  # never let one engine stop the run
            s = {"name": impl["name"], "error": f"driver exception: {ex!r}"}
        summaries.append(s)
        print(json.dumps({k: s.get(k) for k in ("name", "impl", "dialect", "counts", "error")}), file=sys.stderr, flush=True)
    os.makedirs(args.out, exist_ok=True)
    # merge with existing summaries for impls not run this time
    allsum = {s["name"]: s for s in summaries}
    for f in glob.glob(os.path.join(args.out, "*.summary.json")):
        try:
            j = json.load(open(f, encoding="utf-8"))
            allsum.setdefault(j["name"], j)
        except Exception:
            pass
    write_summary_md(list(allsum.values()), os.path.join(args.out, "SUMMARY.md"), len(cases))


if __name__ == "__main__":
    main()
