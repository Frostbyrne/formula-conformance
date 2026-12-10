#!/usr/bin/env python3
"""Post-process results/<impl>.jsonl (driver run with --all) into
results/rescored.json: pass rates under every basis ordering, plus per-function
failure tables used by findings/CLASSIFICATION.md.

Each engine answered each unique formula once; that answer is re-matched against
every case in the formula group, so the same answers can be judged under the
'excel', 'openformula' and 'own' (exact-first) orderings."""
import collections, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "driver"))
import run as D  # noqa: E402

cases = D.load_cases(["cases/*.jsonl"])
groups = collections.OrderedDict()
for c in cases:
    groups.setdefault(D.group_key(c), []).append(c)

def rescore(got_by_key, order):
    fam = collections.defaultdict(collections.Counter)
    for key, members in groups.items():
        if key not in got_by_key:
            continue
        bases = {c["basis"] for c in members}
        primary = next((b for b in order if b in bases), None)
        for c in members:
            if c["basis"] != primary:
                continue
            others = [(o["basis"], o["expected"], o["tol"]) for o in members if o is not c]
            others += [(a["basis"], a["expected"], c["tol"]) for a in c.get("alt") or []]
            st, _, _ = D.classify(c, got_by_key[key], others)
            fam[c["family"]][st] += 1
            fam["all"][st] += 1
    return {f: dict(v) for f, v in fam.items()}

out = {}
for f in sorted(glob.glob(os.path.join(ROOT, "results", "*.summary.json"))):
    s = json.load(open(f))
    rows = [json.loads(l) for l in open(f.replace(".summary.json", ".jsonl"))]
    got = {}
    for r in rows:
        got[D.group_key({"formula": r["formula"], "cells": r.get("cells") or {}})] = r["got"]
    e = {"impl": s["impl"], "dialect": s["dialect"], "answered_groups": len(got)}
    for name, order in D.ORDER.items():
        e["order_" + name] = rescore(got, order)
    # per-function status tables (claimed-dialect judging = driver rows)
    fn = collections.defaultdict(collections.Counter)
    for r in rows:
        fn[r["function"]][r["status"]] += 1
    e["functions"] = {k: dict(v) for k, v in sorted(fn.items())}
    e["unsupported_functions"] = sorted(k for k, v in fn.items() if v.get("UNSUPPORTED", 0) and v.get("PASS", 0) == 0
                                        and v.get("WRONG_VALUE", 0) == 0)
    out[s["name"]] = e
json.dump(out, open(os.path.join(ROOT, "results", "rescored.json"), "w"), indent=1)

def pr(c):
    n = sum(c.values()); return f"{c.get('PASS',0)}/{n} ({100*c.get('PASS',0)/n:.0f}%)" if n else "-"
fams = D.FAMILIES + ["all"]
L = []
for name, order in D.ORDER.items():
    L += [f"### Judged with the '{name}' basis order ({' > '.join(order)})", "",
          "| engine | claimed dialect | " + " | ".join(fams) + " |", "|---|---|" + "---|" * len(fams)]
    for k, e in out.items():
        L.append(f"| {k} | {e['dialect']} | " + " | ".join(pr(e['order_' + name].get(f, {})) for f in fams) + " |")
    L.append("")
open(os.path.join(ROOT, "results", "rescored.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L))
