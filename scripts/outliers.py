#!/usr/bin/env python3
"""Cross-engine outlier table: for every judged case where an engine is not PASS
(WRONG_VALUE / WRONG_ERROR / ERROR / CRASH / TIMEOUT), list which other engines
matched the expected value.  A failure that at least one other independent engine
gets right (and that is not contested / not dialect-dependent) is a candidate bug.
Writes results/outliers.json.  ironcalc-0.9.1-py and hyperformula-3.5.0 default are
not counted as independent second engines (same core as ironcalc-0.9.1 / fullprec)."""
import collections, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "driver"))
import run as D  # noqa: E402
DEP = {"ironcalc-0.9.1-py": "ironcalc-0.9.1", "hyperformula-3.5.0": "hyperformula-3.5.0-fullprec"}
rows = {}
for f in sorted(glob.glob(os.path.join(ROOT, "results", "*.summary.json"))):
    name = json.load(open(f))["name"]
    rows[name] = {r["id"]: r for r in map(json.loads, open(f.replace(".summary.json", ".jsonl")))}
cases = {c["id"]: c for c in D.load_cases(["cases/*.jsonl"])}
out = []
for eng, rr in rows.items():
    for cid, r in rr.items():
        if r["status"] not in ("WRONG_VALUE", "WRONG_ERROR", "ERROR", "CRASH", "TIMEOUT"):
            continue
        c = cases[cid]
        agree = []
        for other, orr in rows.items():
            if other == eng or DEP.get(other) == eng or DEP.get(eng) == other:
                continue
            o = orr.get(cid)
            got = o["got"] if o else None
            if o is None:  # other engine judged a different basis for this group; use its answer anyway
                key = D.group_key(c)
                for x in orr.values():
                    if D.group_key({"formula": x["formula"], "cells": x.get("cells") or {}}) == key:
                        got = x["got"]; break
            if isinstance(got, dict) and D.match(c["expected"], got, c["tol"])[0]:
                agree.append(other)
        out.append({"engine": eng, "id": cid, "basis": c["basis"], "function": c["function"], "formula": c["formula"],
                    "cells": c.get("cells") or {}, "status": r["status"], "expected": c["expected"], "got": r["got"],
                    "rel_err": r.get("rel_err"), "others_matching_expected": agree})
json.dump(out, open(os.path.join(ROOT, "results", "outliers.json"), "w"), indent=0)
print(len(out), "non-pass rows;", sum(1 for o in out if o["others_matching_expected"]), "with >=1 other engine matching expected")
