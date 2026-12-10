#!/usr/bin/env python3
"""Combine findings/verification/<engine>.latest.json (verify_js.js / verify_py.py --all runs)
into findings/verification/SECOND_ENGINE.md: for each bug item, which *other* engines
return the expected (exact / documented) value.  ironcalc counts once (Node binding only)."""
import glob, json, os, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = os.path.join(ROOT, "findings", "verification")
bugs = {b["id"]: b for b in json.load(open(os.path.join(ROOT, "findings", "bugs.json")))}
res = collections.defaultdict(dict)   # (bug, formula) -> engine -> row
for f in sorted(glob.glob(os.path.join(V, "*.latest.json"))):
    eng = os.path.basename(f).split(".")[0]
    for r in json.load(open(f))["rows"]:
        res[(r["bug"], r["formula"])][eng] = r
L = ["# Second-engine check", "",
     "For every bug item: the value the reporting engine returns on its latest release, and the other",
     "engines that return the expected value for the same formula (same run, fresh installs).", "",
     "| bug | formula | expected | reported engine got | other engines matching expected | reproduces on latest |", "|---|---|---|---|---|---|"]
summary = {}
for bid, b in bugs.items():
    owners = [b["engine"]] + b.get("shared_with", [])
    for it in b["items"]:
        rows = res.get((bid, it["xl"]), {})
        own = [rows[o] for o in owners if o in rows]
        got = "; ".join(f"{o}: {json.dumps(rows[o]["got"], ensure_ascii=True)[:80]}" for o in owners if o in rows)
        others = sorted(e for e, r in rows.items() if e not in owners and r["matches_expected"])
        repro = all(not r["matches_expected"] for r in own) if own else None
        summary.setdefault(bid, []).append({"formula": it["xl"], "others": others, "reproduces": repro})
        exp = json.dumps(it["expect"]["v"], ensure_ascii=True)
        L.append(f"| {bid} | `{it['xl']}` | {exp} | {got.replace('|', '/')} | {', '.join(others) or '-'} | {'yes' if repro else ('NO' if repro is False else 'n/a')} |")
open(os.path.join(V, "SECOND_ENGINE.md"), "w").write("\n".join(L) + "\n")
json.dump(summary, open(os.path.join(V, "second_engine.json"), "w"), indent=1)
weak = {k: v for k, v in summary.items() if not any(x["others"] for x in v)}
print("bugs:", len(summary), "| without any second engine agreeing:", sorted(weak))
print("not reproducing:", sorted(k for k, v in summary.items() if any(x["reproduces"] is False for x in v)))
