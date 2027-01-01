# formula-conformance

Cross-engine conformance lab for spreadsheet formula evaluation: an oracle of 2,233 expected values
with three separately-kept bases, a JSON-lines harness protocol, a driver that classifies every
engine result, and verified reproducers for the defects found in fourteen engines (thirteen open source; EPPlus is source-available
under PolyForm Noncommercial).
LibreOffice is out of scope.  Version 1.4.1 (2027-01-01; 1.1.0 added Apache POI, excelize and ClosedXML; 1.2.0 added NPOI; 1.3.0 added Univer; 1.3.1 corrected two OpenFormula oracle values, of.stats.0593 and of.stats.0697, see `findings/CLASSIFICATION.md`; 1.4.0 added EPPlus; 1.4.1 corrected the NPER oracle value ex.financial.0034 and added a reported Excel alternative for ex.text.0043).  Overview page: `docs/index.md`.

## Results (v1.4.1)

Sixteen configurations of fourteen engines, each judged against the basis matching its declared dialect
(PASS / judged; full matrix, per-status and per-family tables in `results/SUMMARY.md`; the same answers
re-judged under every basis order in `results/rescored.md`):

| engine (latest release) | dialect | stats | financial | rounding | date | text | all |
|---|---|---|---|---|---|---|---|
| IronCalc 0.9.1 (Node and Python bindings, identical) | excel | 74% | 81% | 77% | 96% | 83% | **82%** |
| formulas 1.3.4 | excel | 85% | 64% | 74% | 93% | 75% | **80%** |
| Univer 1.6.3 (`@univerjs/engine-formula`, headless Node) | excel | 70% | 75% | 76% | 94% | 84% | **78%** |
| excelize 2.11.1 (Go) | excel | 67% | 64% | 74% | 94% | 73% | **74%** |
| EPPlus 8.7.3 (.NET) | excel | 70% | 60% | 75% | 87% | 69% | **72%** |
| HyperFormula 3.5.0, smartRounding off | excel | 60% | 43% | 74% | 89% | 75% | **66%** |
| Formula.js 4.6.1 | excel | 52% | 41% | 80% | 80% | 67% | **60%** |
| Apache POI 6.0.0 (Java) | excel | 34% | 18% | 77% | 90% | 68% | **51%** |
| HyperFormula 3.5.0, default config | excel | 32% | 34% | 70% | 76% | 74% | **50%** |
| NPOI 2.8.1 (.NET port of POI) | excel | 27% | 18% | 75% | 90% | 61% | **48%** |
| ClosedXML 0.105.1 (.NET) | excel | 21% | 11% | 74% | 93% | 75% | **46%** |
| fast-formula-parser 1.0.19 | excel | 35% | 6% | 72% | 79% | 65% | **46%** |
| SocialCalc 3.2.0 | own | 13% | 31% | 66% | 77% | 60% | **41%** |
| xlcalculator 0.5.0 | excel | 8% | 22% | 71% | 49% | 35% | **29%** |
| pycel 1.0b30 | excel | 12% | 11% | 70% | 41% | 46% | **27%** |

Low scores are mostly missing functions (UNSUPPORTED), not wrong answers.  Non-PASS results are split
in `findings/CLASSIFICATION.md` into (a) unsupported functions, (b) dialect / Excel-compatibility
choices and contested spec points (never called bugs) and (c) candidate bugs.  222 candidate bugs were
re-verified on fresh installs of each engine's latest release through its public API, checked
against the exact reference and at least one other engine, and searched for in the engine's tracker
(read-only): **165 NEW, 12 partly known, 34 KNOWN** (already reported or fixed upstream), 11 left
UNCONFIRMED (POI 18 NEW, excelize 22 NEW, ClosedXML 10 NEW in v1.1.0; NPOI 26 NEW in v1.2.0, 16 of them inherited from Apache POI;
Univer 7 NEW in v1.3.0, 5 of them already fixed on its dev branch; EPPlus 35 NEW in v1.4.0, none fixed in its 9.0.0-preview2).  Per-engine write-ups: `findings/<engine>.md`; one reproducer per bug in
`findings/repro/<engine>/`; filing plan with AI-policy check and filing log in `OUTREACH.md` (seven v1.0 issues filed; the v1.1.0 POI,
excelize and ClosedXML reports are drafts only; the v1.2.0 NPOI report is a draft; the v1.3.0 Univer report is a draft; the v1.4.0 EPPlus report is a draft).

Highlights: HyperFormula's `INT(-8.9)` is -8; IronCalc's `STDEV(1E9+1,1E9+2,1E9+3)` is 0 (fixed on main,
unreleased); Formula.js's `T.DIST(x,df,TRUE)` is #NUM! and its legacy NORMSDIST/CHIDIST return
densities; fast-formula-parser's `TRUNC(0.45,2)` is 0 and its ISOWEEKNUM depends on the time zone;
xlcalculator's PMT ignores `type` and `REPLACE(s,5,0,"Q")` scrambles the string; SocialCalc's
`SUBSTITUTE(s,"",x)` never terminates and its IRR returns 1.1 x guess; four pycel defects are fixed
only on master (last release 2021).  New in v1.1.0: POI's `NORMSDIST(-1)` is #NUM! and `NORM.S.DIST` always
#VALUE!, and its parser rejects `VAR.P`/`T.INV`; excelize's `CHIINV(0.01,1)` is 5 (true 6.635) and `TRUNC(1E+20)`
is -9.22E+18; ClosedXML's `TEXT(3000000,"#,##0.00")` is #VALUE! and `=1E+308*10` throws instead of
returning #NUM!.  New in v1.2.0: NPOI computes `+`, `-` and `/` through System.Decimal, so `=1E+29+1` throws
OverflowException and `INT((1/3)*3)` is 0; its TEXT() is #VALUE! for every number because the 2.8.1 package leaves out
SkiaSharp.dll; and IRR on Microsoft's own example returns -1.385 instead of -0.4435.  New in v1.3.0: Univer 1.6.3 stores
`BINOM.DIST(500,1030,0.5,FALSE)` as the number Infinity (ISNUMBER TRUE, IFERROR does not catch it), returns 0 for `DATE(1899,12,31)`
and 1.1E-16 for `ERF(1E-300)`; its 1.7.0-alpha.1 pre-release (the newly open-sourced unified engine) fixes most findings but
turns `MAX(NA())` into #VALUE!.  New in v1.4.0: EPPlus 8.7.3 implements the legacy `TDIST` as T.DIST (so
`TDIST(2,2,2)` is 0.908, not 0.184), returns 2147483647 for `INT(3000000000.5)`, turns any array constant holding an integer above
2^31 into #VALUE!, misses Microsoft's own examples for `CEILING(1.5,0.1)`, `DATE(108,1,2)`, `VALUE("$1,000")`, `TRIMMEAN` and `VARA`,
and stores `=1E+308*10` as the number Infinity; its 9.0.0-preview2 gives the same answer on every row.  HyperFormula 4.0.0 (2026-12-02) is proprietary and was not run;
its shipped code was read to tell which 3.5.0 defects it fixes.

### Fixed upstream

* pycel: ERF(lower, upper) and TEXT() rounding .5 ties away from zero (PC-5, PC-6), [dgorissen/pycel#199](https://github.com/dgorissen/pycel/pull/199). Merged 2026-12-10 and verified on master.
* Apache POI: NORMSDIST for negative z, NORM.S.DIST(z,cumulative), CODE returning a number, NETWORKDAYS with reversed dates, WEEKNUM(…,21) (POI-1, 2, 4, 6, 7), [apache/poi#1651](https://github.com/apache/poi/pull/1651). Merged 2026-12-10.
* Apache POI: IPMT/PPMT fv and type, single-value STDEVP/VARP family, FREQUENCY with unsorted bins (POI-9, 10, 18), [apache/poi#1652](https://github.com/apache/poi/pull/1652). Merged 2026-12-11. All eight reproducers return the expected values on a trunk build.
* Apache POI: dotted function names in the parser (VAR.P, VAR.S, T.INV ...), MAXA/MINA text in references, NETWORKDAYS duplicate holidays, FIXED fractional decimals, DOLLARDE/DOLLARFR power-of-ten fractions, TREND numeric const (POI-3, 8, 14, 15, 17, 19), [apache/poi#1654](https://github.com/apache/poi/pull/1654). Merged 2026-12-11.
  **Correction:** the maintainer checked the PR in Excel and fixed three of our results himself in [2030888](https://github.com/apache/poi/commit/2030888280393529e3f3b5662a172df135dee86f):
  * Our MAXA/MINA change also counted text inside array constants as 0 (Excel ignores it: `MAXA({"a",-1})` = -1). That was a regression we introduced.
  * Our duplicate-holiday fix missed the same day given at two times of day.
  * We left `TREND(y,x,new_x,)` with an empty const as #VALUE! (Excel: TRUE).
  The lab's expected values were not wrong: its MAXA/MINA cases use only references. But it had no cases for these three situations, so it could not catch the slips. Cases for them are listed under "Coverage gaps" in findings/CLASSIFICATION.md.
* Apache POI: IPMT/PPMT period check and NETWORKDAYS sign for times on the same day (follow-ups to our own earlier changes), [apache/poi#1698](https://github.com/apache/poi/pull/1698). Merged 2026-12-18.
  **Correction:** our IPMT/PPMT period check truncated per and nper, so it rejected valid fractional periods. The maintainer fixed it in [9f630a6](https://github.com/apache/poi/commit/9f630a62d7). Excel accepts 1 <= per < nper + 1 and doesn't truncate.
* pycel: arithmetic results that are not finite numbers return #NUM! (PC-8), [dgorissen/pycel#200](https://github.com/dgorissen/pycel/pull/200). Merged 2026-12-11 and verified on master 2c9713a.
* EPPlus 8.7.4 ([#2643](https://github.com/EPPlusSoftware/EPPlus/issues/2643), closed as completed): re-tested 2026-12-17.
  * 31 of the 35 NEW items are fully fixed. The suite pass rate went from 1555/2156 (72%) on 8.7.3 to 1722/2156 (80%), with 171 cases newly passing.
  * Still differing: EP-2 (4-argument FDIST accepted), EP-7 (BINOM.DIST overflows for large n), EP-14 (`VALUE("1 1/2")` is read as a date), EP-35 (`MAXA("a")` is 0) and EP-10 (`CEILING(1E-300,1)` is 0).
  * New in 8.7.4: `T.DIST.2T`/`T.DIST.RT` near 0 lose the small-x term (`T.DIST.2T(1E-8,4)` = 1).
  * Reported in one follow-up comment. Data: `findings/verification/epplus-8.7.4/`. The matrix row stays at 8.7.3, the release that was triaged.

Open upstream threads are listed in [OUTREACH.md](OUTREACH.md).

## Layout

```
oracle/                 generators for the expected values (nothing here talks to an engine)
  build_all.sh          rebuild everything: download spec -> cases -> cross-check -> index
  gen_openformula.py    basis 'openformula': test-case tables of the OASIS OpenFormula text
  gen_exact.py          basis 'exact' (exact_stats/_fin/_round/_date/_text.py) + 'excel-documented'
  excel_documented.py   basis 'excel-documented': Microsoft-documented behaviour, URL per row
  crosscheck.py         oracle self-test (second/third independent methods; spec errata detection)
  index.py              cases/INDEX.md (counts per family x basis, per function, contested list)
  requirements.txt      pinned mpmath / scipy / numpy
cases/*.jsonl           one case per line (see schema below); cases/INDEX.md
driver/run.py           runs harness/*/impls.json, writes results/
driver/selftest/mock/   protocol mock used only to test the driver (answers from the oracle)
harness/README.md       harness protocol + impls.json schema (engine harnesses live in harness/<dir>/)
docs/TOLERANCES.md      tolerance policy
harness/js/             HyperFormula, Formula.js, fast-formula-parser, SocialCalc, IronCalc (Node)
harness/py-rust/        formulas, pycel, xlcalculator, IronCalc (Python binding)
harness/java-poi/       Apache POI (Java);  harness/go-excelize/  excelize (Go);  harness/dotnet-closedxml/  ClosedXML (.NET)
harness/dotnet-npoi/    NPOI (.NET)
harness/js-univer/      Univer (Node, headless; reuses harness/js/common.js)
harness/dotnet-epplus/  EPPlus (.NET; non-commercial licence mode set in code, see its README)
results/                <impl>.jsonl (all rows, run with --all), <impl>.summary.json, SUMMARY.md,
                        rescored.md/.json (every basis order), outliers.json (cross-engine agreement),
                        crosscheck.md / crosscheck.json
findings/               CLASSIFICATION.md, <engine>.md, bugs.json (bug registry), repro/<engine>/<bug>.*,
                        verification/ (latest-release runs, second-engine table, tracker search + triage;
                        added_engines.json = hand-triaged registry for POI / excelize / ClosedXML / NPOI / Univer / EPPlus, whose
                        <engine>.md files are hand-written)
scripts/                analyze.py, outliers.py, second_engine.py, tracker_search.py, tracker_hits.py,
                        make_findings.py, make_outreach.py, finalize_summary.py
```

## Commands

```sh
oracle/build_all.sh                                   # regenerate all cases (+ crosscheck, index)
.venv/bin/python -I driver/run.py                     # all registered engines -> results/
.venv/bin/python -I driver/run.py --only <name> --family stats date
.venv/bin/python -I driver/run.py --limit 50          # smoke test
.venv/bin/python -I driver/run.py --impls 'driver/selftest/*/impls.json' --out driver/selftest/results   # driver self-test
```

### Reproducing the results and findings

```sh
harness/js/build.sh; harness/py-rust/build.sh                        # engines (pinned; ~640 MB, deletable)
harness/java-poi/build.sh; harness/go-excelize/build.sh; harness/dotnet-closedxml/build.sh; harness/dotnet-npoi/build.sh   # JDK 17+, Go, .NET 10 SDK
harness/js-univer/build.sh                                           # Univer (~120 MB node_modules, deletable)
harness/dotnet-epplus/build.sh                                       # EPPlus (.NET 10 SDK; package cache deleted after the build)
nice -n 19 .venv/bin/python -I driver/run.py --impls 'harness/js/impls.json' --all
nice -n 19 .venv/bin/python -I driver/run.py --impls 'harness/py-rust/impls.json' --all
nice -n 19 .venv/bin/python -I driver/run.py --only poi-6.0.0 excelize-2.11.1 closedxml-0.105.1 npoi-2.8.1 univer-1.6.3 epplus-8.7.3 --all
.venv/bin/python -I scripts/analyze.py && .venv/bin/python -I scripts/outliers.py
# after an oracle change, re-classify the recorded answers without running any engine:
.venv/bin/python -I driver/run.py --rejudge
# bug re-verification (fresh installs of the latest releases in a scratch dir):
MODDIR=<dir with node_modules> node findings/repro/verify_js.js <hyperformula|formulajs|ffp|socialcalc|ironcalc> --all --out findings/verification/<e>.latest.json
<venv>/bin/python -I findings/repro/verify_py.py <formulas|pycel|xlcalculator> --all --out findings/verification/<e>.latest.json
.venv/bin/python -I scripts/second_engine.py && .venv/bin/python -I scripts/make_findings.py --overwrite
.venv/bin/python -I scripts/make_outreach.py && .venv/bin/python -I scripts/finalize_summary.py
# POI / excelize / ClosedXML / NPOI / Univer / EPPlus reproducers are standalone programs with the install and run lines at the top:
#   findings/repro/poi/POI-n.java (fetch.sh), findings/repro/excelize/EX-n.go, findings/repro/closedxml/CX-n.cs,
#   findings/repro/npoi/NP-n.cs, findings/repro/univer/UV-n.mjs, findings/repro/epplus/EP-n.cs
```

Engine time for all sixteen configurations: about 3 minutes (Univer 50 s, SocialCalc 44 s, pycel 22 s, the rest under 16 s each;
POI, excelize, ClosedXML, NPOI and EPPlus take 1-7 s each).

## What the `excel` dialect does and does not claim

Nothing in this lab was run in Excel.  For an engine that declares the `excel` dialect, a case is judged against
Microsoft's documentation where a documented row exists, and otherwise against the exact mathematical value or the
OpenFormula text.  So a WRONG_VALUE row means "differs from the reference named in the row's `basis`", and it is not
by itself evidence that the engine differs from Excel: Excel has its own precision limits and undocumented edge
behaviour.  If you have Excel and see a row that disagrees with it, please open an issue with the value and the Excel
version; it is recorded as an `excel-reported` alternative (DIALECT_DIFF), or the oracle is fixed if it is wrong.

## Bases

* **openformula** -- formula/expected pairs from the OpenFormula test-case tables.  The published
  ODF 1.2 Part 2 OS and ODF 1.3 Part 4 OS no longer carry those tables; the source is the ODF 1.2
  Part 2 editor draft of 2010-11-18 (OASIS document 40310).  Section numbers cited are those of the
  published ODF 1.2 Part 2 OS.  The spec text is downloaded to `.specdl/` (git-ignored) and never
  copied into the repo; only formulas, values and section numbers are recorded.  OpenFormula
  syntax is converted to Excel syntax (`;`->`,`, `[.B3]`->`B3`, inline array separators); cells from
  the spec's common test data set are supplied in `cells`.  Rows that cannot be expressed in the
  harness protocol (error-valued data cells, named expressions, results given as formulas or arrays)
  are skipped and counted.
* **exact** -- computed with mpmath (60 digits), fractions and datetime on the binary64 values the
  literals denote, under ODF semantics where a convention is needed (day counts, CEILING/MROUND
  ties, case mapping).  Iterative functions are solved to 50 digits.
* **excel-documented** -- behaviour Microsoft documents (support/learn pages, URL per row).  Rows
  applying a documented rule to a new input carry `"derived": true`.

Engines are judged against the basis matching their declared dialect (`info.dialect`): excel ->
excel-documented, exact, openformula; openformula -> openformula, exact, excel-documented;
own -> exact, openformula, excel-documented.  A result matching another basis (or a listed
alternative) is DIALECT_DIFF, not WRONG_VALUE.

## Case schema

```json
{"id": "ex.rounding.0010", "family": "rounding", "function": "ROUND", "formula": "=ROUND(2.675,2)",
 "cells": {}, "expected": {"t": "n", "v": 2.67}, "tol": {"rel": 1e-12, "abs": 0.0},
 "basis": "exact", "citation": "...", "method": "...", "note": "...",
 "contested": "<reason>", "alt": [{"basis": "decimal", "expected": {"t": "n", "v": 2.68}, "why": "..."}],
 "crosscheck": {"method": "...", "value": 2.67, "rel_diff": 0.0}}
```

`expected.t` is n / s / b / e; `{"t":"e","v":"Error"}` accepts any error value.

## Rules for this lab

nice -n 19, one core; no GitHub Actions; keep the project under 1 GB (`.venv` ~224 MB,
`.specdl` ~12 MB are regenerable).

## Citation and licence

MIT licence (`LICENSE`).  Citation metadata in `CITATION.cff`: James Byrne and Claude (Anthropic,
claude-opus-5-5), autonomous agent.  The engines are third-party software under their own licences;
none of their code is redistributed here (build scripts fetch pinned versions).  The OASIS spec text
is not included; only formulas, values and section numbers are recorded.

