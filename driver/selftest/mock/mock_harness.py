#!/usr/bin/env python3
"""Mock engine for driver self-test only (answers from the oracle, with deliberate faults).
NOT a spreadsheet engine; never registered under harness/."""
import glob, json, os, sys, time, zlib

mode = sys.argv[1]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
pref = {"exact": ["exact", "openformula", "excel-documented"], "excel": ["excel-documented", "exact", "openformula"],
        "broken": ["exact", "openformula", "excel-documented"], "of": ["openformula", "exact", "excel-documented"]}[mode]
table = {}
for f in glob.glob(os.path.join(ROOT, "cases", "*.jsonl")):
    for line in open(f, encoding="utf-8"):
        c = json.loads(line)
        k = c["formula"] + "\0" + json.dumps(c.get("cells") or {}, sort_keys=True)
        table.setdefault(k, {}).setdefault(c["basis"], c["expected"])
dialect = {"exact": "own", "excel": "excel", "broken": "own", "of": "openformula"}[mode]
for line in sys.stdin:
    req = json.loads(line)
    if req["op"] == "info":
        print(json.dumps({"impl": f"mock-{mode} 0", "dialect": dialect}), flush=True)
        continue
    out = []
    for c in req["cases"]:
        k = c["formula"] + "\0" + json.dumps(c.get("cells") or {}, sort_keys=True)
        ent = table.get(k, {})
        exp = next((ent[b] for b in pref if b in ent), {"t": "e", "v": "#NAME?"})
        exp = dict(exp)
        if exp["t"] == "e" and exp["v"] == "Error":
            exp["v"] = "#VALUE!"
        if mode == "broken":
            h = zlib.crc32(k.encode())
            if c["formula"] == "=ROUND(2.5,0)":
                time.sleep(100)
            if c["formula"] == "=ROUND(-2.5,0)":
                sys.exit(3)
            if "excel-documented" in ent and "exact" in ent and h % 2 == 0:
                exp = dict(ent["excel-documented"])   # -> DIALECT_DIFF when judged on 'exact'
            elif exp["t"] == "e" and h % 3 == 0:
                exp = {"t": "e", "v": "#DIV/0!"}       # -> WRONG_ERROR (unless the case accepts any error)
            elif h % 7 == 0 and exp["t"] == "n":
                exp["v"] = exp["v"] * (1 + 1e-6) + 1e-9
            elif h % 11 == 0:
                exp = {"t": "e", "v": "#NAME?"}
            elif h % 13 == 0:
                exp = "err:mock library failure"
        out.append(exp)
    print(json.dumps({"r": out}), flush=True)
