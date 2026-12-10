#!/usr/bin/env python3
"""Write cases/INDEX.md: case counts per family x basis, per function, and the contested list."""
import collections, glob, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CASES  # noqa: E402

rows = []
for f in sorted(glob.glob(os.path.join(CASES, "*.jsonl"))):
    for l in open(f, encoding="utf-8"):
        if l.strip():
            r = json.loads(l)
            r["_file"] = os.path.basename(f)
            rows.append(r)
fb = collections.Counter((r["family"], r["basis"]) for r in rows)
fams = sorted({r["family"] for r in rows})
bases = ["exact", "openformula", "excel-documented"]
L = ["# Case index", "", f"Total cases: {len(rows)}", "", "| family | " + " | ".join(bases) + " | total |", "|---|" + "---|" * (len(bases) + 1)]
for fam in fams:
    L.append(f"| {fam} | " + " | ".join(str(fb[(fam, b)]) for b in bases) + f" | {sum(fb[(fam, b)] for b in bases)} |")
L.append("| **all** | " + " | ".join(str(sum(fb[(f, b)] for f in fams)) for b in bases) + f" | {len(rows)} |")
con = [r for r in rows if r.get("contested")]
L += ["", f"Contested cases: {len(con)} (judged as CONTESTED, never PASS/FAIL; the matched candidate is reported).", ""]
fn = collections.Counter((r["family"], r["function"], r["basis"]) for r in rows)
L += ["## Cases per function", "", "| family | function | basis | n |", "|---|---|---|---|"]
for (a, b, c), n in sorted(fn.items()):
    L.append(f"| {a} | {b} | {c} | {n} |")
L += ["", "## Contested points", "", "| id | formula | judged expected | alternatives | reason |", "|---|---|---|---|---|"]
for r in con:
    alts = "; ".join(f"{a['basis']}: {a['expected']['v']!r}" for a in r.get("alt") or [])
    L.append(f"| {r['id']} | `{r['formula']}` | {r['expected']['v']!r} | {alts} | {r['contested']} |".replace("\n", " "))
with open(os.path.join(CASES, "INDEX.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(L) + "\n")
print(json.dumps({"total": len(rows), "contested": len(con),
                  "family_basis": {f"{a}/{b}": n for (a, b), n in sorted(fb.items())}}, indent=1))
