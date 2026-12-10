#!/usr/bin/env python3
"""Generate cases/exact_*.jsonl and cases/excel_documented.jsonl."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction  # noqa: E402
from decimal import Decimal  # noqa: E402

from common import Writer, num, b  # noqa: E402
import exact_stats, exact_fin, exact_round, exact_date, exact_text, excel_documented  # noqa: E402

NUMERIC_MODEL = ("numeric model: ODF 1.2 Part 2 does not impose one (§3.3 HOST-PRECISION-AS-SHOWN note); "
                 "mathematically exact decimal value given, IEEE-754 binary64 evaluation in `alt`")


def numeric(w):
    cit = "exact decimal arithmetic on the formula's literals (fractions)"
    w.add("numeric", "+", "=1.333+1.225-1.333-1.225", num(0.0), basis="exact", citation=cit, contested=NUMERIC_MODEL,
          alt=[{"basis": "ieee754", "expected": num(1.333 + 1.225 - 1.333 - 1.225), "why": "left-to-right binary64"}])
    w.add("numeric", "+", "=A1+B1=A1", b(False), basis="exact", citation=cit, cells={"A1": 1.2e200, "B1": 1e100},
          contested=NUMERIC_MODEL, alt=[{"basis": "ieee754", "expected": b(True), "why": "1e100 is below half an ulp of 1.2e200"}])
    v = Fraction(Decimal("2.2250738585072E-308")) / 4
    w.add("numeric", "/", "=2.2250738585072E-308/4", num(float(v)), basis="exact", citation=cit,
          contested="result is subnormal; IEEE-754 gradual underflow gives this value, engines that flush to zero give 0",
          tol={"rel": 1e-12, "abs": 1e-320})
    w.add("numeric", "literal", "=1234567890876543", num(1234567890876543.0), basis="exact", citation=cit,
          note="16-digit integer, exactly representable in binary64", tol={"rel": 0.0, "abs": 0.0})
    w.add("numeric", "VALUE", '=VALUE("1234567890876543")', num(1234567890876543.0), basis="exact",
          citation="ODF 1.2 Part 2 §6.13.34 VALUE; exact (representable)", tol={"rel": 0.0, "abs": 0.0})
    w.add("numeric", "+", "=0.1+0.2", num(0.1 + 0.2), basis="exact", citation="IEEE-754 binary64 sum of the parsed literals",
          note="0.30000000000000004 in binary64; exact-decimal 0.3 differs by 1 ulp, within 1e-12 rel either way")


def main():
    stats = Writer("exact_stats.jsonl", "ex")
    exact_stats.gen(stats)
    fin = Writer("exact_financial.jsonl", "ex")
    exact_fin.gen(fin)
    rnd = Writer("exact_rounding.jsonl", "ex")
    exact_round.gen(rnd)
    dat = Writer("exact_date.jsonl", "ex")
    exact_date.gen(dat)
    txt = Writer("exact_text.jsonl", "ex")
    exact_text.gen(txt)
    nm = Writer("exact_numeric.jsonl", "ex")
    numeric(nm)
    xl = Writer("excel_documented.jsonl", "xl")
    excel_documented.gen(xl)
    out = {}
    for w in (stats, fin, rnd, dat, txt, nm, xl):
        out[os.path.basename(w.path)] = w.save()
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
