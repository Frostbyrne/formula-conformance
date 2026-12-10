#!/usr/bin/env python3
"""Oracle self-test / cross-checks (no spreadsheet engine involved).

A. 'exact' rows that carry a second independent computation (SciPy for the
   distributions; explicit cash-flow sums / Horner / bisection for the
   financial closed forms and root finders): report max relative
   disagreement per function and every row above 1e-12.
B. OpenFormula spec test values vs an independent recomputation with the
   same mpmath / fractions / datetime routines used for the 'exact' basis
   (only rows built from literals and whitelisted functions).  Disagreements
   beyond the spec row's own tolerance are listed; with --annotate they are
   written back into cases/openformula.jsonl as contested (key xcheck).
C. Formulas present in both 'exact' and 'excel-documented': list where the
   two bases differ (the dialect points).

usage: crosscheck.py [--annotate]
"""
import ast
import collections
import datetime as dt
import json
import math
import os
import re
import sys
from fractions import Fraction as Q

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mpmath as mp  # noqa: E402

import exact_stats as S  # noqa: E402
import exact_fin as FN  # noqa: E402
import exact_round as R  # noqa: E402
import exact_date as DT  # noqa: E402
from common import CASES, ROOT  # noqa: E402

mp.mp.dps = 50


def load(name):
    p = os.path.join(CASES, name)
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


# ------------------------------------------------------------------ mini evaluator
def _b(x):
    return bool(x)


def _date(y, m, d):
    return mp.mpf(DT.ser(DT.date_of(int(y), int(m), int(d))))


def _d(x):
    return DT.from_ser(int(x))


def bin_dist(k, n, p, cum):
    return mp.mpf(float(S.binom(int(k), int(n), float(p), _b(cum))))


FUNCS = {
    "NORMDIST": lambda x, m, s, c: mp.ncdf((x - m) / s) if _b(c) else mp.npdf((x - m) / s) / s,
    "NORMSDIST": lambda z: mp.ncdf(z),
    "LEGACY_NORMSDIST": lambda z: mp.ncdf(z),
    "NORMINV": lambda p, m, s: m + s * S.norm_inv(float(p)),
    "NORMSINV": lambda p: S.norm_inv(float(p)),
    "LEGACY_NORMSINV": lambda p: S.norm_inv(float(p)),
    "ERF": lambda a, b=None: mp.erf(a) if b is None else mp.erf(b) - mp.erf(a),
    "ERFC": lambda x: mp.erfc(x),
    "GAMMALN": lambda x: mp.loggamma(x),
    "BINOMDIST": bin_dist,
    "CHISQDIST": lambda x, k, c=True: (mp.mpf(0) if x < 0 else (S.chi_cdf(x, int(k)) if _b(c) else S.chi_pdf(x, int(k)))),
    "LEGACY_CHIDIST": lambda x, k: S.chi_sf(x, int(k)) if x > 0 else mp.mpf(1),
    "CHISQINV": lambda p, k: S.chi_inv(float(p), int(k)),
    "LEGACY_CHIINV": lambda p, k: S.chi_inv(float(p), int(k), True),
    "TDIST": lambda x, df, tails: (tails * S.t_sf(x, int(df))),
    "EXPONDIST": lambda x, l, c: mp.mpf(0) if x < 0 else ((1 - mp.exp(-l * x)) if _b(c) else l * mp.exp(-l * x)),
    "POISSON": lambda k, l, c: (sum(mp.exp(-l) * l ** i / mp.factorial(i) for i in range(int(k) + 1)) if _b(c)
                                else mp.exp(-l) * l ** int(k) / mp.factorial(int(k))),
    "ROUND": lambda x, d=0: mp.mpf(float(R.round_away(Q(float(x)), int(d)))),
    "ROUNDUP": lambda x, d=0: mp.mpf(float(R.round_up(Q(float(x)), int(d)))),
    "ROUNDDOWN": lambda x, d=0: mp.mpf(float(R.round_down(Q(float(x)), int(d)))),
    "TRUNC": lambda x, d=0: mp.mpf(float(R.round_down(Q(float(x)), int(d)))),
    "INT": lambda x: mp.floor(x),
    "MROUND": lambda a, b: mp.mpf(float(R.mround_of(Q(float(a)), Q(float(b))))),
    "PV": lambda r, n, p, fv=0, t=0: mp.mpf(float(FN.pv_cf(float(r), int(n), float(p), float(fv), float(t)))),
    "FV": lambda r, n, p, pv=0, t=0: mp.mpf(float(FN.fv_cf(float(r), int(n), float(p), float(pv), float(t)))),
    "PMT": lambda r, n, pv, fv=0, t=0: mp.mpf(float(FN.pmt_cf(float(r), int(n), float(pv), float(fv), float(t)))),
    "NPV": lambda r, *v: mp.mpf(float(FN.npv_exact(float(r), [float(x) for x in v]))),
    "DATE": _date,
    "DAYS": lambda a, b: mp.mpf(int(a) - int(b)),
    "YEARFRAC": lambda a, b, basis=0: mp.mpf(float(DT.yearfrac(_d(a), _d(b), int(basis)))),
    "DAYS360": lambda a, b, m=0: mp.mpf(DT.days360(_d(a), _d(b), int(bool(m)))),
    "EDATE": lambda a, k: mp.mpf(DT.ser(DT.add_months(_d(a), int(k)))),
    "EOMONTH": lambda a, k: mp.mpf(DT.ser(DT.eomonth(_d(a), int(k)))),
    "WEEKDAY": lambda a, t=1: mp.mpf(DT.weekday(_d(a), int(t))),
    "WEEKNUM": lambda a, m=1: mp.mpf(DT.weeknum(_d(a), int({150: 21}.get(int(m), int(m))))),
    "ISOWEEKNUM": lambda a: mp.mpf(_d(a).isocalendar()[1]),
    "NETWORKDAYS": lambda a, b, h=None: mp.mpf(DT.networkdays(_d(a), _d(b), [] if h is None else [_d(h)])),
    "YEAR": lambda a: mp.mpf(_d(a).year), "MONTH": lambda a: mp.mpf(_d(a).month), "DAY": lambda a: mp.mpf(_d(a).day),
    "ABS": lambda x: abs(x),
}


class Unsupported(Exception):
    pass


def to_py(f):
    s = f[1:] if f.startswith("=") else f
    if '"' in s or "{" in s or re.search(r"(?<![A-Za-z_])[A-Z]{1,3}\d+(?![\d(A-Za-z_])", s):
        raise Unsupported("strings/arrays/references")
    s = re.sub(r"\bTRUE\(\)", "True", s)
    s = re.sub(r"\bFALSE\(\)", "False", s)
    s = re.sub(r"\bTRUE\b", "True", s)
    s = re.sub(r"\bFALSE\b", "False", s)
    s = re.sub(r"([A-Z][A-Z0-9]*)\.([A-Z])", r"\1_\2", s)
    s = re.sub(r"(\d+(?:\.\d+)?(?:[Ee][+-]?\d+)?)\s*%", r"(\1/100)", s)
    s = s.replace("^", "**").replace("<>", "!=")
    s = re.sub(r"(?<![<>=!])=(?!=)", "==", s)
    return s


def ev(node):
    if isinstance(node, ast.Expression):
        return ev(node.body)
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool):
            return node.value
        if isinstance(node.value, (int, float)):
            return mp.mpf(float(node.value))
        raise Unsupported("const")
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        v = ev(node.operand)
        return -v if isinstance(node.op, ast.USub) else v
    if isinstance(node, ast.BinOp):
        a, b = ev(node.left), ev(node.right)
        op = type(node.op)
        if op is ast.Add:
            return a + b
        if op is ast.Sub:
            return a - b
        if op is ast.Mult:
            return a * b
        if op is ast.Div:
            return a / b
        if op is ast.Pow:
            return a ** b
        raise Unsupported("op")
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        a, b = ev(node.left), ev(node.comparators[0])
        op = type(node.ops[0])
        return {ast.Eq: a == b, ast.NotEq: a != b, ast.Lt: a < b, ast.Gt: a > b, ast.LtE: a <= b, ast.GtE: a >= b}[op]
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        fn = FUNCS.get(node.func.id)
        if fn is None:
            raise Unsupported("function " + node.func.id)
        args = [ev(a) for a in node.args]
        return fn(*args)
    raise Unsupported(type(node).__name__)


def mini_eval(formula):
    tree = ast.parse(to_py(formula), mode="eval")
    return ev(tree)


def within(exp, val, tol):
    e = float(exp)
    v = float(val)
    lim = max(tol.get("abs", 0) or 0, (tol.get("rel", 0) or 0) * abs(e))
    return abs(v - e) <= lim, (abs(v - e) / abs(e) if e else abs(v - e))


def compatible(a, b, tol):
    """Do two expectations agree (a judged with tolerance tol)?  'Error' matches any error."""
    if a["t"] == "e" and b["t"] == "e":
        return a["v"] == b["v"] or "Error" in (a["v"], b["v"])
    if a["t"] != b["t"]:
        return False
    if a["t"] == "n":
        return within(a["v"], b["v"], tol)[0]
    return a["v"] == b["v"]


def third_check(r):
    """Third independent evaluation for rows where the second method disagreed."""
    if r["function"].startswith("GAMMALN"):
        x = float(re.search(r"\(([^)]*)\)", r["formula"]).group(1))
        with mp.workdps(80):
            v = mp.log(mp.gamma(mp.mpf(x)))
        return "log(gamma(x)) at 80 digits = %s -> agrees with the expected value: %s" % (
            mp.nstr(v, 17), abs(float(v) - r["expected"]["v"]) <= 1e-15 * abs(r["expected"]["v"]))
    return None


# ------------------------------------------------------------------ main
def main():
    annotate = "--annotate" in sys.argv
    exact = []
    for f in sorted(os.listdir(CASES)):
        if f.startswith("exact_"):
            exact += load(f)
    of = load("openformula.jsonl")
    xl = load("excel_documented.jsonl")
    rep = {"A": {}, "B": {}, "C": []}
    L = ["# Oracle cross-check report", "", "Generated by oracle/crosscheck.py; no spreadsheet engine involved.", ""]

    # A
    per = collections.defaultdict(list)
    for r in exact:
        c = r.get("crosscheck")
        if c and c.get("value") is not None:
            per[(r["function"], c["method"])].append((c["rel_diff"], r))
    L += ["## A. Exact references vs an independent second method", "",
          "| function | second method | rows | max rel diff | rows > 1e-12 |", "|---|---|---|---|---|"]
    flagged = []
    for (fn, meth), lst in sorted(per.items()):
        mx = max(d for d, _ in lst)
        nb = [r for d, r in lst if d > 1e-12]
        flagged += [(d, r) for d, r in lst if d > 1e-12]
        L.append(f"| {fn} | {meth} | {len(lst)} | {mx:.2e} | {len(nb)} |")
        rep["A"][f"{fn} | {meth}"] = {"rows": len(lst), "max_rel": mx, "over_1e-12": len(nb)}
    if flagged:
        L += ["", "Rows where the second method disagrees by more than 1e-12 (the mpmath/fractions value is kept; "
              "the disagreement is attributed after a third check where noted):", ""]
        for d, r in sorted(flagged, key=lambda t: -t[0]):
            t3 = third_check(r)
            L.append(f"- `{r['formula']}` exact={r['expected']['v']!r} second={r['crosscheck']['value']!r} rel={d:.2e}"
                     + (f"; third check: {t3}" if t3 else ""))
    n_xc = sum(len(v) for v in per.values())
    L += ["", f"Rows with a second method: {n_xc}; disagreeing > 1e-12: {len(flagged)}.", ""]

    # B
    L += ["## B. OpenFormula spec test values vs independent recomputation", ""]
    checked = 0
    dis = []
    unsup = collections.Counter()
    for r in of:
        if r["expected"]["t"] not in ("n", "b") or r.get("cells"):
            continue
        try:
            v = mini_eval(r["formula"])
        except Unsupported as ex:
            unsup[str(ex).split()[0]] += 1
            continue
        except SyntaxError:
            checked += 1
            dis.append((r, None, "formula is syntactically malformed in the spec (unbalanced parentheses or similar)"))
            continue
        except (ZeroDivisionError, ValueError, OverflowError, TypeError, KeyError) as ex:
            v = ex
        checked += 1
        if isinstance(v, Exception):
            dis.append((r, None, f"recomputation raised {type(v).__name__}"))
            continue
        if r["expected"]["t"] == "b":
            if not isinstance(v, bool) or v != r["expected"]["v"]:
                dis.append((r, v, "logical differs"))
            continue
        if isinstance(v, bool) or isinstance(v, mp.mpc):
            dis.append((r, v, "type differs"))
            continue
        ok, rel = within(r["expected"]["v"], v, r["tol"])
        if not ok:
            dis.append((r, float(v), f"rel diff {rel:.2e} exceeds the row tolerance"))
    L.append(f"Rows recomputed: {checked}; disagreements: {len(dis)}.")
    L.append("")
    if dis:
        L += ["| id | formula | spec value | recomputed | note |", "|---|---|---|---|---|"]
        for r, v, why in dis:
            L.append(f"| {r['id']} | `{r['formula']}` | {r['expected']['v']} | {v} | {why} |")
    rep["B"] = {"checked": checked, "disagreements": [{"id": r["id"], "formula": r["formula"], "spec": r["expected"]["v"],
                                                       "recomputed": (v if not isinstance(v, (mp.mpf,)) else float(v)) if v is not None else None,
                                                       "why": why} for r, v, why in dis]}
    L.append("")
    # C
    L += ["## C. Dialect points: same formula, exact vs excel-documented differ", "",
          "| formula | exact | excel-documented | exact contested? |", "|---|---|---|---|"]
    ex_by = {(r["formula"], json.dumps(r["cells"], sort_keys=True)): r for r in exact}
    for r in xl:
        k = (r["formula"], json.dumps(r["cells"], sort_keys=True))
        e_ = ex_by.get(k)
        if e_ and not compatible(r["expected"], e_["expected"], r["tol"]):
            L.append(f"| `{r['formula']}` | {e_['expected']['v']} | {r['expected']['v']} | {'yes' if e_.get('contested') else 'no'} |")
            rep["C"].append({"formula": r["formula"], "exact": e_["expected"], "excel": r["expected"], "exact_contested": bool(e_.get("contested"))})
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    with open(os.path.join(ROOT, "results", "crosscheck.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    with open(os.path.join(ROOT, "results", "crosscheck.json"), "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=1, default=str)
    print(json.dumps({"A_rows": n_xc, "A_over_1e-12": len(flagged), "B_checked": checked, "B_disagree": len(dis),
                      "C_dialect_points": len(rep["C"])}))
    if annotate and dis:
        ids = {r["id"]: (v, why) for r, v, why in dis}
        p = os.path.join(CASES, "openformula.jsonl")
        rows = load("openformula.jsonl")
        with open(p, "w", encoding="utf-8") as f:
            for r in rows:
                if r["id"] in ids:
                    v, why = ids[r["id"]]
                    r["xcheck"] = {"recomputed": float(v) if isinstance(v, mp.mpf) else (v if isinstance(v, (bool, float, int)) else None), "why": why}
                    if not r.get("contested"):
                        r["contested"] = "spec test value disagrees with independent exact recomputation (oracle/crosscheck.py): " + why
                f.write(json.dumps(r, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
