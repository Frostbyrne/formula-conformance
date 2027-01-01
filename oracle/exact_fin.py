"""Exact references for financial functions.

Closed forms are evaluated in exact rational arithmetic (fractions) on the
double inputs; iterative functions (RATE, IRR, XIRR) are solved with mpmath at
60 digits and *independently* re-solved by bisection on a different
formulation for the cross-check.  Sign conventions follow ODF 1.2 Part 2
§6.12 (identical to Excel's).
"""
import datetime as dt
from fractions import Fraction as Q

import mpmath as mp

from common import num, e, TOL_ITER

mp.mp.dps = 60
ANY_ERR = e("Error")
EPOCH = dt.date(1899, 12, 30)


def ser(y, m, d):
    return (dt.date(y, m, d) - EPOCH).days


def lit(x):
    r = repr(float(x))
    if r.endswith(".0"):
        r = r[:-2]
    return r.replace("e-0", "E-").replace("e+", "E+").replace("e-", "E-")


def rel(a, b):
    if isinstance(a, dict):
        a = a["v"]
    a, b = float(a), float(b)
    if a == b:
        return 0.0
    return abs(a - b) / max(abs(a), abs(b), 1e-300)


def q(x):
    return Q(float(x))


# ---- closed forms (exact rationals; nper integer) -----------------------
def fv_cf(r, n, pmt, pv, t):
    r, pmt, pv, t = q(r), q(pmt), q(pv), q(t)
    if r == 0:
        return -(pv + pmt * n)
    g = (1 + r) ** n
    return -(pv * g + pmt * (1 + r * t) * (g - 1) / r)


def pv_cf(r, n, pmt, fv, t):
    r, pmt, fv, t = q(r), q(pmt), q(fv), q(t)
    if r == 0:
        return -(fv + pmt * n)
    g = (1 + r) ** n
    return -(fv + pmt * (1 + r * t) * (g - 1) / r) / g


def pmt_cf(r, n, pv, fv, t):
    r, pv, fv, t = q(r), q(pv), q(fv), q(t)
    if r == 0:
        return -(fv + pv) / n
    g = (1 + r) ** n
    return -(fv + pv * g) * r / ((1 + r * t) * (g - 1))


# ---- explicit cash-flow sums (second method, mpmath) -------------------
def pv_sum(r, n, pmt, fv, t):
    r = mp.mpf(r)
    s = sum(mp.mpf(pmt) / (1 + r) ** (k + (0 if t else 1)) for k in range(n))
    return -(s + mp.mpf(fv) / (1 + r) ** n)


def fv_sum(r, n, pmt, pv, t):
    r = mp.mpf(r)
    s = sum(mp.mpf(pmt) * (1 + r) ** (n - k - (0 if t else 1)) for k in range(n))
    return -(s + mp.mpf(pv) * (1 + r) ** n)


def pmt_sum(r, n, pv, fv, t):
    r = mp.mpf(r)
    ann = sum(1 / (1 + r) ** (k + (0 if t else 1)) for k in range(n))
    return -(mp.mpf(pv) + mp.mpf(fv) / (1 + r) ** n) / ann


def npv_exact(r, vals):
    r = q(r)
    return sum(q(v) / (1 + r) ** (i + 1) for i, v in enumerate(vals))


def npv_horner(r, vals):
    r = mp.mpf(r)
    acc = mp.mpf(0)
    for v in reversed(vals):
        acc = (acc + v) / (1 + r)
    return acc


# ---- root finding --------------------------------------------------------
def irr_roots(vals):
    """All real IRRs > -1: roots x of sum v_i x^i with x = 1/(1+r) in (0, inf)."""
    coeffs = [mp.mpf(v) for v in reversed(vals)]  # highest power first
    while coeffs and coeffs[0] == 0:
        coeffs.pop(0)
    roots = mp.polyroots(coeffs, maxsteps=500, extraprec=400)
    out = []
    for z in roots:
        if abs(mp.im(z)) < mp.mpf(10) ** -30 and mp.re(z) > 0:
            out.append(1 / mp.re(z) - 1)
    out.sort()
    ded = []
    for r in out:
        if not ded or abs(r - ded[-1]) > mp.mpf(10) ** -12 * max(1, abs(r)):
            ded.append(r)
    return ded


def bisect(f, a, b, it=500):
    a, b = mp.mpf(a), mp.mpf(b)
    fa = f(a)
    for _ in range(it):
        m = (a + b) / 2
        fm = f(m)
        if fm == 0:
            return m
        if (fm > 0) == (fa > 0):
            a, fa = m, fm
        else:
            b = m
        if b - a < mp.mpf(10) ** -45 * max(1, abs(m)):
            break
    return (a + b) / 2


def rate_solve(n, pmt, pv, fv, t, guess=0.1):
    pmt, pv, fv = mp.mpf(pmt), mp.mpf(pv), mp.mpf(fv)

    def f(r):
        if r == 0:
            return pv + pmt * n + fv
        g = (1 + r) ** n
        return pv * g + pmt * (1 + r * t) * (g - 1) / r + fv
    return mp.findroot(f, mp.mpf(guess), tol=mp.mpf(10) ** -50)


def xnpv(r, vals, dates):
    r = mp.mpf(r)
    d0 = dates[0]
    return sum(mp.mpf(v) / (1 + r) ** (mp.mpf(d - d0) / 365) for v, d in zip(vals, dates))


def gen(w):
    fam = "financial"
    CIT = "ODF 1.2 Part 2 §6.12 definition (same convention as Excel); exact rationals via fractions / mpmath %s" % mp.__version__

    def add(fn, formula, val, method, xc=None, xc_method=None, tol=None, note=None, contested=None, cells=None, alt=None):
        cc = None
        if xc is not None:
            cc = {"method": xc_method, "value": float(xc), "rel_diff": rel(val, xc)}
        exp = val if isinstance(val, dict) else num(float(val))
        w.add(fam, fn, formula, exp, basis="exact", citation=CIT, method=method, crosscheck=cc,
              tol=tol, note=note, contested=contested, cells=cells, alt=alt)

    # PV / FV / PMT (closed form vs explicit discounted sums)
    grid = [(0.08 / 12, 240, -500, 0, 0), (0.05, 10, -100, 1000, 1), (0.1, 3, 0, -1000, 0), (0, 12, -100, 50, 0),
            (0.035, 30, 1200, 0, 1), (1e-9, 360, -1000, 0, 0), (0.25, 50, -10, 0, 0), (-0.02, 10, -100, 0, 0),
            (0.06 / 12, 360, -1500, 0, 0), (0.12, 1, -1, -1, 1)]
    for (r, n, pmt, fv, t) in grid:
        rs = lit(r) if not (isinstance(r, float) and r in (0.08 / 12, 0.06 / 12)) else ("0.08/12" if r == 0.08 / 12 else "0.06/12")
        v = pv_cf(r, n, pmt, fv, t)
        add("PV", f"=PV({rs},{n},{lit(pmt)},{lit(fv)},{t})", v, "closed form, exact rational",
            pv_sum(r, n, pmt, fv, t), "explicit discounted sum (mpmath)",
            note="rate literal '0.08/12' is evaluated by the engine in double; expected uses double(0.08)/double(12) rounded" if "/" in rs else None)
    for (r, n, pmt, pv, t) in [(0.06 / 12, 10, -200, -500, 1), (0.12 / 12, 12, -1000, 0, 0), (0.11 / 12, 35, -2000, 0, 1),
                               (0, 10, -10, -100, 0), (0.05, 100, 0, -1, 0), (1e-12, 120, -1, 0, 0), (0.5, 40, -1, -1, 0)]:
        rs = {0.06 / 12: "0.06/12", 0.12 / 12: "0.12/12", 0.11 / 12: "0.11/12"}.get(r, lit(r))
        add("FV", f"=FV({rs},{n},{lit(pmt)},{lit(pv)},{t})", fv_cf(r, n, pmt, pv, t), "closed form, exact rational",
            fv_sum(r, n, pmt, pv, t), "explicit compounded sum (mpmath)")
    for (r, n, pv, fv, t) in [(0.08 / 12, 10, 10000, 0, 0), (0.08 / 12, 10, 10000, 0, 1), (0.06 / 12, 216, 0, 50000, 0),
                              (0, 36, 1000, 0, 0), (0.045 / 12, 360, 250000, 0, 0), (1e-10, 12, 1000, 0, 0), (0.3, 5, -1000, 2000, 1)]:
        rs = {0.08 / 12: "0.08/12", 0.06 / 12: "0.06/12", 0.045 / 12: "0.045/12"}.get(r, lit(r))
        add("PMT", f"=PMT({rs},{n},{lit(pv)},{lit(fv)},{t})", pmt_cf(r, n, pv, fv, t), "closed form, exact rational",
            pmt_sum(r, n, pv, fv, t), "explicit annuity sum (mpmath)")
    # rate near zero: (1+r)^n-1 cancellation is the classic accuracy trap
    note0 = "rate near 0: naive ((1+r)^n-1)/r loses digits; exact value given"
    for r in [1e-13, 1e-15]:
        add("PMT", f"=PMT({lit(r)},360,100000)", pmt_cf(r, 360, 100000, 0, 0), "closed form, exact rational",
            pmt_sum(r, 360, 100000, 0, 0), "explicit annuity sum (mpmath)", note=note0)
        add("FV", f"=FV({lit(r)},360,-100)", fv_cf(r, 360, -100, 0, 0), "closed form, exact rational",
            fv_sum(r, 360, -100, 0, 0), "explicit compounded sum (mpmath)", note=note0)
    # NPER
    for (r, pmt, pv, fv, t) in [(0.12 / 12, -100, -1000, 10000, 1), (0.12 / 12, -100, -1000, 10000, 0), (0.01, -100, 1000, 0, 0),
                                (0, -100, 1000, 0, 0), (0.04, -50, 1000, 0, 0),
                                (0.05, -50, -1000, 0, 0)]:  # pmt and pv same sign: the balance was 0 in the past, n < 0
        rs = {0.12 / 12: "0.12/12"}.get(r, lit(r))
        R, P, PV, FV, T = (mp.mpf(x) for x in (r, pmt, pv, fv, t))
        if R == 0:
            v = -(PV + FV) / P
        else:
            v = mp.log((P * (1 + R * T) - FV * R) / (P * (1 + R * T) + PV * R)) / mp.log(1 + R)
        # cross-check: solve FV(n)=fv for real n by bisection
        def g(n, R=R, P=P, PV=PV, FV=FV, T=T):
            if R == 0:
                return PV + P * n + FV
            G = (1 + R) ** n
            return PV * G + P * (1 + R * T) * (G - 1) / R + FV
        xc = bisect(g, 0.001, 1000) if v > 0 else bisect(g, -1000, -0.001)
        add("NPER", f"=NPER({rs},{lit(pmt)},{lit(pv)},{lit(fv)},{t})", v, "closed form log (mpmath)", xc, "bisection on the TVM equation")

    # NPV (exact rational vs Horner in mpmath)
    for (r, vals) in [(0.1, [-10000, 3000, 4200, 6800]), (0.08, [8000, 9200, 10000, 12000, 14500]), (0, [1, 2, 3]),
                      (1e-9, [100] * 20), (-0.5, [1, 1, 1]), (2.5, [1000, -500, 250, -125]), (0.07, [0.1, 0.2, 0.3])]:
        add("NPV", "=NPV(%s,%s)" % (lit(r), ",".join(lit(v) for v in vals)), npv_exact(r, vals), "exact rational",
            npv_horner(r, vals), "Horner recurrence (mpmath)")
    add("NPV", "=NPV(-1,1,2)", ANY_ERR, "division by zero at rate -1")

    # RATE (iterative)
    for (n, pmt, pv, fv, t) in [(48, -200, 8000, 0, 0), (360, -1000, 150000, 0, 0), (10, 0, -100, 200, 0), (12, -100, 1000, 0, 1),
                                (5, -100, 1000, 0, 0), (120, -1, 120.0001, 0, 0), (2, 0, -100, 101, 0), (60, -500, 25000, -5000, 0)]:
        try:
            r1 = rate_solve(n, pmt, pv, fv, t)
        except Exception:
            r1 = None
        P, PV, FV = mp.mpf(pmt), mp.mpf(pv), mp.mpf(fv)

        def h(r):
            if r == 0:
                return PV + P * n + FV
            return PV + P * (1 + r * t) * (1 - (1 + r) ** -n) / r + FV * (1 + r) ** -n
        r2 = bisect(h, -0.99, 10)
        val = r1 if r1 is not None else r2
        note = None
        if pmt == -1 and pv > 120:
            note = "rate is negative and tiny (|r|~1.4e-8): near-singular; tolerance applies to the rate itself"
        add("RATE", f"=RATE({n},{lit(pmt)},{lit(pv)},{lit(fv)},{t})", val, "mpmath findroot (Newton/secant) on TVM equation",
            r2, "bisection on discounted (PV-normalised) TVM equation", tol=TOL_ITER, note=note)
    add("RATE", "=RATE(10,100,1000,0)", ANY_ERR, "no rate > -1 solves an all-positive cash flow")

    # IRR
    irr_cases = [
        ([-100, 30, 35, 40, 45], None, None),
        ([-1000, 100, 100, 100, 1100], None, "coupon bond at par: IRR exactly 10% in exact arithmetic"),
        ([-70000, 12000, 15000, 18000, 21000, 26000], None, None),
        ([-70000, 12000, 15000, 18000, 21000], None, None),
        ([-70000, 12000, 15000], None, "IRR is negative"),
        ([-100, 50, -10, 80, 20], None, "multiple sign changes, single real IRR > -1"),
        ([-1, 1000], None, "very large IRR"),
        ([-100, 1], None, "IRR close to -1"),
        ([-1000000] + [0] * 9 + [1000001], None, "tiny IRR"),
        ([-1000] + [30] * 50, None, "long series"),
        ([-1000] + [30] * 50, -0.5, "with guess"),
        ([-100, 250, -150], None, "two IRRs (0 and 0.5)"),
        ([-100, 230, -132], None, "two IRRs (0.1 and 0.2)"),
        ([-100, 200, -100], None, "double root at 0 (NPV touches zero)"),
    ]
    for vals, guess, note in irr_cases:
        cells = {f"A{i+1}": float(v) for i, v in enumerate(vals)}
        rng = f"A1:A{len(vals)}"
        formula = f"=IRR({rng})" if guess is None else f"=IRR({rng},{lit(guess)})"
        roots = irr_roots(vals)
        # independent: bisection on NPV(r)*(1+r)^n over bracket(s)
        f = lambda r, vals=vals: sum(mp.mpf(v) / (1 + r) ** i for i, v in enumerate(vals))
        if len(roots) == 1:
            r = roots[0]
            lo, hi = (r - abs(r) * mp.mpf("0.5") - mp.mpf("1e-3"), r + abs(r) * mp.mpf("0.5") + mp.mpf("1e-3"))
            lo = max(lo, mp.mpf(-1) + (r + 1) / 2)
            xc = bisect(f, lo, hi) if f(lo) * f(hi) < 0 else None
            tol = TOL_ITER
            if note and "double root" in note:
                tol = {"rel": 0.0, "abs": 1e-6}
            add("IRR", formula, r, "mpmath polyroots on x=1/(1+r), real roots with x>0",
                xc, "bisection on NPV(r)" if xc is not None else None, tol=tol, note=note, cells=cells)
        elif len(roots) == 0:
            add("IRR", formula, ANY_ERR, "no real IRR > -1", cells=cells, note=note)
        else:
            alt = [{"basis": "exact", "expected": num(float(x)), "why": "another real root"} for x in roots[1:]]
            add("IRR", formula, roots[0], "mpmath polyroots; multiple real roots: %s" % ", ".join(mp.nstr(x, 12) for x in roots),
                None, None, tol=TOL_ITER, note=note, cells=cells, alt=alt,
                contested="multiple real IRRs; ODF §6.12.24 and Excel leave the choice to the iteration (guess-dependent). Any listed root is mathematically valid.")
    if True:
        # double-root case: polyroots returns 2 identical roots -> collapsed to one above
        pass
    add("IRR", "=IRR(A1:A3)", ANY_ERR, "no sign change -> no IRR", cells={"A1": 1.0, "A2": 2.0, "A3": 3.0})

    # XNPV / XIRR (365-day convention, ODF §6.12.51/52; Excel XIRR/XNPV pages)
    xs = [
        ([-10000, 2750, 4250, 3250, 2750], [ser(2008, 1, 1), ser(2008, 3, 1), ser(2008, 10, 30), ser(2009, 2, 15), ser(2009, 4, 1)], "Microsoft XIRR/XNPV example data"),
        ([-20000, 4000, 12000, 8000], [ser(2000, 1, 1), ser(2000, 6, 1), ser(2000, 12, 30), ser(2001, 3, 1)], "OpenFormula XIRR test data"),
        ([-1000, 1100], [ser(2023, 1, 1), ser(2024, 1, 1)], "365-day year: 2023 has 365 days -> 10% exactly"),
        ([-1000, 1100], [ser(2024, 1, 1), ser(2025, 1, 1)], "leap year spanned: 366 days / 365 -> not exactly 10%"),
        ([-500, -500, 300, 400, 500], [ser(2020, 1, 1), ser(2020, 7, 1), ser(2021, 1, 1), ser(2021, 6, 30), ser(2022, 1, 1)], "two outflows"),
        ([-1000, 1], [ser(2020, 1, 1), ser(2030, 1, 1)], "rate near -1"),
    ]
    for vals, dates, note in xs:
        n = len(vals)
        cells = {}
        for i, (v, d) in enumerate(zip(vals, dates)):
            cells[f"A{i+1}"] = float(v)
            cells[f"B{i+1}"] = float(d)
        for r in [0.09, 0.0, 0.25]:
            v = xnpv(r, vals, dates)
            # cross-check: day-by-day continuous form exp(-ln(1+r)*t/365)
            xc = sum(mp.mpf(a) * mp.exp(-mp.log(1 + mp.mpf(r)) * mp.mpf(d - dates[0]) / 365) for a, d in zip(vals, dates))
            add("XNPV", f"=XNPV({lit(r)},A1:A{n},B1:B{n})", v, "sum v/(1+r)^((d-d1)/365), mpmath", xc,
                "exp(-ln(1+r)*(d-d1)/365) form", cells=cells, note=note)
        f = lambda r: xnpv(r, vals, dates)
        r1 = mp.findroot(f, mp.mpf("0.1") if vals[-1] > 2 else mp.mpf("-0.5"), tol=mp.mpf(10) ** -50)
        r2 = bisect(f, -0.9999, 10)
        add("XIRR", f"=XIRR(A1:A{n},B1:B{n})", r1, "mpmath findroot on XNPV(r)=0 (365-day)", r2, "bisection on XNPV",
            tol=TOL_ITER, cells=cells, note=note)
    add("XIRR", "=XIRR(A1:A2,B1:B2)", ANY_ERR, "all cash flows positive -> no root",
        cells={"A1": 100.0, "A2": 100.0, "B1": float(ser(2020, 1, 1)), "B2": float(ser(2021, 1, 1))})
    # XNPV time is (d_i - d_1)/365 with fractional dates truncated (Excel: 'Numbers in dates are truncated')
