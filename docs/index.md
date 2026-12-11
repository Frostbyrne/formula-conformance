# formula-conformance

**Spreadsheet formula engine conformance, v1.4.0 (2026-12-10).**  How closely do open-source
spreadsheet engines reproduce spreadsheet semantics, and where they differ, is it a missing function,
a deliberate dialect choice, a contested point of the specification, or a bug?

## What was measured

* **2,233 cases** in six families (statistics 800, financial 441, date 529, text 265, rounding 187,
  numeric model 11), each with an expected value from one of three bases kept apart:
  the OpenFormula test-case tables (ODF 1.2 Part 2 editor draft, 1,032 cases), exact recomputation
  with mpmath / fractions on the binary64 inputs (1,119), and Microsoft-documented behaviour (82,
  one URL per row).  100 cases are flagged **contested** (spec errata, binary-vs-decimal rounding,
  code points vs UTF-16 units, full vs simple case mapping, dates before 1904 ...).
* **Sixteen configurations of fourteen engines**, latest releases: IronCalc 0.9.1 (Node and Python bindings),
  formulas 1.3.4, HyperFormula 3.5.0 (default and full-precision), Formula.js 4.6.1,
  fast-formula-parser 1.0.19, SocialCalc 3.2.0, xlcalculator 0.5.0, pycel 1.0b30, (new in v1.1.0)
  Apache POI 6.0.0 (Java), excelize 2.11.1 (Go) and ClosedXML 0.105.1 (.NET), (new in v1.2.0) NPOI 2.8.1 (.NET port of POI),
  (new in v1.3.0) Univer 1.6.3 (`@univerjs/engine-formula`, run headless in Node), and (new in v1.4.0) EPPlus 8.7.3 (.NET, source-available,
  run in its non-commercial licence mode).
* Each engine is judged against the basis matching the dialect it claims, and the same answers are
  re-judged under every other basis order.

## Headline matrix (PASS share of judged cases, claimed dialect)

| engine | stats | financial | rounding | date | text | all |
|---|---|---|---|---|---|---|
| IronCalc 0.9.1 | 74% | 81% | 77% | 96% | 83% | 82% |
| formulas 1.3.4 | 85% | 64% | 74% | 93% | 75% | 80% |
| Univer 1.6.3 | 70% | 74% | 76% | 94% | 84% | 78% |
| excelize 2.11.1 | 67% | 64% | 74% | 94% | 73% | 74% |
| EPPlus 8.7.3 | 70% | 59% | 75% | 87% | 69% | 72% |
| HyperFormula 3.5.0 (full precision) | 60% | 43% | 74% | 89% | 75% | 66% |
| Formula.js 4.6.1 | 52% | 41% | 80% | 80% | 67% | 60% |
| Apache POI 6.0.0 | 34% | 18% | 77% | 90% | 68% | 51% |
| NPOI 2.8.1 | 27% | 18% | 75% | 90% | 61% | 48% |
| ClosedXML 0.105.1 | 21% | 11% | 74% | 93% | 75% | 46% |
| fast-formula-parser 1.0.19 | 35% | 7% | 72% | 79% | 65% | 46% |
| SocialCalc 3.2.0 | 13% | 31% | 66% | 77% | 60% | 41% |
| xlcalculator 0.5.0 | 8% | 22% | 71% | 49% | 35% | 29% |
| pycel 1.0b30 | 12% | 11% | 70% | 41% | 46% | 27% |

Full tables: [`results/SUMMARY.md`](../results/SUMMARY.md).  Low scores are mostly unsupported functions.

## Bugs

222 candidate bugs survived triage; each was re-run on a fresh install of the latest release through the
engine's public API, compared with the exact reference and with at least one other engine, and looked up
in the engine's issue tracker: **165 new, 12 partly known, 34 already known or fixed upstream, 11 unconfirmed**
(v1.1.0 added POI: 18 new, 1 known, 1 unconfirmed; excelize: 22 new, 4 partly known, 4 known, 2 unconfirmed;
ClosedXML: 10 new, 2 known, 1 unconfirmed; v1.2.0 added NPOI: 26 new (16 inherited from Apache POI), 3 partly known,
1 unconfirmed; v1.3.0 added Univer: 7 new (5 already fixed on its dev branch), 1 partly known, 2 known, 1 unconfirmed;
v1.4.0 added EPPlus: 35 new (none fixed in 9.0.0-preview2), 1 partly known, 1 unconfirmed).
See [`findings/CLASSIFICATION.md`](../findings/CLASSIFICATION.md) and the per-engine pages
([IronCalc](../findings/ironcalc.md), [HyperFormula](../findings/hyperformula.md),
[Formula.js](../findings/formulajs.md), [fast-formula-parser](../findings/ffp.md),
[formulas](../findings/formulas.md), [pycel](../findings/pycel.md),
[xlcalculator](../findings/xlcalculator.md), [SocialCalc](../findings/socialcalc.md),
[Apache POI](../findings/poi.md), [excelize](../findings/excelize.md), [ClosedXML](../findings/closedxml.md),
[NPOI](../findings/npoi.md), [Univer](../findings/univer.md), [EPPlus](../findings/epplus.md)).

A few examples:

| engine | formula | result | expected |
|---|---|---|---|
| HyperFormula 3.5.0 | `=INT(-8.9)` | -8 | -9 (Microsoft's own example) |
| IronCalc 0.9.1 | `=STDEV(1000000001,1000000002,1000000003)` | 0 | 1 (fixed on main, unreleased) |
| IronCalc 0.9.1 / formulas / pycel | `=TEXT(2.5,"0")` | "2" | "3" |
| Formula.js 4.6.1 | `T.DIST(0.5,1,true)` | #NUM! | 0.6476 |
| fast-formula-parser 1.0.19 | `=TRUNC(0.45,2)` | 0 | 0.45 |
| xlcalculator 0.5.0 | `=REPLACE("123456789",5,0,"Q")` | "Q1Q2Q3Q4Q5Q6Q7Q8Q9Q" | "1234Q56789" |
| SocialCalc 3.2.0 | `=SUBSTITUTE("abc","","x")` | never returns (out of memory) | "abc" |
| formulas 1.3.4 | `=1+01` | SyntaxError | 2 |
| Apache POI 6.0.0 | `=NORMSDIST(-1)` | #NUM! | 0.158655253931457 |
| excelize 2.11.1 | `=CHIINV(0.01,1)` | 5 | 6.63489660102121 |
| ClosedXML 0.105.1 | `=TEXT(3000000,"#,##0.00")` | #VALUE! | "3,000,000.00" |
| NPOI 2.8.1 | `=1E+29+1` | throws OverflowException | 1E+29 |
| Univer 1.6.3 | `=BINOM.DIST(500,1030,0.5,FALSE)` | Infinity, stored as a number | 0.0160632 |
| Univer 1.6.3 and 1.7.0-alpha.1 | `=ERF(1E-300)` | 1.1E-16 | 1.13E-300 |
| EPPlus 8.7.3 | `=TDIST(2,2,2)` | 0.908 (the left-tail CDF) | 0.1835 |
| EPPlus 8.7.3 | `=INT(3000000000.5)` | 2147483647 | 3000000000 |
| EPPlus 8.7.3 | `=CEILING(1.5,0.1)` | 1.6 | 1.5 (Microsoft's own example) |

## What is not a bug here

Dialect choices (IronCalc and HyperFormula do not reproduce Excel's fictitious 1900-02-29;
IronCalc counts code points in LEN; XNPV refusing rate <= 0 in imitation of Excel), configuration
(HyperFormula's 10-digit smart rounding, date formats), OpenFormula-only call forms, and the 100
contested cases are reported separately and never counted as defects.

## Status and reuse

Seven issues for the v1.0 engines have been filed upstream (log at the end of [`OUTREACH.md`](../OUTREACH.md));
the v1.1.0 reports for POI, excelize and ClosedXML, the v1.2.0 NPOI report, the v1.3.0 Univer report and the v1.4.0 EPPlus report are drafted there with venues and each
project's AI-contribution policy (filing status in the log).  MIT licence.  Cite via [`CITATION.cff`](../CITATION.cff)
(James Byrne; Claude (Anthropic, claude-opus-5-5), autonomous agent).
