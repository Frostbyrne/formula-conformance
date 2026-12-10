# Apache POI: findings

Repository: https://github.com/apache/poi (bug tracker: https://bz.apache.org/bugzilla, product POI)

Hand-triaged from `results/poi-6.0.0.jsonl` / `.summary.json` (harness `harness/java-poi`), following `findings/CLASSIFICATION.md`.
Not yet merged into `findings/bugs.json`.

## Pass rates

Each cell is PASS / judged, claimed dialect (excel).

| run | order | stats | financial | rounding | date | text | numeric | all |
|---|---|---|---|---|---|---|---|---|
| poi-6.0.0 | claimed (excel) | 266/793 (34%) | 80/439 (18%) | 126/164 (77%) | 456/506 (90%) | 169/248 (68%) | 5/6 (83%) | 1102/2156 (51%) |

The low stats/financial rates are almost entirely class (a): 751 of the 834 ERROR rows are `NotImplementedFunctionException`.

## (a) Unsupported functions

POI never returns #NAME? for a missing function: `FormulaEvaluator.evaluate` throws `NotImplementedFunctionException`, which the
harness reports as `err:not implemented: <FUNC>` (driver status ERROR, not UNSUPPORTED).  Functions that raised
`NotImplementedFunctionException` (95, excluding the OpenFormula-only names CHISQDIST, CHISQINV, LEGACY.CHIDIST, LEGACY.CHIINV, LEGACY.FDIST, LEGACY.FINV, LEGACY.TDIST):

ACCRINT, ACCRINTM, AMORLINC, ASC, BETADIST, BETAINV, BINOM.DIST, BINOM.DIST.RANGE, BINOMDIST, CHIDIST, CHIINV, CHISQ.DIST,
CHISQ.DIST.RT, CHISQ.INV, CHISQ.INV.RT, CHITEST, CONFIDENCE, COUPDAYBS, COUPDAYS, COUPDAYSNC, COUPNCD, COUPNUM, COUPPCD, CRITBINOM,
CUMIPMT, CUMPRINC, DATEDIF, DB, DDB, DISC, EFFECT, ERF, ERF.PRECISE, ERFC, ERFC.PRECISE, EXPONDIST, FDIST, FINV, FISHER, FISHERINV,
FTEST, FVSCHEDULE, GAMMADIST, GAMMALN, GAMMALN.PRECISE, GAUSS, GROWTH, HARMEAN, HYPGEOMDIST, INTRATE, ISOWEEKNUM, ISPMT, JIS, KURT,
LOGNORMDIST, MDURATION, NEGBINOMDIST, NOMINAL, ODDFPRICE, ODDFYIELD, ODDLPRICE, ODDLYIELD, PDURATION, PERMUT, PERMUTATIONA, PHI,
PRICE, PRICEDISC, PRICEMAT, PROB, QUARTILE, RECEIVED, RRI, RSQ, SKEW, SKEWP, SLN, STEYX, SYD, TBILLEQ, TBILLPRICE, TBILLYIELD, TINV,
TRIMMEAN, TTEST, UNICHAR, UNICODE, VDB, WEIBULL, XIRR, XNPV, YIELD, YIELDDISC, YIELDMAT, ZTEST

T.INV and T.INV.2T (15 rows) are parse errors rather than "not implemented": the parser bug POI-3 hits them first; with the
`_xlfn.` prefix they parse and are then not implemented, so they are unsupported as well.

## (b) Dialect and Excel-compatibility choices, contested points (not bugs)

* Arity is checked at parse time, so OpenFormula-only call forms are `FormulaParseException`s (59 rows): one-argument ROUND/ROUNDUP/ROUNDDOWN/CEILING/FLOOR,
  3-argument CEILING/FLOOR with mode, 4-argument LOGNORMDIST/FDIST, 3-argument GAMMADIST, 1-argument LOGINV, 5-argument HYPGEOMDIST,
  6-argument BETADIST, 7-argument PPMT.  Excel rejects the same forms.
* FLOOR/CEILING follow Excel: FLOOR(-2.5,-2) = -2 (Microsoft example; exact basis encodes the ODF rule -4), CEILING(-2.5,1) = -2 and
  FLOOR(-2.5,1) = -3 (ODF expects an error), CEILING(-2.5,-1)/FLOOR(-2.5,-1) Excel sign rules, FLOOR(-2.5,0) = #DIV/0! (Excel; ODF 0).
* WEEKDAY(DATE(1900,1,1)) = 2 (POI uses the real calendar for serials before 1900-03-01; Excel says 1): DIALECT_DIFF, matches the exact basis.
* NPER(0.05,-50,-1000,0,0) = -14.2067 like Excel and four other engines (exact basis expects an error for sign-inconsistent inputs).
* NETWORKDAYS with a 4th weekend-mask argument (of.date.0053/0054) is the OpenFormula signature; Excel's NETWORKDAYS has 3 arguments.
* DOLLARFR(-1.33333,3): ODF table expects +1.099999, POI (and Excel) give -1.099999 - spec sign typo.
* RATE(48,-50,2000,0,1,0) / RATE(48,-50,2000,50,0,0) with guess 0 return #NUM!: Newton iteration started at rate 0; the second row's
  ODF expected value ignores fv=50 (spec typo).  Not judged.
* VARA(TRUE(),FALSE()) = 0.5, VARPA(TRUE(),FALSE()) = 0.25, VARPA(B5:C6) = 5: the arithmetic is right; the ODF expected values
  (1.0 / 0.5 / 4) are not, and no engine matches them - oracle issue.
* CONTESTED cases answered: 62; which candidate they matched: exact 16, decimal 16, utf16 13, openformula 5, no-feb29-365 1,
  no-feb29-365,openformula 2, none 9.  DIALECT_DIFF cases: 1.
* Accuracy notes (WRONG_VALUE but within what Excel itself documents or floating-point noise, not reported):
  RATE converges to about 1e-6 relative (Microsoft: RATE iterates to 0.0000001); IRR 2e-8 relative on ex.financial.0060;
  T.DIST(1E-8,4,TRUE) returns exactly 0.5 (true 0.50000000375, 7.5e-9 relative); T.DIST.RT/TDIST(5,30) 1.7e-12 relative;
  TIMEVALUE("06:05") differs from TIME(6,5,0) by 3.2e-12 so the ODF equality rows of.date.0066-0068 are FALSE.
* VALUE("1 1/2") / VALUE("-1 1/4") (#VALUE!): only SocialCalc parses mixed fractions; left out of POI-16.
* Malformed OpenFormula rows (of.date.0028/0081/0083, of.financial.0438/0479/0481, of.stats.0773/0788/0845) are parse errors in every engine: oracle issues.

## (c) Candidate bugs

Latest-release verification: org.apache.poi:poi-ooxml 6.0.0 (Maven Central, latest release on 2026-12-10), fresh download by
`findings/repro/poi/fetch.sh` (sha1-checked) into `findings/repro/poi/lib/` (git-ignored), OpenJDK 26.0.2.  Every reproducer is a
standalone single-file Java program using only the public usermodel API (`XSSFWorkbook`, `Cell.setCellFormula`,
`FormulaEvaluator.evaluate`); run with `java -cp "lib/*" POI-n.java`.  Output is stored next to it as `POI-n.out`.
All root causes were checked against the 6.0.0 sources jar and are unchanged on apache/poi trunk (2026-12-10) except POI-5.

Duplicate search: GitHub apache/poi issues and PRs (all 1,640 titles plus keyword searches) and web search of bz.apache.org.
**ASF Bugzilla's REST API and buglist.cgi now require a login** ("You must log in before using this part of ASF Bugzilla"), so a
full read-only Bugzilla keyword search was not possible; NEW means "no duplicate found on GitHub or via web search of Bugzilla",
and a logged-in Bugzilla search should be done before filing.

| id | status | severity | summary | second engine(s) with expected value |
|---|---|---|---|---|
| [POI-1](repro/poi/POI-1.java) | NEW | high | NORM.S.DIST(z,cumulative) always returns #VALUE!: only the 1-argument NORMSDIST form is implemented (NormSDist.evaluate returns VALUE_INVALID for 2 args) | excelize, fast-formula-parser, formulajs, formulas, ironcalc |
| [POI-2](repro/poi/POI-2.java) | NEW | high | NORMSDIST(z) returns #NUM! for every negative z (explicit `xval < 0` -> NUM_ERROR guard in NormSDist) | excelize, formulas, ironcalc |
| [POI-3](repro/poi/POI-3.java) | NEW | medium | FormulaParser rejects function names whose dotted parts both look like column letters: VAR.P, VAR.S, T.INV, T.INV.2T, F.INV, F.INV.RT throw "Dotted range ... must have exactly 2 dots" from setCellFormula; VAR.P/VAR.S are implemented and work as _xlfn.VAR.P | excelize, formulas, ironcalc (T.INV rows) |
| [POI-4](repro/poi/POI-4.java) | NEW | medium | CODE returns its result as a text string ("65"), so ISNUMBER(CODE("A")) is FALSE | closedxml, excelize, fast-formula-parser, formulajs, formulas, hyperformula, ironcalc |
| [POI-5](repro/poi/POI-5.java) | KNOWN [1640](https://github.com/apache/poi/pull/1640) | medium | SEARCH ignores the ? and * wildcards and the ~ escape (#VALUE!) | closedxml, excelize, fast-formula-parser, hyperformula, ironcalc, socialcalc |
| [POI-6](repro/poi/POI-6.java) | NEW | medium | WEEKNUM(date,21) is not the ISO week: it uses WeekFields.ISO.weekOfYear() (0 for days before the first Monday) instead of weekOfWeekBasedYear() | closedxml, formulajs, formulas, ironcalc, socialcalc |
| [POI-7](repro/poi/POI-7.java) | NEW | medium | NETWORKDAYS returns #NAME? when start_date is after end_date (explicit `start > end` -> NAME_INVALID); Excel returns the negative count | closedxml, excelize, fast-formula-parser, formulas, hyperformula, ironcalc, socialcalc |
| [POI-8](repro/poi/POI-8.java) | NEW | low | NETWORKDAYS subtracts a holiday once per occurrence when the holiday list contains the same date twice | closedxml, fast-formula-parser, formulajs, formulas, hyperformula, ironcalc, socialcalc |
| [POI-9](repro/poi/POI-9.java) | NEW | high | PPMT silently ignores fv and type (always the 4-argument result); IPMT with fv/type returns #VALUE! (only 4 arguments accepted) | excelize, formulajs, formulas, hyperformula, ironcalc, socialcalc |
| [POI-10](repro/poi/POI-10.java) | NEW | medium | STDEVP/VARP/STDEVPA/VARPA of a single value return #NUM! (StatsLib needs n > 1); Excel returns 0. STDEV/VAR of one value give #NUM! instead of #DIV/0! | closedxml, excelize, formulajs, formulas, hyperformula, ironcalc |
| [POI-11](repro/poi/POI-11.java) | NEW | medium | NORMSINV/NORM.S.INV/NORMINV/NORM.INV lose the tails (commons-math3 inverseCumulativeProbability): -Infinity returned as a number for p <= 1E-17, #NUM! for p = 1-2^-53, NORMSINV(1E-16) off in the 3rd digit, 1E-10 off by 2e-9 relative | formulas, ironcalc |
| [POI-12](repro/poi/POI-12.java) | NEW | low | DATE year range: DATE(10000,1,1) returns serial 2958466 instead of #NUM!; DATE(-1,1,1) returns #VALUE! instead of #NUM! | fast-formula-parser, formulas, hyperformula, ironcalc, pycel, xlcalculator (and closedxml for year < 0) |
| [POI-13](repro/poi/POI-13.java) | NEW | low | DATE(1900,3,0) returns 59; Excel returns 60 (its fictitious 1900-02-29, which POI emulates for DATE(1900,2,29)) | closedxml, excelize, formulas, hyperformula, ironcalc, socialcalc |
| [POI-14](repro/poi/POI-14.java) | NEW | low | DOLLARDE/DOLLARFR use the digit count of fraction instead of ceil(log10(fraction)), so a power-of-ten fraction is wrong: DOLLARDE(1.1,10)=2, DOLLARFR(1.1,10)=1.01 | formulajs, formulas, hyperformula, ironcalc (DOLLARDE); excelize, formulajs, hyperformula, ironcalc (DOLLARFR) |
| [POI-15](repro/poi/POI-15.java) | NEW | low | FIXED floors a negative fractional decimals argument (FIXED(125.45,-1.1)="100") instead of truncating it like ROUND does ("130") | closedxml, excelize, formulas |
| [POI-16](repro/poi/POI-16.java) | NEW | low | VALUE does not recognise date text (VALUE("2024-03-05") and VALUE("3/5/2024") are #VALUE!) although DATEVALUE parses the same string | excelize, formulas, ironcalc, socialcalc |
| [POI-17](repro/poi/POI-17.java) | NEW | low | MAXA/MINA ignore text in references (MinaMaxa does not treat strings as zero, unlike AVERAGEA) | closedxml, formulajs, hyperformula (MAXA/MINA single cell); closedxml, formulas, hyperformula, ironcalc (MINA range) |
| [POI-18](repro/poi/POI-18.java) | NEW | medium | FREQUENCY gives wrong counts when bins_array is not sorted ascending (Arrays.binarySearch on unsorted bins; source comment "can bins be not sorted?") | excelize, ironcalc |
| [POI-19](repro/poi/POI-19.java) | NEW | low | TREND rejects a numeric const argument (TREND(y,x,new_x,0) is #VALUE!; FALSE works) - Trend requires a BoolEval | ironcalc, pycel, socialcalc |
| [POI-20](repro/poi/POI-20.java) | UNCONFIRMED | medium | PMT/FV/PV lose accuracy for tiny non-zero rates (cancellation in 1-(1+r)^n): PMT(1E-15,360,100000) = -250.2 (true -277.78) | none (same class as IC-6/FM-10: every engine returns the cancelled value) |

### POI-1: NORM.S.DIST(z,cumulative) always returns #VALUE!: only the 1-argument NORMSDIST form is implemented (NormSDist.evaluate returns VALUE_INVALID for 2 args)

* **Status:** NEW
* **Severity:** high
* **Evidence:** ex.stats.0001-0064 (37 rows); Microsoft NORM.S.DIST examples 0.908788726 / 0.164010148
* **Second engine returning the expected value:** excelize, fast-formula-parser, formulajs, formulas, ironcalc
* **Reproducer:** `findings/repro/poi/POI-1.java` (output `findings/repro/poi/POI-1.out`)

```text
POI 6.0.0, Java 26.0.2
=NORM.S.DIST(1,TRUE)
    POI 6.0.0: ERROR #VALUE!
    expected:  0.841344746068543
=NORM.S.DIST(1.333333,TRUE)
    POI 6.0.0: ERROR #VALUE!
    expected:  0.908788726 (Microsoft NORM.S.DIST example)
=NORM.S.DIST(1.333333,FALSE)
    POI 6.0.0: ERROR #VALUE!
    expected:  0.164010148 (Microsoft NORM.S.DIST example)
=NORM.S.DIST(0,FALSE)
    POI 6.0.0: ERROR #VALUE!
    expected:  0.398942280401433 (1/sqrt(2*pi))
```

### POI-2: NORMSDIST(z) returns #NUM! for every negative z (explicit `xval < 0` -> NUM_ERROR guard in NormSDist)

* **Status:** NEW
* **Severity:** high
* **Evidence:** ex.stats.0002-0026 (13 rows), exact Phi(z)
* **Second engine returning the expected value:** excelize, formulas, ironcalc
* **Reproducer:** `findings/repro/poi/POI-2.java` (output `findings/repro/poi/POI-2.out`)

```text
POI 6.0.0, Java 26.0.2
=NORMSDIST(-1)
    POI 6.0.0: ERROR #NUM!
    expected:  0.158655253931457
=NORMSDIST(-0.5)
    POI 6.0.0: ERROR #NUM!
    expected:  0.308537538725987
=NORMSDIST(-1E-10)
    POI 6.0.0: ERROR #NUM!
    expected:  0.49999999996010575
=NORMSDIST(1)
    POI 6.0.0: NUMERIC 0.841344746068543
    expected:  0.841344746068543 (positive z works)
```

### POI-3: FormulaParser rejects function names whose dotted parts both look like column letters: VAR.P, VAR.S, T.INV, T.INV.2T, F.INV, F.INV.RT throw "Dotted range ... must have exactly 2 dots" from setCellFormula; VAR.P/VAR.S are implemented and work as _xlfn.VAR.P

* **Status:** NEW
* **Severity:** medium
* **Evidence:** ex.stats.0215-0236 (15 rows) are parse errors; VAR.S(1,2,3)=1 trivially exact
* **Second engine returning the expected value:** excelize, formulas, ironcalc (T.INV rows)
* **Reproducer:** `findings/repro/poi/POI-3.java` (output `findings/repro/poi/POI-3.out`)

```text
POI 6.0.0, Java 26.0.2
=VAR.P(1,2,3)
    POI 6.0.0: FormulaParseException: Dotted range (full row or column) expression 'VAR.P' must have exactly 2 dots.
    expected:  0.666666666666667 (implemented in POI: _xlfn.VAR.P(1,2,3) evaluates)
=VAR.S(1,2,3)
    POI 6.0.0: FormulaParseException: Dotted range (full row or column) expression 'VAR.S' must have exactly 2 dots.
    expected:  1
=_xlfn.VAR.S(1,2,3)
    POI 6.0.0: NUMERIC 1.0
    expected:  1 (same function with the file-format prefix parses and evaluates)
=STDEV.P(1,2,3)
    POI 6.0.0: NUMERIC 0.816496580927726
    expected:  0.816496580927726 (parses: STDEV is not a column name)
=T.INV(0.75,2)
    POI 6.0.0: FormulaParseException: Dotted range (full row or column) expression 'T.INV' must have exactly 2 dots.
    expected:  0.816496580927726 (must parse; evaluation of T.INV is not implemented in POI)
=F.INV.RT(0.5,2,3)
    POI 6.0.0: FormulaParseException: Dotted range (full row or column) expression 'F.INV' must have exactly 2 dots.
    expected:  0.881101577952299 (parse; F.INV.RT is not implemented in POI)
```

### POI-4: CODE returns its result as a text string ("65"), so ISNUMBER(CODE("A")) is FALSE

* **Status:** NEW
* **Severity:** medium
* **Evidence:** ex.text.0083-0096 (7 rows); Microsoft CODE returns a number
* **Second engine returning the expected value:** closedxml, excelize, fast-formula-parser, formulajs, formulas, hyperformula, ironcalc
* **Reproducer:** `findings/repro/poi/POI-4.java` (output `findings/repro/poi/POI-4.out`)

```text
POI 6.0.0, Java 26.0.2
=CODE("A")
    POI 6.0.0: STRING "65"
    expected:  65 (number)
=ISNUMBER(CODE("A"))
    POI 6.0.0: BOOLEAN FALSE
    expected:  TRUE
=ISTEXT(CODE("A"))
    POI 6.0.0: BOOLEAN TRUE
    expected:  FALSE
```

### POI-5: SEARCH ignores the ? and * wildcards and the ~ escape (#VALUE!)

* **Status:** KNOWN - https://github.com/apache/poi/pull/1640 (merged to trunk 2026-12-10, after the 6.0.0 release; not yet released)
* **Severity:** medium
* **Evidence:** xl.text.0069-0075, of.text.1012-1014; Microsoft SEARCH docs (wildcards; example SEARCH("m?r","Profit Margin") = 8)
* **Second engine returning the expected value:** closedxml, excelize, fast-formula-parser, hyperformula, ironcalc, socialcalc
* **Reproducer:** `findings/repro/poi/POI-5.java` (output `findings/repro/poi/POI-5.out`)

```text
POI 6.0.0, Java 26.0.2
=SEARCH("m?r","Profit Margin")
    POI 6.0.0: ERROR #VALUE!
    expected:  8 (Microsoft SEARCH example)
=SEARCH("p*t","Profit Margin")
    POI 6.0.0: ERROR #VALUE!
    expected:  1
=SEARCH("~?","a?b")
    POI 6.0.0: ERROR #VALUE!
    expected:  2
=SEARCH("b?d","abcd")
    POI 6.0.0: ERROR #VALUE!
    expected:  2
```

### POI-6: WEEKNUM(date,21) is not the ISO week: it uses WeekFields.ISO.weekOfYear() (0 for days before the first Monday) instead of weekOfWeekBasedYear()

* **Status:** NEW
* **Severity:** medium
* **Evidence:** 7 exact rows (ISO 8601 week numbers)
* **Second engine returning the expected value:** closedxml, formulajs, formulas, ironcalc, socialcalc
* **Reproducer:** `findings/repro/poi/POI-6.java` (output `findings/repro/poi/POI-6.out`)

```text
POI 6.0.0, Java 26.0.2
=WEEKNUM(DATE(2021,1,1),21)
    POI 6.0.0: NUMERIC 0.0
    expected:  53 (ISO week 2020-W53)
=WEEKNUM(DATE(2022,1,1),21)
    POI 6.0.0: NUMERIC 0.0
    expected:  52
=WEEKNUM(DATE(2024,12,30),21)
    POI 6.0.0: NUMERIC 53.0
    expected:  1 (ISO week 2025-W01)
=WEEKNUM(DATE(2008,12,29),21)
    POI 6.0.0: NUMERIC 53.0
    expected:  1
```

### POI-7: NETWORKDAYS returns #NAME? when start_date is after end_date (explicit `start > end` -> NAME_INVALID); Excel returns the negative count

* **Status:** NEW
* **Severity:** medium
* **Evidence:** ex.date.0246 (exact -23)
* **Second engine returning the expected value:** closedxml, excelize, fast-formula-parser, formulas, hyperformula, ironcalc, socialcalc
* **Reproducer:** `findings/repro/poi/POI-7.java` (output `findings/repro/poi/POI-7.out`)

```text
POI 6.0.0, Java 26.0.2
=NETWORKDAYS(DATE(2024,1,31),DATE(2024,1,1))
    POI 6.0.0: ERROR #NAME?
    expected:  -23
=NETWORKDAYS(DATE(2024,1,1),DATE(2024,1,31))
    POI 6.0.0: NUMERIC 23.0
    expected:  23
```

### POI-8: NETWORKDAYS subtracts a holiday once per occurrence when the holiday list contains the same date twice

* **Status:** NEW
* **Severity:** low
* **Evidence:** ex.date.0251 (exact 22)
* **Second engine returning the expected value:** closedxml, fast-formula-parser, formulajs, formulas, hyperformula, ironcalc, socialcalc
* **Reproducer:** `findings/repro/poi/POI-8.java` (output `findings/repro/poi/POI-8.out`)

```text
POI 6.0.0, Java 26.0.2
=NETWORKDAYS(DATE(2024,1,1),DATE(2024,1,31),H1:H2)   cells [H1, 45306.0, H2, 45306.0]
    POI 6.0.0: NUMERIC 21.0
    expected:  22 (2024-01-15 is one working day, listed twice)
=NETWORKDAYS(DATE(2024,1,1),DATE(2024,1,31),H1)   cells [H1, 45306.0]
    POI 6.0.0: NUMERIC 22.0
    expected:  22
```

### POI-9: PPMT silently ignores fv and type (always the 4-argument result); IPMT with fv/type returns #VALUE! (only 4 arguments accepted)

* **Status:** NEW
* **Severity:** high
* **Evidence:** of.financial.0263, 0360, 0361; Microsoft IPMT/PPMT signatures include fv and type
* **Second engine returning the expected value:** excelize, formulajs, formulas, hyperformula, ironcalc, socialcalc
* **Reproducer:** `findings/repro/poi/POI-9.java` (output `findings/repro/poi/POI-9.out`)

```text
POI 6.0.0, Java 26.0.2
=PPMT(8%,10,24,10000,2000)
    POI 6.0.0: NUMERIC -299.41014550087743
    expected:  -359.292174601 (fv=2000)
=PPMT(8%,10,24,10000,0,1)
    POI 6.0.0: NUMERIC -299.41014550087743
    expected:  -277.231616204516 (type=1)
=PPMT(8%,10,24,10000)
    POI 6.0.0: NUMERIC -299.41014550087743
    expected:  -299.410145500877 (4-argument form is right)
=IPMT(5%/12,10,360,100000,0,1)
    POI 6.0.0: ERROR #VALUE!
    expected:  -410.375128 (type=1)
=IPMT(5%/12,10,360,100000,0)
    POI 6.0.0: ERROR #VALUE!
    expected:  -412.085024265511
```

### POI-10: STDEVP/VARP/STDEVPA/VARPA of a single value return #NUM! (StatsLib needs n > 1); Excel returns 0. STDEV/VAR of one value give #NUM! instead of #DIV/0!

* **Status:** NEW
* **Severity:** medium
* **Evidence:** of.stats.0877 STDEVP(1)=0 (exact: population sd of one value)
* **Second engine returning the expected value:** closedxml, excelize, formulajs, formulas, hyperformula, ironcalc
* **Reproducer:** `findings/repro/poi/POI-10.java` (output `findings/repro/poi/POI-10.out`)

```text
POI 6.0.0, Java 26.0.2
=STDEVP(1)
    POI 6.0.0: ERROR #NUM!
    expected:  0
=VARP(5)
    POI 6.0.0: ERROR #NUM!
    expected:  0
=STDEVPA(5)
    POI 6.0.0: ERROR #NUM!
    expected:  0
=VARPA(5)
    POI 6.0.0: ERROR #NUM!
    expected:  0
=STDEV(5)
    POI 6.0.0: ERROR #NUM!
    expected:  #DIV/0!
=VAR(5)
    POI 6.0.0: ERROR #NUM!
    expected:  #DIV/0!
```

### POI-11: NORMSINV/NORM.S.INV/NORMINV/NORM.INV lose the tails (commons-math3 inverseCumulativeProbability): -Infinity returned as a number for p <= 1E-17, #NUM! for p = 1-2^-53, NORMSINV(1E-16) off in the 3rd digit, 1E-10 off by 2e-9 relative

* **Status:** NEW
* **Severity:** medium
* **Evidence:** ex.stats.0065-0080, 0118, 0143-0144 (exact, cross-checked with scipy)
* **Second engine returning the expected value:** formulas, ironcalc
* **Reproducer:** `findings/repro/poi/POI-11.java` (output `findings/repro/poi/POI-11.out`)

```text
POI 6.0.0, Java 26.0.2
=NORMSINV(1E-20)
    POI 6.0.0: NUMERIC -Infinity
    expected:  -9.262340089798407
=NORMINV(1E-20,0,1)
    POI 6.0.0: NUMERIC -Infinity
    expected:  -9.262340089798407
=ISNUMBER(NORMSINV(1E-20))
    POI 6.0.0: BOOLEAN TRUE
    expected:  TRUE but with a finite value (POI returns -Infinity as a number)
=NORMSINV(1E-16)
    POI 6.0.0: NUMERIC -8.209536151601387
    expected:  -8.222082216130435
=NORM.S.INV(0.9999999999999999)
    POI 6.0.0: ERROR #NUM!
    expected:  8.209536151601387
=NORMSINV(1E-10)
    POI 6.0.0: NUMERIC -6.361340889697421
    expected:  -6.361340902404056
```

### POI-12: DATE year range: DATE(10000,1,1) returns serial 2958466 instead of #NUM!; DATE(-1,1,1) returns #VALUE! instead of #NUM!

* **Status:** NEW
* **Severity:** low
* **Evidence:** xl.date.0017/0018 (Microsoft DATE docs)
* **Second engine returning the expected value:** fast-formula-parser, formulas, hyperformula, ironcalc, pycel, xlcalculator (and closedxml for year < 0)
* **Reproducer:** `findings/repro/poi/POI-12.java` (output `findings/repro/poi/POI-12.out`)

```text
POI 6.0.0, Java 26.0.2
=DATE(10000,1,1)
    POI 6.0.0: NUMERIC 2958466.0
    expected:  #NUM! (Microsoft: year >= 10000 returns #NUM!)
=DATE(-1,1,1)
    POI 6.0.0: ERROR #VALUE!
    expected:  #NUM! (Microsoft: year < 0 returns #NUM!)
=DATE(9999,12,31)
    POI 6.0.0: NUMERIC 2958465.0
    expected:  2958465
```

### POI-13: DATE(1900,3,0) returns 59; Excel returns 60 (its fictitious 1900-02-29, which POI emulates for DATE(1900,2,29))

* **Status:** NEW
* **Severity:** low
* **Evidence:** xl.date.0013 (excel-documented)
* **Second engine returning the expected value:** closedxml, excelize, formulas, hyperformula, ironcalc, socialcalc
* **Reproducer:** `findings/repro/poi/POI-13.java` (output `findings/repro/poi/POI-13.out`)

```text
POI 6.0.0, Java 26.0.2
=DATE(1900,3,0)
    POI 6.0.0: NUMERIC 59.0
    expected:  60
=DATE(1900,2,29)
    POI 6.0.0: NUMERIC 60.0
    expected:  60 (POI agrees here)
```

### POI-14: DOLLARDE/DOLLARFR use the digit count of fraction instead of ceil(log10(fraction)), so a power-of-ten fraction is wrong: DOLLARDE(1.1,10)=2, DOLLARFR(1.1,10)=1.01

* **Status:** NEW
* **Severity:** low
* **Evidence:** of.financial.0238, 0241 (ODF formula; equals the Excel result 1.1)
* **Second engine returning the expected value:** formulajs, formulas, hyperformula, ironcalc (DOLLARDE); excelize, formulajs, hyperformula, ironcalc (DOLLARFR)
* **Reproducer:** `findings/repro/poi/POI-14.java` (output `findings/repro/poi/POI-14.out`)

```text
POI 6.0.0, Java 26.0.2
=DOLLARDE(1.1,10)
    POI 6.0.0: NUMERIC 2.000000000000001
    expected:  1.1
=DOLLARDE(-1.1,10)
    POI 6.0.0: NUMERIC -2.000000000000001
    expected:  -1.1
=DOLLARFR(1.1,10)
    POI 6.0.0: NUMERIC 1.01
    expected:  1.1
=DOLLARDE(1.02,16)
    POI 6.0.0: NUMERIC 1.125
    expected:  1.125 (Microsoft example; non-power-of-10 fractions are right)
```

### POI-15: FIXED floors a negative fractional decimals argument (FIXED(125.45,-1.1)="100") instead of truncating it like ROUND does ("130")

* **Status:** NEW
* **Severity:** low
* **Evidence:** of.text.0967/0968
* **Second engine returning the expected value:** closedxml, excelize, formulas
* **Reproducer:** `findings/repro/poi/POI-15.java` (output `findings/repro/poi/POI-15.out`)

```text
POI 6.0.0, Java 26.0.2
=FIXED(125.45,-1.1)
    POI 6.0.0: STRING "100"
    expected:  "130" (decimals truncated to -1, as ROUND(125.45,-1.1) does in POI)
=ROUND(125.45,-1.1)
    POI 6.0.0: NUMERIC 130.0
    expected:  130
```

### POI-16: VALUE does not recognise date text (VALUE("2024-03-05") and VALUE("3/5/2024") are #VALUE!) although DATEVALUE parses the same string

* **Status:** NEW
* **Severity:** low
* **Evidence:** ex.text.0140; Microsoft VALUE: text may be in any date format Excel recognises
* **Second engine returning the expected value:** excelize, formulas, ironcalc, socialcalc
* **Reproducer:** `findings/repro/poi/POI-16.java` (output `findings/repro/poi/POI-16.out`)

```text
POI 6.0.0, Java 26.0.2
=VALUE("2024-03-05")
    POI 6.0.0: ERROR #VALUE!
    expected:  45356
=DATEVALUE("2024-03-05")
    POI 6.0.0: NUMERIC 45356.0
    expected:  45356
=VALUE("12:00")
    POI 6.0.0: NUMERIC 0.5
    expected:  0.5 (time text works)
```

### POI-17: MAXA/MINA ignore text in references (MinaMaxa does not treat strings as zero, unlike AVERAGEA)

* **Status:** NEW
* **Severity:** low
* **Evidence:** of.stats.0771, 0785, 0787; Microsoft MAXA/MINA: text in a reference evaluates as 0
* **Second engine returning the expected value:** closedxml, formulajs, hyperformula (MAXA/MINA single cell); closedxml, formulas, hyperformula, ironcalc (MINA range)
* **Reproducer:** `findings/repro/poi/POI-17.java` (output `findings/repro/poi/POI-17.out`)

```text
POI 6.0.0, Java 26.0.2
=MAXA(-1,B7)   cells [B7, Hello]
    POI 6.0.0: NUMERIC -1.0
    expected:  0
=MINA(1,B7)   cells [B7, Hello]
    POI 6.0.0: NUMERIC 1.0
    expected:  0
=MINA(B3:B5)   cells [B3, 7, B4, 2.0, B5, 3.0]
    POI 6.0.0: NUMERIC 2.0
    expected:  0
```

### POI-18: FREQUENCY gives wrong counts when bins_array is not sorted ascending (Arrays.binarySearch on unsorted bins; source comment "can bins be not sorted?")

* **Status:** NEW
* **Severity:** medium
* **Evidence:** of.stats.0689
* **Second engine returning the expected value:** excelize, ironcalc
* **Reproducer:** `findings/repro/poi/POI-18.java` (output `findings/repro/poi/POI-18.out`)

```text
POI 6.0.0, Java 26.0.2
=INDEX(FREQUENCY({0,5,2,5,3,4,4,0,8,1,9,6,2},{4;3;2;1}),1)
    POI 6.0.0: NUMERIC 5.0
    expected:  2 (values in (3,4])
=INDEX(FREQUENCY({0,5,2,5,3,4,4,0,8,1,9,6,2},{1;2;3;4}),4)
    POI 6.0.0: NUMERIC 2.0
    expected:  2 (same bin, sorted input: POI is right)
```

### POI-19: TREND rejects a numeric const argument (TREND(y,x,new_x,0) is #VALUE!; FALSE works) - Trend requires a BoolEval

* **Status:** NEW
* **Severity:** low
* **Evidence:** of.stats.0895
* **Second engine returning the expected value:** ironcalc, pycel, socialcalc
* **Reproducer:** `findings/repro/poi/POI-19.java` (output `findings/repro/poi/POI-19.out`)

```text
POI 6.0.0, Java 26.0.2
=TREND({1,2,4,8,16},{0,5,2,5,3},1,0)
    POI 6.0.0: ERROR #VALUE!
    expected:  1.68253968253968
=TREND({1,2,4,8,16},{0,5,2,5,3},1,FALSE)
    POI 6.0.0: NUMERIC 1.6825396825396823
    expected:  1.68253968253968
```

### POI-20: PMT/FV/PV lose accuracy for tiny non-zero rates (cancellation in 1-(1+r)^n): PMT(1E-15,360,100000) = -250.2 (true -277.78)

* **Status:** UNCONFIRMED. Every engine that implements PMT/FV returns the same cancelled value; Excel very probably does too. Numerical note, not reported.
* **Severity:** medium
* **Evidence:** ex.financial.0006-0028
* **Second engine returning the expected value:** none (same class as IC-6/FM-10: every engine returns the cancelled value)
* **Reproducer:** `findings/repro/poi/POI-20.java` (output `findings/repro/poi/POI-20.out`)

```text
POI 6.0.0, Java 26.0.2
=PMT(1E-15,360,100000)
    POI 6.0.0: NUMERIC -250.19997929846093
    expected:  -277.7777777778279 (mpmath)
=FV(1E-15,360,-100)
    POI 6.0.0: NUMERIC 39968.028886505635
    expected:  36000.00000000646 (mpmath)
=PMT(1E-13,360,100000)
    POI 6.0.0: NUMERIC -277.99997700817875
    expected:  -277.77777778279165 (mpmath)
=PV(1E-9,360,-1000,0,0)
    POI 6.0.0: NUMERIC 359999.9648014923
    expected:  359999.93502000783 (mpmath)
```

## Upstream AI policy

* Repository (apache/poi): no CONTRIBUTING.md, AI policy file or PR template; the contributor guidelines
  (https://poi.apache.org/devel/guidelines.html) do not mention AI tools; they send bug reports to Bugzilla
  (https://bz.apache.org/bugzilla/, product POI) and accept GitHub pull requests that reference a Bugzilla issue.
* Foundation (ASF): "ASF Generative Tooling Guidance" https://www.apache.org/legal/generative-tooling.html - AI-generated
  contributions are allowed if the tool's terms permit Apache-2.0 licensing and no incompatible third-party material is included;
  it recommends a `Generated-by: <tool> <version>` (or Co-authored-by) token in commit messages; AI-generated public text should be labelled
  as such unless a human reviews it and takes responsibility.  It does not address bug reports specifically.  Disclose AI
  assistance in any report or PR.
