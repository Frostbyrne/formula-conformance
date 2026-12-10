"""Exact references for rounding functions.

Inputs are the IEEE-754 doubles the formula literals denote; the operation is
applied *exactly* to that binary value (fractions.Fraction), then the result
is rounded to the nearest double.  Semantics are ODF 1.2 Part 2 §6.17.

Where the decimal literal is an exact tie (e.g. 2.675) but its double is not,
the 'exact' value differs from the decimal-display answer Excel documents;
those rows are flagged contested (numeric model unspecified: ODF 1.2 Part 2
§3.3 HOST-PRECISION-AS-SHOWN note: "This does not impose a particular numeric
model") and carry the decimal answer in `alt`.
"""
from decimal import Decimal
from fractions import Fraction as Q
import math

from common import num, e

ANY_ERR = e("Error")
CIT = "ODF 1.2 Part 2 §6.17.%s %s semantics applied exactly (fractions) to the binary64 input"
SEC = {"CEILING": "1", "INT": "2", "FLOOR": "3", "MROUND": "4", "ROUND": "5", "ROUNDDOWN": "6", "ROUNDUP": "7", "TRUNC": "8"}
CONTESTED_BIN = ("binary-vs-decimal: the decimal literal is a tie/boundary but its binary64 value is not; "
                 "ODF does not fix the numeric model; Excel rounds the 15-digit decimal representation")


def floor_q(x):
    return Q(math.floor(x))


def round_away(x, d):
    s = Q(10) ** d
    y = x * s
    r = floor_q(abs(y) + Q(1, 2))
    return (r if y >= 0 else -r) / s


def round_up(x, d):
    s = Q(10) ** d
    y = abs(x * s)
    r = Q(math.ceil(y))
    return (r if x >= 0 else -r) / s


def round_down(x, d):
    s = Q(10) ** d
    y = abs(x * s)
    r = Q(math.floor(y))
    return (r if x >= 0 else -r) / s


def dec(lit_, fn, d):
    """Same operation on the *decimal* value of the literal."""
    x = Q(Decimal(lit_))
    return fn(x, d)


def mround_of(a, b):
    """ODF §6.17.4: nearest multiple of b; on a tie the greater one."""
    if b == 0:
        return Q(0)
    k = a / b
    lo, hi = math.floor(k) * b, math.ceil(k) * b
    da, db = abs(a - lo), abs(a - hi)
    if da < db:
        return lo
    if db < da:
        return hi
    return max(lo, hi)


def ceiling_of(n, s):
    """ODF §6.17.1, mode omitted: smallest multiple of s that is >= n."""
    if n == 0 or s == 0:
        return Q(0)
    s_ = abs(s)
    return Q(math.ceil(n / s_)) * s_


def floor_of(n, s):
    if n == 0 or s == 0:
        return Q(0)
    s_ = abs(s)
    return Q(math.floor(n / s_)) * s_


def gen(w):
    fam = "rounding"

    def add(fn, formula, valq, alt_dec=None, contested=None, note=None, err=False):
        if err:
            exp = ANY_ERR
        else:
            exp = num(float(valq))
        alt = None
        if alt_dec is not None and float(alt_dec) != float(valq):
            alt = [{"basis": "decimal", "expected": num(float(alt_dec)),
                    "why": "operation applied to the decimal value of the literal"}]
            contested = contested or CONTESTED_BIN
        w.add(fam, fn, formula, exp, basis="exact", citation=CIT % (SEC[fn], fn),
              method="fractions.Fraction on binary64 input", alt=alt, contested=contested, note=note)

    round_cases = [("2.5", 0), ("-2.5", 0), ("0.5", 0), ("1.5", 0), ("-0.5", 0), ("5.5", 0), ("0.125", 2), ("0.375", 2),
                   ("-0.125", 2), ("2.675", 2), ("1.005", 2), ("1.015", 2), ("2.15", 1), ("0.285", 2), ("4.35", 1),
                   ("-1.475", 2), ("8.345", 2), ("1234.5678", -2), ("-50.55", -2), ("21.5", -1), ("626.3", -3),
                   ("1.98", -1), ("2.149", 1), ("0.1", 20), ("1E+300", -299), ("123.456", -5), ("0.49999999999999994", 0),
                   ("1.45", 1), ("1.55", 1), ("2.5E-5", 5), ("-2.5E-5", 5), ("3.14159265358979", 10)]
    for lt, d in round_cases:
        x = Q(float(lt))
        add("ROUND", f"=ROUND({lt},{d})", round_away(x, d), dec(lt, round_away, d),
            note="0.49999999999999994 is the largest double below 0.5: naive floor(x+0.5) gives 1" if lt.startswith("0.4999") else None)
    for lt, d in [("3.2", 0), ("-3.2", 0), ("3.14159", 3), ("31415.92654", -2), ("1.1", 1), ("0.3", 1), ("2.2", 1), ("76.9", 0),
                  ("-0.0001", 2), ("4.0000000001", 0), ("1E-300", 0)]:
        x = Q(float(lt))
        add("ROUNDUP", f"=ROUNDUP({lt},{d})", round_up(x, d), dec(lt, round_up, d))
    for lt, d in [("3.2", 0), ("-3.2", 0), ("3.14159", 3), ("-3.14159", 1), ("31415.92654", -2), ("2.3", 1), ("0.7", 1),
                  ("4.35", 2), ("76.9", 0), ("1.9999999999", 0)]:
        x = Q(float(lt))
        add("ROUNDDOWN", f"=ROUNDDOWN({lt},{d})", round_down(x, d), dec(lt, round_down, d))
    for lt, d in [("8.9", 0), ("-8.9", 0), ("0.45", 2), ("4.35", 2), ("-4.35", 2), ("123.456", -1), ("1E+20", 0), ("0.29", 2)]:
        x = Q(float(lt))
        add("TRUNC", f"=TRUNC({lt},{d})", round_down(x, d), dec(lt, round_down, d))
    for lt in ["8.9", "-8.9", "-0.5", "1E+15", "-1E-300"]:
        x = Q(float(lt))
        add("INT", f"=INT({lt})", floor_q(x))

    # MROUND: ODF tie rule = greater multiple; no sign constraint in ODF
    for a, b_ in [("10", "3"), ("-10", "-3"), ("1.3", "0.2"), ("2.5", "1"), ("7.5", "5"), ("-2.5", "-1"), ("5", "-2"),
                  ("-10", "3"), ("0", "5"), ("6.05", "0.1"), ("1E+20", "7")]:
        A, B = Q(float(a)), Q(float(b_))
        v = mround_of(A, B)
        vd = mround_of(Q(Decimal(a)), Q(Decimal(b_)))
        add("MROUND", f"=MROUND({a},{b_})", v, vd)
    # CEILING / FLOOR, two-argument, ODF mode omitted
    for n, s_ in [("2.5", "1"), ("-2.5", "-2"), ("1.5", "0.1"), ("0.234", "0.01"), ("4.3", "0.1"), ("-4.3", "-0.1"),
                  ("10", "3"), ("0", "5"), ("7", "0"), ("2.000000001", "1")]:
        N, S = Q(float(n)), Q(float(s_))
        add("CEILING", f"=CEILING({n},{s_})", ceiling_of(N, S), ceiling_of(Q(Decimal(n)), Q(Decimal(s_))))
    for n, s_ in [("2.5", "1"), ("-2.5", "-2"), ("1.5", "0.1"), ("0.234", "0.01"), ("4.3", "0.1"), ("-4.3", "-0.1"),
                  ("10", "3"), ("0", "5")]:
        N, S = Q(float(n)), Q(float(s_))
        add("FLOOR", f"=FLOOR({n},{s_})", floor_of(N, S), floor_of(Q(Decimal(n)), Q(Decimal(s_))))
    w.add(fam, "CEILING", "=CEILING(-2.5,2)", num(-2.0), basis="exact",
          citation=CIT % ("1", "CEILING") + "; mixed signs violate the ODF constraint",
          contested="ODF §6.17.1 constraint (same sign) is violated; mathematical ceiling to a multiple of 2 is -2, which Excel also documents",
          method="fractions")
