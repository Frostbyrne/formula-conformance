"""Exact references for statistical functions (mpmath, high precision).

Every expected value is the correctly rounded double of the true value of the
function at the *double* inputs the formula literal denotes.  A second
independent method (SciPy, double precision) is stored in `crosscheck` for
oracle/crosscheck.py; it never changes the expected value.
"""
from fractions import Fraction

import mpmath as mp
import scipy.special as sp
import scipy.stats as st

from common import num, e, TOL_EXACT

mp.mp.dps = 60
CIT = "mathematical definition; value computed with mpmath %s at 60 significant digits" % mp.__version__
ANY_ERR = e("Error")


def F(x):
    return float(x)


def lit(x):
    """Shortest literal that round-trips to the same double."""
    r = repr(float(x))
    if r.endswith(".0"):
        r = r[:-2]
    return r.replace("e-0", "E-").replace("e+", "E+").replace("e-", "E-")


# ---- distributions in mpmath --------------------------------------------
def ncdf(z):
    return mp.ncdf(mp.mpf(z))


def _norm_inv_lower(p):
    x = mp.mpf(sp.ndtri(float(p)))
    for _ in range(200):
        dx = (mp.ncdf(x) - p) / mp.npdf(x)
        x -= dx
        if abs(dx) < mp.mpf(10) ** -50 * max(1, abs(x)):
            break
    return x


def norm_inv(p):
    """Phi^{-1}(p) for double p, Newton at 60 digits from a scipy start.
    For p >= 0.5 uses -Phi^{-1}(1-p) with 1-p formed exactly in mpmath."""
    p = mp.mpf(p)
    if p < 0.5:
        return _norm_inv_lower(p)
    return -_norm_inv_lower(1 - p)


def t_cdf(x, df):
    x, df = mp.mpf(x), mp.mpf(df)
    if x == 0:
        return mp.mpf(0.5)
    if abs(x) < 1:
        # series form, no cancellation near 0: 1/2 + x*c*2F1(1/2,(v+1)/2;3/2;-x^2/v)
        c = mp.gamma((df + 1) / 2) / (mp.sqrt(df * mp.pi) * mp.gamma(df / 2))
        return mp.mpf(0.5) + x * c * mp.hyp2f1(mp.mpf(0.5), (df + 1) / 2, mp.mpf(1.5), -x * x / df)
    tail = mp.betainc(df / 2, mp.mpf(0.5), 0, df / (df + x * x), regularized=True) / 2
    return 1 - tail if x > 0 else tail


def t_sf(x, df):
    return t_cdf(-mp.mpf(x), df)


def t_pdf(x, df):
    x, df = mp.mpf(x), mp.mpf(df)
    return mp.gamma((df + 1) / 2) / (mp.sqrt(df * mp.pi) * mp.gamma(df / 2)) * (1 + x * x / df) ** (-(df + 1) / 2)


def solve(f, x0, lo=None, hi=None):
    """Root of monotone f by bisection on [lo,hi] (robust), then polish."""
    a, b = mp.mpf(lo), mp.mpf(hi)
    fa = f(a)
    for _ in range(400):
        m = (a + b) / 2
        fm = f(m)
        if (fm > 0) == (fa > 0):
            a, fa = m, fm
        else:
            b = m
        if b - a < mp.mpf(10) ** -45 * max(1, abs(m)):
            break
    return (a + b) / 2


def t_inv_left(p, df):
    p = mp.mpf(p)
    if p == mp.mpf(0.5):
        return mp.mpf(0)
    return solve(lambda x: t_cdf(x, df) - p, 0, -1e12, 1e12)


def chi_cdf(x, k):
    return mp.gammainc(mp.mpf(k) / 2, 0, mp.mpf(x) / 2, regularized=True)


def chi_sf(x, k):
    return mp.gammainc(mp.mpf(k) / 2, mp.mpf(x) / 2, mp.inf, regularized=True)


def chi_pdf(x, k):
    x, k = mp.mpf(x), mp.mpf(k)
    return x ** (k / 2 - 1) * mp.exp(-x / 2) / (2 ** (k / 2) * mp.gamma(k / 2))


def chi_inv(p, k, right=False):
    p = mp.mpf(p)
    if right:
        return solve(lambda x: -(chi_sf(x, k) - p), 1, 0, 1e5)
    return solve(lambda x: chi_cdf(x, k) - p, 1, 0, 1e5)


def binom(k, n, p, cum):
    P = Fraction(float(p))
    Q = 1 - P
    from math import comb
    if cum:
        tot = sum(Fraction(comb(n, i)) * P ** i * Q ** (n - i) for i in range(0, k + 1))
    else:
        tot = Fraction(comb(n, k)) * P ** k * Q ** (n - k)
    return tot


def rel(a, b):
    if isinstance(a, dict):
        a = a["v"]
    a, b = float(a), float(b)
    if a == b:
        return 0.0
    return abs(a - b) / max(abs(a), abs(b), 1e-300)


def gen(w):
    fam = "stats"

    def add(fn, formula, val, method, xc=None, note=None, tol=None, contested=None):
        cc = None
        if xc is not None:
            cc = {"method": "scipy %s (double precision)" % __import__("scipy").__version__,
                  "value": float(xc), "rel_diff": rel(val, xc)}
        if isinstance(val, dict):
            exp = val
        else:
            exp = num(F(val))
        w.add(fam, fn, formula, exp, basis="exact", citation=CIT, method=method,
              crosscheck=cc, note=note, tol=tol, contested=contested)

    # NORM.S.DIST cumulative incl. extreme tails, and pdf
    zs = [-37.5, -37, -30, -20, -10, -8, -5, -3, -2, -1.5, -1, -0.5, -1e-10, 0, 1e-10, 0.5, 1, 1.96, 2, 3, 5, 6, 7, 8, 8.2, 8.3, 10]
    for z in zs:
        v = ncdf(z)
        add("NORM.S.DIST", f"=NORM.S.DIST({lit(z)},TRUE)", v, "mp.ncdf", sp.ndtr(z))
        add("NORMSDIST", f"=NORMSDIST({lit(z)})", v, "mp.ncdf", sp.ndtr(z))
    for z in [-38, -20, -5, -1, 0, 0.5, 1, 2.5, 10, 30]:
        v = mp.npdf(z)
        add("NORM.S.DIST", f"=NORM.S.DIST({lit(z)},FALSE)", v, "mp.npdf", st.norm.pdf(z))
    # NORM.S.INV extreme tails
    ps = [1e-300, 1e-250, 1e-200, 1e-100, 1e-50, 1e-20, 1e-16, 1e-10, 1e-5, 0.001, 0.01, 0.025, 0.05, 0.1, 0.25, 0.3, 0.5,
          0.7, 0.75, 0.9, 0.95, 0.975, 0.99, 0.999, 0.99999]
    for p in ps:
        v = norm_inv(p)
        add("NORM.S.INV", f"=NORM.S.INV({lit(p)})", v, "Newton on mp.ncdf (60 digits)", sp.ndtri(p))
        add("NORMSINV", f"=NORMSINV({lit(p)})", v, "Newton on mp.ncdf (60 digits)", sp.ndtri(p))
    # near 1: written as 1-q so the parsed double is unambiguous (the literal
    # 0.9999999999999999 has 16 significant digits, which an engine limited to
    # 15 digits on input would alter)
    for q in ["1E-10", "1E-12", "1E-15", "1E-16"]:
        p = 1 - float(q)
        v = norm_inv(p)
        add("NORM.S.INV", f"=NORM.S.INV(1-{q})", v, "Newton on mp upper tail (60 digits), p=double(1-%s)" % q,
            sp.ndtri(p), note="p is the double nearest 1-%s (= %r); expected is the exact quantile of that double" % (q, p))
    for p in ["0", "1", "-0.1", "1.5"]:
        add("NORM.S.INV", f"=NORM.S.INV({p})", ANY_ERR, "domain: quantile undefined")
    # NORM.DIST / NORM.INV
    for (x, mu, sd) in [(42, 40, 1.5), (-3, 2, 0.5), (100, 100, 15), (1e-3, 0, 1e-3), (250, 100, 10), (0, 1, 2)]:
        z = (mp.mpf(x) - mp.mpf(mu)) / mp.mpf(sd)
        add("NORM.DIST", f"=NORM.DIST({lit(x)},{lit(mu)},{lit(sd)},TRUE)", mp.ncdf(z), "mp.ncdf((x-mu)/sd)",
            st.norm.cdf(x, mu, sd))
        add("NORM.DIST", f"=NORM.DIST({lit(x)},{lit(mu)},{lit(sd)},FALSE)", mp.npdf(z) / sd, "mp.npdf/sd",
            st.norm.pdf(x, mu, sd))
        add("NORMDIST", f"=NORMDIST({lit(x)},{lit(mu)},{lit(sd)},TRUE)", mp.ncdf(z), "mp.ncdf((x-mu)/sd)",
            st.norm.cdf(x, mu, sd))
    for (p, mu, sd) in [(0.908789, 40, 1.5), (1e-20, 0, 1), (0.5, 3, 2), (0.999, 100, 15)]:
        v = mp.mpf(mu) + mp.mpf(sd) * norm_inv(p)
        add("NORM.INV", f"=NORM.INV({lit(p)},{lit(mu)},{lit(sd)})", v, "mu+sd*Phi^-1(p)", st.norm.ppf(p, mu, sd))
        add("NORMINV", f"=NORMINV({lit(p)},{lit(mu)},{lit(sd)})", v, "mu+sd*Phi^-1(p)", st.norm.ppf(p, mu, sd))
    add("NORM.DIST", "=NORM.DIST(1,0,0,TRUE)", ANY_ERR, "domain: sd must be > 0")
    add("NORM.DIST", "=NORM.DIST(1,0,-1,TRUE)", ANY_ERR, "domain: sd must be > 0")

    # Student t
    for (x, df) in [(1.959999998, 60), (0.5, 1), (2, 2), (-2, 2), (3, 5), (10, 3), (-40, 10), (60, 1), (0.1, 100), (1e-8, 4), (5, 30), (12, 2)]:
        add("T.DIST", f"=T.DIST({lit(x)},{df},TRUE)", t_cdf(x, df), "1-I_x(df/2,1/2)/2 (mp.betainc)", st.t.cdf(x, df))
        add("T.DIST", f"=T.DIST({lit(x)},{df},FALSE)", t_pdf(x, df), "closed-form pdf", st.t.pdf(x, df))
        if x >= 0:
            two = 2 * t_sf(x, df)
            add("T.DIST.2T", f"=T.DIST.2T({lit(x)},{df})", two, "2*sf", 2 * st.t.sf(x, df))
            add("T.DIST.RT", f"=T.DIST.RT({lit(x)},{df})", t_sf(x, df), "sf", st.t.sf(x, df))
            add("TDIST", f"=TDIST({lit(x)},{df},2)", two, "2*sf", 2 * st.t.sf(x, df))
            add("TDIST", f"=TDIST({lit(x)},{df},1)", t_sf(x, df), "sf", st.t.sf(x, df))
    for (p, df) in [(0.75, 2), (0.05, 10), (1e-10, 3), (0.999, 1), (0.5, 7), (0.975, 60), (1e-30, 5)]:
        v = t_inv_left(p, df)
        add("T.INV", f"=T.INV({lit(p)},{df})", v, "bisection on mp t_cdf (60 digits)", st.t.ppf(p, df),
            tol={"rel": 1e-12, "abs": 1e-15} if p == 0.5 else None,
            note="exact answer 0 (median); absolute tolerance 1e-15" if p == 0.5 else None)
    for (p, df) in [(0.546449, 60), (0.05, 10), (0.01, 1), (1e-12, 4), (0.5, 3), (0.9, 30)]:
        v = -t_inv_left(mp.mpf(p) / 2, df)
        add("T.INV.2T", f"=T.INV.2T({lit(p)},{df})", v, "-T.INV(p/2) via bisection", st.t.isf(p / 2, df))
        add("TINV", f"=TINV({lit(p)},{df})", v, "-T.INV(p/2) via bisection", st.t.isf(p / 2, df))
    add("T.DIST", "=T.DIST(1,0,TRUE)", ANY_ERR, "domain: df must be >= 1")
    add("T.INV.2T", "=T.INV.2T(0,10)", ANY_ERR, "domain: p in (0,1]")
    add("T.INV", "=T.INV(1,10)", ANY_ERR, "domain: quantile at 1 is +inf")

    # Chi-square
    for (x, k) in [(0.5, 1), (2, 2), (3.84145882069412, 1), (18.307, 10), (100, 3), (0.001, 5), (250, 100), (1, 1), (50, 50), (1e-6, 2)]:
        add("CHISQ.DIST", f"=CHISQ.DIST({lit(x)},{k},TRUE)", chi_cdf(x, k), "mp.gammainc regularized", st.chi2.cdf(x, k))
        add("CHISQ.DIST", f"=CHISQ.DIST({lit(x)},{k},FALSE)", chi_pdf(x, k), "closed-form pdf", st.chi2.pdf(x, k))
        add("CHISQ.DIST.RT", f"=CHISQ.DIST.RT({lit(x)},{k})", chi_sf(x, k), "upper mp.gammainc", st.chi2.sf(x, k))
        add("CHIDIST", f"=CHIDIST({lit(x)},{k})", chi_sf(x, k), "upper mp.gammainc", st.chi2.sf(x, k))
    for (p, k) in [(0.93, 1), (0.6, 2), (0.05, 10), (1e-10, 3), (0.999999, 4), (0.5, 100)]:
        add("CHISQ.INV", f"=CHISQ.INV({lit(p)},{k})", chi_inv(p, k), "bisection on mp cdf", st.chi2.ppf(p, k))
        add("CHISQ.INV.RT", f"=CHISQ.INV.RT({lit(p)},{k})", chi_inv(p, k, True), "bisection on mp sf", st.chi2.isf(p, k))
        add("CHIINV", f"=CHIINV({lit(p)},{k})", chi_inv(p, k, True), "bisection on mp sf", st.chi2.isf(p, k))
    add("CHISQ.DIST", "=CHISQ.DIST(-1,2,TRUE)", ANY_ERR, "domain: x >= 0")
    add("CHISQ.INV", "=CHISQ.INV(1,2)", ANY_ERR, "domain: p < 1")

    # Binomial (exact rational)
    for (k, n, p) in [(6, 10, 0.5), (0, 10, 0.5), (10, 10, 0.5), (3, 20, 0.1), (50, 100, 0.5), (1, 1000, 0.001), (999, 1000, 0.999), (0, 1000, 0.5), (500, 1030, 0.5), (7, 12, 0.3)]:
        for cum in (False, True):
            v = binom(k, n, p, cum)
            sc = st.binom.cdf(k, n, p) if cum else st.binom.pmf(k, n, p)
            c = "TRUE" if cum else "FALSE"
            add("BINOM.DIST", f"=BINOM.DIST({k},{n},{lit(p)},{c})", v, "exact rational (fractions) on double p", sc)
            add("BINOMDIST", f"=BINOMDIST({k},{n},{lit(p)},{c})", v, "exact rational (fractions) on double p", sc)
    add("BINOM.DIST", "=BINOM.DIST(11,10,0.5,TRUE)", ANY_ERR, "domain: k <= n")
    add("BINOM.DIST", "=BINOM.DIST(1,10,1.5,TRUE)", ANY_ERR, "domain: 0 <= p <= 1")

    # GAMMALN / GAMMALN.PRECISE
    for x in [0.5, 1e-300, 1e-10, 0.1, 1.5, 3, 4.5, 10, 100, 171.5, 1e6, 1e300, 2.5, 1.0000001, 1.9999999]:
        v = mp.loggamma(x)
        note = None
        if x in (1.0000001, 1.9999999):
            note = "near a zero of lnGamma (x=1,2): relative accuracy needs care; absolute error ~1e-23 is the true scale"
        add("GAMMALN", f"=GAMMALN({lit(x)})", v, "mp.loggamma", sp.gammaln(x), note=note)
        add("GAMMALN.PRECISE", f"=GAMMALN.PRECISE({lit(x)})", v, "mp.loggamma", sp.gammaln(x), note=note)
    for x in [1, 2]:
        add("GAMMALN", f"=GAMMALN({x})", num(0.0), "exact: ln Gamma(1)=ln Gamma(2)=0", sp.gammaln(x))
    add("GAMMALN", "=GAMMALN(0)", ANY_ERR, "domain: x > 0")
    add("GAMMALN", "=GAMMALN(-1.5)", ANY_ERR, "domain: x > 0 (spreadsheet definition)")

    # ERF / ERFC
    for x in [1e-300, 1e-10, 0.1, 0.5, 0.745, 1, 1.5, 2, 3, 5, 6, -0.5, -2]:
        add("ERF", f"=ERF({lit(x)})", mp.erf(x), "mp.erf", sp.erf(x))
        add("ERF.PRECISE", f"=ERF.PRECISE({lit(x)})", mp.erf(x), "mp.erf", sp.erf(x))
    for x in [0.1, 1, 3, 5, 10, 20, 26, -1]:
        add("ERFC", f"=ERFC({lit(x)})", mp.erfc(x), "mp.erfc", sp.erfc(x))
        add("ERFC.PRECISE", f"=ERFC.PRECISE({lit(x)})", mp.erfc(x), "mp.erfc", sp.erfc(x))
    for (a, b_) in [(0, 1), (0.5, 1.5), (1, 2), (-1, 1), (2, 1)]:
        v = mp.erf(b_) - mp.erf(a)
        add("ERF", f"=ERF({lit(a)},{lit(b_)})", v, "mp.erf(b)-mp.erf(a)", sp.erf(b_) - sp.erf(a))
