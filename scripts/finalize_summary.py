#!/usr/bin/env python3
"""Append the multi-basis matrix (results/rescored.md) and the bug classification counts to the
driver-written results/SUMMARY.md.  Run after driver/run.py, scripts/analyze.py and scripts/make_findings.py."""
import collections, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(ROOT, "results", "SUMMARY.md")
s = open(p).read().split("\n## Judged under every basis order")[0].rstrip() + "\n"
bugs = json.load(open(os.path.join(ROOT, "findings", "bugs.json")))
tri = json.load(open(os.path.join(ROOT, "findings", "verification", "tracker_triage.json")))
by = collections.defaultdict(collections.Counter)
for b in bugs:
    by[b["engine"]][tri[b["id"]]["status"]] += 1
for b in json.load(open(os.path.join(ROOT, "findings", "verification", "added_engines.json"))):
    by[b["engine"]][b["status"]] += 1
L = ["", "## Judged under every basis order", "",
     "The same answers re-judged under each dialect's basis order (`scripts/analyze.py`; `results/rescored.json`).", "",
     open(os.path.join(ROOT, "results", "rescored.md")).read().rstrip(), "",
     "## Verified candidate bugs per engine (findings/CLASSIFICATION.md)", "",
     "| engine | NEW | PARTLY KNOWN | KNOWN | UNCONFIRMED |", "|---|---|---|---|---|"]
for e, c in by.items():
    L.append(f"| {e} | {c['NEW']} | {c['PARTLY KNOWN']} | {c['KNOWN']} | {c['UNCONFIRMED']} |")
open(p, "w").write(s + "\n".join(L) + "\n")
