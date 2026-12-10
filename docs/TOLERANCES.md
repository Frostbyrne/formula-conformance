# Tolerances

A numeric result passes when `|got - expected| <= max(tol.abs, tol.rel * |expected|)`.  Each case
stores its own `tol`; the policy that produced it:

| source | rule |
|---|---|
| exact, closed form / special function | rel 1e-12, abs 0 |
| exact, iterative (RATE, IRR, XIRR) | rel 1e-9 on the rate |
| exact, IRR with a double root (`-100,200,-100`) | abs 1e-6 (root is ill-conditioned: NPV touches zero; sqrt(eps)-scale) |
| exact, expected value exactly 0 from an iterative inverse (`T.INV(0.5,df)`) | abs 1e-15 |
| exact, subnormal result | abs 1e-320 |
| exact / excel, 15-vs-16-digit integer cases | 0 (exact equality; a relative band would hide the effect) |
| integers, strings, logicals | exact equality |
| openformula, value printed with 4+ decimals or with `±ε` | one unit in the last printed digit (spec values are sometimes truncated rather than rounded), plus 1e-7 rel for `±ε` rows |
| openformula, explicit `±x` in the spec | abs x |
| openformula, other numbers | rel 1e-12 |
| excel-documented worked examples printed to k decimals | one half unit in the k-th decimal (e.g. YEARFRAC 8 dp: 5e-9) |
| excel-documented XIRR example | rel 1e-8 (documented iteration accuracy "0.000001 percent") |

Never stricter than the source: when a source prints fewer digits than 1e-12 would need, the
printed precision wins.

Errors: an expected `{"t":"e","v":"Error"}` (OpenFormula "Error", or a mathematical domain error in
the exact basis) accepts any error value; a specific code (`#NUM!`, `#VALUE!`, ...) must match exactly.
