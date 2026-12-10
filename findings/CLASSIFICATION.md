# Classification of non-PASS results

Fifteen configurations of thirteen engines were run on all 2,233 cases (`results/SUMMARY.md`).  Every non-PASS result falls in one
of three classes.  Only class (c) items that survived verification are called bugs.

* **(a) Unsupported** - the engine returns #NAME? (function missing).  Listed per engine in `findings/<engine>.md`.
  CHISQDIST, CHISQINV and LEGACY.* are OpenFormula-only names and are expected to be missing in Excel-dialect engines.
* **(b) Dialect / Excel-compatibility choices and CONTESTED spec points** - never called bugs: DIALECT_DIFF rows, CONTESTED rows,
  OpenFormula-only call forms (one-argument ROUND, FLOOR/CEILING with mode, 4-argument LOGNORMDIST ...), configuration choices,
  and rows where the exact basis encodes an ODF reading that Excel does not share (listed below).
* **(c) Candidate bugs** - a wrong value beyond tolerance, wrong error, exception, hang or crash for a supported function under the
  engine's own claimed dialect, where (1) the expected value is the exact reference or Microsoft-documented behaviour, (2) at least
  one other engine returns the expected value, (3) it reproduces through the engine's public API on a fresh install of the latest
  release, and (4) the tracker was searched (read-only) for duplicates.

## (c) Verified candidate bugs

Status counts: KNOWN 34, NEW 130, PARTLY KNOWN 11, UNCONFIRMED 10.  UNCONFIRMED items failed the second-engine test and are not reported upstream.

| id | engine | status | severity | summary | second engine(s) with expected value |
|---|---|---|---|---|---|
| IC-1 | ironcalc | KNOWN [1790](https://github.com/ironcalc/IronCalc/pull/1790) | high | VAR/STDEV lose all precision for data with a large common offset (one-pass sum-of-squares) | formulas, hyperformula, socialcalc |
| IC-2 | ironcalc | KNOWN [1885](https://github.com/ironcalc/IronCalc/issues/1885) [1754](https://github.com/ironcalc/IronCalc/pull/1754) [1697](https://github.com/ironcalc/IronCalc/pull/1697) | medium | TEXT() / number formats round exact .5 ties to even (TEXT(2.5,"0") = "2") | ffp, hyperformula, socialcalc |
| IC-3 | ironcalc | KNOWN [1605](https://github.com/ironcalc/IronCalc/issues/1605) [1672](https://github.com/ironcalc/IronCalc/pull/1672) | medium | STDEVA/STDEVPA ignore logical values typed directly as arguments (#DIV/0!) | formulas |
| IC-4 | ironcalc | NEW | low | MAXA/MINA skip a text value in a single-cell reference (a range containing the same cell counts it as 0) | formulas, hyperformula |
| IC-5 | ironcalc | NEW | low | T.TEST/TTEST paired (type 1) with arrays of different length returns a value instead of #N/A | formulas, hyperformula |
| IC-6 | ironcalc | UNCONFIRMED | medium | FV/PMT/PV lose accuracy for tiny non-zero rates (catastrophic cancellation in (1+r)^n-1) | - |
| IC-7 | ironcalc | NEW | low | Student-t and chi-square tails: T.INV.2T(1E-12,4) off by 2.2e-5 relative, T.DIST near 0 loses the O(x) term | ffp, formulas |
| IC-8 | ironcalc | UNCONFIRMED | low | UNICHAR of a lone surrogate code point returns #VALUE! (Microsoft documents #N/A) | - |
| HF-1 | hyperformula | KNOWN [1881](https://github.com/handsontable/hyperformula/issues/1881) | high | INT truncates toward zero for negative numbers (INT(-8.9) = -8) | ffp, formulas, ironcalc, pycel, socialcalc, xlcalculator |
| HF-2 | hyperformula | KNOWN [1781](https://github.com/handsontable/hyperformula/pull/1781) | high | EDATE clamps to day 28 in February of leap years (EDATE(DATE(2024,1,31),1) = 2024-02-28) | formulas, ironcalc, socialcalc |
| HF-3 | hyperformula | KNOWN [1882](https://github.com/handsontable/hyperformula/issues/1882) [1884](https://github.com/handsontable/hyperformula/issues/1884) | medium | ISOWEEKNUM and WEEKNUM(...,21) return 53 for 2024-12-30 (ISO week 1 of 2025) | ffp, formulas, ironcalc, socialcalc, xlcalculator |
| HF-4 | hyperformula | PARTLY KNOWN [1880](https://github.com/handsontable/hyperformula/issues/1880) | medium | Integer arguments are not truncated: FIND start 2.9 returns 2.9, ROUND(1/3,2.9) = 0.3336, EOMONTH months 2.7 gives #NUM! | ffp, formulas, ironcalc, pycel, socialcalc, xlcalculator |
| HF-5 | hyperformula | KNOWN [692](https://github.com/handsontable/hyperformula/issues/692) | medium | Legacy compatibility functions require the new-style arity (NORMSDIST(z), LOGNORMDIST(x,m,s), HYPGEOMDIST(4 args), BETADIST(3 args) return #N/A) | formulas, ironcalc |
| HF-6 | hyperformula | KNOWN [1895](https://github.com/handsontable/hyperformula/issues/1895) [1887](https://github.com/handsontable/hyperformula/issues/1887) | low | SUBSTITUTE with empty old_text inserts new_text between every character | ironcalc |
| HF-7 | hyperformula | KNOWN [1716](https://github.com/handsontable/hyperformula/pull/1716) | medium | TEXT does not understand the thousands separator: TEXT(1234.567,"#,##0.00") = "1235,##0.00" | ffp, formulas, ironcalc, pycel, socialcalc |
| HF-8 | hyperformula | KNOWN [1835](https://github.com/handsontable/hyperformula/pull/1835) | high | Number literals with an upper-case exponent (1E-10) are a parse error | ffp, formulas, ironcalc, pycel, socialcalc, xlcalculator |
| HF-9 | hyperformula | NEW | low | EFFECT(0,npery) returns 0 instead of #NUM! | formulas, ironcalc |
| JSTAT-1 | hyperformula | KNOWN [302](https://github.com/jstat/jstat/issues/302) [305](https://github.com/jstat/jstat/pull/305) [1795](https://github.com/handsontable/hyperformula/pull/1795) | medium | Normal inverse and erf inaccurate in the tails (jStat): NORM.S.INV(1e-20) = -9.1469 (true -9.2623), ERF(1e-300) = 1.1e-16 | formulas, ironcalc, pycel |
| FJ-1 | formulajs | PARTLY KNOWN [255](https://github.com/formulajs/formulajs/pull/255) [120](https://github.com/formulajs/formulajs/issues/120) | high | Legacy compatibility functions alias the 2010 functions with different meaning: NORMSDIST, CHIDIST, LOGNORMDIST return densities; CHIINV and TINV use the wrong tail | formulas, hyperformula, ironcalc |
| FJ-2 | formulajs | KNOWN [255](https://github.com/formulajs/formulajs/pull/255) | high | T.DIST(x,df,cumulative) is implemented as legacy TDIST(x,df,tails): T.DIST(0.5,1,TRUE) gives #NUM! | formulas, ironcalc |
| FJ-3 | formulajs | KNOWN [274](https://github.com/formulajs/formulajs/pull/274) | medium | SUBSTITUTE with instance_num replaces the wrong occurrence | formulas, hyperformula, ironcalc, pycel, socialcalc |
| FJ-4 | formulajs | NEW | medium | VALUE(".5") returns 5 | formulas, hyperformula, ironcalc, pycel, socialcalc |
| FJ-5 | formulajs | NEW | medium | TEXT ignores zero-padding format codes (TEXT(42,"000000") = "42") | ffp, formulas, hyperformula, ironcalc, pycel, socialcalc |
| FJ-6 | formulajs | NEW | medium | DATE does not add 1900 to years 0-1899 (DATE(108,1,2) is year 108, Excel gives 2008-01-02) | ffp, formulas, hyperformula, ironcalc, pycel |
| FJ-7 | formulajs | KNOWN [268](https://github.com/formulajs/formulajs/issues/268) [272](https://github.com/formulajs/formulajs/pull/272) | medium | MID with num_chars 0 returns #VALUE! instead of "" | formulas, hyperformula, ironcalc, pycel, xlcalculator |
| FJ-8 | formulajs | NEW | low | UNICHAR truncates code points above U+FFFF to 16 bits (UNICHAR(128512) gives U+F600) | formulas, hyperformula, ironcalc |
| FJ-9 | formulajs | KNOWN [263](https://github.com/formulajs/formulajs/pull/263) | medium | NETWORKDAYS with start_date after end_date returns -29 for January 2024 (23 working days) | ffp, hyperformula, ironcalc, socialcalc |
| FJ-10 | formulajs | KNOWN [275](https://github.com/formulajs/formulajs/pull/275) | low | PROPER does not capitalise a letter that follows punctuation | ffp, formulas, hyperformula, ironcalc |
| FJ-11 | formulajs | PARTLY KNOWN [267](https://github.com/formulajs/formulajs/issues/267) [271](https://github.com/formulajs/formulajs/pull/271) | high | Uncaught exceptions: HYPGEOMDIST(4,3,3,6) and PERMUT(-4,2) overflow the stack, REPT("X",2.9) throws RangeError | formulas, hyperformula, ironcalc |
| FJ-12 | formulajs | KNOWN [253](https://github.com/formulajs/formulajs/pull/253) | medium | MIRR wrong when negative flows are not all at the start: MIRR({100,200,-50,300,-200},5%,6%) = 0.288 (true 0.3428) | formulas, hyperformula, ironcalc |
| FJ-13 | formulajs | KNOWN [261](https://github.com/formulajs/formulajs/pull/261) | medium | WEEKNUM return types 11-17 and 21 are not implemented (returns null/NaN) | formulas, hyperformula, ironcalc, socialcalc |
| FJ-14 | formulajs | KNOWN [262](https://github.com/formulajs/formulajs/pull/262) | low | YEARFRAC basis 4 (European 30/360) treats Feb 29 end date as 28 | formulas, hyperformula, ironcalc, pycel, socialcalc |
| FJ-15 | formulajs | KNOWN [256](https://github.com/formulajs/formulajs/pull/256) | medium | TBILLPRICE/TBILLEQ/TBILLYIELD use the wrong day count (31-day bill treated as 30 days) | formulas, hyperformula, ironcalc |
| FJ-16 | formulajs | NEW | low | FIND/SEARCH accept start_num 0 (returns 1 instead of #VALUE!) | ffp, formulas, hyperformula, ironcalc, pycel, socialcalc |
| FFP-1 | ffp | NEW | high | TRUNC with num_digits truncates to an integer (TRUNC(0.45,2) = 0) | formulas, hyperformula, ironcalc, pycel, socialcalc, xlcalculator |
| FFP-2 | ffp | NEW | medium | ROUNDUP adds a unit for values that are already at the requested precision (ROUNDUP(0.3,1) = 0.4) | formulas, hyperformula, ironcalc, pycel, socialcalc, xlcalculator |
| FFP-3 | ffp | NEW | high | SEARCH is case-sensitive (SEARCH("B","abc") = #VALUE!) | formulas, hyperformula, ironcalc, socialcalc |
| FFP-4 | ffp | NEW | high | EDATE overflows into the next month instead of clamping (EDATE(DATE(2024,1,31),1) = 2024-03-02) | formulas, ironcalc, socialcalc |
| FFP-5 | ffp | NEW | medium | ISOWEEKNUM depends on the process time zone (2021-01-03 gives 1 under TZ=UTC, 53 under America/New_York) | formulas, hyperformula, ironcalc, socialcalc, xlcalculator |
| FFP-6 | ffp | NEW | low | REPT rounds a fractional count instead of truncating (REPT("X",2.9) = "XXX") | formulas, hyperformula, ironcalc |
| FFP-7 | ffp | NEW | medium | MID with num_chars 0 returns #VALUE! instead of "" | formulas, hyperformula, ironcalc, pycel, xlcalculator |
| FFP-8 | ffp | NEW | medium | TRIM does not collapse runs of inner spaces | hyperformula, ironcalc, pycel, socialcalc |
| FFP-9 | ffp | NEW | medium | WEEKNUM return type 11 (Monday start) gives 10 for 2012-03-09 (Excel 11) | formulas, hyperformula, ironcalc, socialcalc |
| FFP-10 | ffp | NEW | low | UNICHAR returns "" for code points above U+FFFF | formulas, hyperformula, ironcalc |
| FM-1 | formulas | NEW | medium | MROUND rounds an exact half down (MROUND(2.5,1) = 2; Microsoft documents rounding away from zero, ODF gives 3 too) | ffp, hyperformula, ironcalc, socialcalc |
| FM-2 | formulas | NEW | high | Number literals with leading zeros raise SyntaxError (=1+01, =DATE(2005,01,01)) | ffp, hyperformula, ironcalc, socialcalc, xlcalculator |
| FM-3 | formulas | NEW | medium | SEARCH ignores the ? and * wildcards | ffp, hyperformula, ironcalc |
| FM-4 | formulas | NEW | medium | TEXT rounds exact .5 ties to even (TEXT(2.5,"0") = "2") | ffp, hyperformula, socialcalc |
| FM-5 | formulas | KNOWN [191](https://github.com/vinci1it2000/formulas/issues/191) | medium | TRIM does not collapse runs of inner spaces | hyperformula, ironcalc, pycel, socialcalc |
| FM-6 | formulas | NEW | low | SUBSTITUTE with empty old_text inserts new_text between every character | ironcalc |
| FM-7 | formulas | NEW | medium | VALUE rejects currency, thousands separators and percentages (VALUE("$1,000") = #VALUE!) | hyperformula, ironcalc, socialcalc |
| FM-8 | formulas | NEW | low | DATEVALUE accepts an impossible date ("2023-02-29" becomes 2023-03-01) | hyperformula, ironcalc, pycel |
| FM-9 | formulas | UNCONFIRMED | low | UNICHAR returns a lone surrogate string for 0xD800 (Microsoft documents #N/A) | - |
| FM-10 | formulas | UNCONFIRMED | medium | FV/PMT lose accuracy for tiny non-zero rates (catastrophic cancellation) | - |
| PC-1 | pycel | KNOWN [171](https://github.com/dgorissen/pycel/pull/171) | high | TRIM does not remove leading and trailing spaces (TRIM(" HI ") = " HI ") | ffp, formulas, hyperformula, ironcalc, socialcalc, xlcalculator |
| PC-2 | pycel | KNOWN [180](https://github.com/dgorissen/pycel/pull/180) | high | WEEKDAY(date, return_type) raises TypeError (only the 1-argument form works) | ffp, formulas, hyperformula, ironcalc, socialcalc, xlcalculator |
| PC-3 | pycel | KNOWN [172](https://github.com/dgorissen/pycel/pull/172) | high | EDATE overflows into the next month instead of clamping (EDATE(DATE(2024,1,31),1) = 2024-03-02) | formulas, ironcalc, socialcalc |
| PC-4 | pycel | KNOWN [197](https://github.com/dgorissen/pycel/pull/197) | medium | DATE with fractional arguments raises TypeError instead of truncating | ffp, formulas, hyperformula, ironcalc, socialcalc |
| PC-5 | pycel | NEW, FIXED upstream [199](https://github.com/dgorissen/pycel/pull/199) | low | ERF(lower, upper) two-argument form raises TypeError | formulas, hyperformula, ironcalc |
| PC-6 | pycel | NEW, FIXED upstream [199](https://github.com/dgorissen/pycel/pull/199) | medium | TEXT rounds exact .5 ties to even (TEXT(2.5,"0") = "2") | ffp, hyperformula, socialcalc |
| PC-7 | pycel | NEW | medium | Text that looks like an error code is treated as an error (ISERROR("#DIV/0!") = TRUE) | ffp, hyperformula, ironcalc, xlcalculator |
| PC-8 | pycel | NEW | low | Overflow is not reported: =1E+308*10 returns a 310-digit Python int instead of #NUM! | ffp, formulas, ironcalc, socialcalc |
| XL-1 | xlcalculator | NEW | high | PMT ignores the type (payments at beginning of period) argument | formulas, hyperformula, ironcalc, socialcalc |
| XL-2 | xlcalculator | NEW | high | REPLACE with num_chars 0 interleaves new_text between every character | ffp, formulas, hyperformula, ironcalc, pycel, socialcalc |
| XL-3 | xlcalculator | NEW | low | DATE(9999,12,31) returns #NUM! (the last valid Excel date) | ffp, formulas, hyperformula, ironcalc, pycel, socialcalc |
| XL-4 | xlcalculator | NEW | medium | RIGHT(text,0) returns the whole text | ffp, formulas, hyperformula, ironcalc, pycel |
| XL-5 | xlcalculator | NEW | low | FIND accepts start_num 0 (returns 1 instead of #VALUE!) | ffp, formulas, hyperformula, ironcalc, pycel, socialcalc |
| XL-6 | xlcalculator | NEW | high | SUM counts a TRUE stored in a referenced cell (SUM over {1.5, empty, TRUE} = 2.5) | ffp, formulas, hyperformula, ironcalc, pycel |
| XL-7 | xlcalculator | NEW | high | XIRR returns a non-root (0.10011) when the solver does not converge instead of the root or #NUM! | hyperformula, socialcalc |
| XL-8 | xlcalculator | NEW | medium | Python exceptions escape instead of error values: MAX(NA()) raises ValueError, NPV(-1,1,2) raises ZeroDivisionError | formulas, hyperformula, ironcalc, pycel, socialcalc |
| XL-9 | xlcalculator | NEW | medium | WEEKDAY(DATE(1900,1,1)) returns #NUM! (serial 1 is a valid date) | formulas, pycel |
| XL-10 | xlcalculator | NEW | medium | TRIM does not collapse runs of inner spaces | hyperformula, ironcalc, pycel, socialcalc |
| SC-1 | socialcalc | NEW | high | SUBSTITUTE(text,"",new) never terminates: recalculation loops while memory grows until the process dies | ironcalc |
| SC-2 | socialcalc | NEW | high | IRR returns the next secant probe, not the converged rate (1.1 x guess when the guess is the root) | formulas, hyperformula, ironcalc, xlcalculator |
| SC-3 | socialcalc | NEW | medium | ROUND rounds negative halves toward +infinity (ROUND(-2.5,0) = -2) | ffp, formulas, hyperformula, ironcalc, pycel, xlcalculator |
| SC-4 | socialcalc | NEW | medium | DATE with month > 24 lands on the wrong day (DATE(2024,25,1) = 2026-01-03) | ffp, formulas, hyperformula, ironcalc, pycel |
| SC-5 | socialcalc | NEW | medium | RIGHT(text,0) returns the whole text | ffp, formulas, hyperformula, ironcalc, pycel |
| SC-6 | socialcalc | NEW | low | PROPER does not lower-case the rest of each word (PROPER("HELLO THERE") unchanged) | ffp, formulas, hyperformula, ironcalc |
| SC-7 | socialcalc | NEW | low | ROUNDUP/ROUNDDOWN snap values within 1e-9 to the integer (ROUNDUP(4.0000000001,0) = 4) (possibly an intentional fuzz; Excel and the exact basis do not snap) | ffp, formulas, hyperformula, ironcalc, pycel, xlcalculator |
| POI-1 | poi | NEW | high | NORM.S.DIST(z,cumulative) always returns #VALUE!: only the 1-argument NORMSDIST form is implemented (NormSDist.evaluate returns VALUE_INVALID for 2 args) | excelize, fast-formula-parser, formulajs, formulas, ironcalc |
| POI-2 | poi | NEW | high | NORMSDIST(z) returns #NUM! for every negative z (explicit `xval < 0` -> NUM_ERROR guard in NormSDist) | excelize, formulas, ironcalc |
| POI-3 | poi | NEW | medium | FormulaParser rejects function names whose dotted parts both look like column letters: VAR.P, VAR.S, T.INV, T.INV.2T, F.INV, F.INV.RT throw "Dotted range ... must have exactly 2 dots" from setCellFormula; VAR.P/VAR.S are implemented and work as _xlfn.VAR.P | excelize, formulas, ironcalc (T.INV rows) |
| POI-4 | poi | NEW | medium | CODE returns its result as a text string ("65"), so ISNUMBER(CODE("A")) is FALSE | closedxml, excelize, fast-formula-parser, formulajs, formulas, hyperformula, ironcalc |
| POI-5 | poi | KNOWN [1640](https://github.com/apache/poi/pull/1640) | medium | SEARCH ignores the ? and * wildcards and the ~ escape (#VALUE!) | closedxml, excelize, fast-formula-parser, hyperformula, ironcalc, socialcalc |
| POI-6 | poi | NEW | medium | WEEKNUM(date,21) is not the ISO week: it uses WeekFields.ISO.weekOfYear() (0 for days before the first Monday) instead of weekOfWeekBasedYear() | closedxml, formulajs, formulas, ironcalc, socialcalc |
| POI-7 | poi | NEW | medium | NETWORKDAYS returns #NAME? when start_date is after end_date (explicit `start > end` -> NAME_INVALID); Excel returns the negative count | closedxml, excelize, fast-formula-parser, formulas, hyperformula, ironcalc, socialcalc |
| POI-8 | poi | NEW | low | NETWORKDAYS subtracts a holiday once per occurrence when the holiday list contains the same date twice | closedxml, fast-formula-parser, formulajs, formulas, hyperformula, ironcalc, socialcalc |
| POI-9 | poi | NEW | high | PPMT silently ignores fv and type (always the 4-argument result); IPMT with fv/type returns #VALUE! (only 4 arguments accepted) | excelize, formulajs, formulas, hyperformula, ironcalc, socialcalc |
| POI-10 | poi | NEW | medium | STDEVP/VARP/STDEVPA/VARPA of a single value return #NUM! (StatsLib needs n > 1); Excel returns 0. STDEV/VAR of one value give #NUM! instead of #DIV/0! | closedxml, excelize, formulajs, formulas, hyperformula, ironcalc |
| POI-11 | poi | NEW | medium | NORMSINV/NORM.S.INV/NORMINV/NORM.INV lose the tails (commons-math3 inverseCumulativeProbability): -Infinity returned as a number for p <= 1E-17, #NUM! for p = 1-2^-53, NORMSINV(1E-16) off in the 3rd digit, 1E-10 off by 2e-9 relative | formulas, ironcalc |
| POI-12 | poi | NEW | low | DATE year range: DATE(10000,1,1) returns serial 2958466 instead of #NUM!; DATE(-1,1,1) returns #VALUE! instead of #NUM! | fast-formula-parser, formulas, hyperformula, ironcalc, pycel, xlcalculator (and closedxml for year < 0) |
| POI-13 | poi | NEW | low | DATE(1900,3,0) returns 59; Excel returns 60 (its fictitious 1900-02-29, which POI emulates for DATE(1900,2,29)) | closedxml, excelize, formulas, hyperformula, ironcalc, socialcalc |
| POI-14 | poi | NEW | low | DOLLARDE/DOLLARFR use the digit count of fraction instead of ceil(log10(fraction)), so a power-of-ten fraction is wrong: DOLLARDE(1.1,10)=2, DOLLARFR(1.1,10)=1.01 | formulajs, formulas, hyperformula, ironcalc (DOLLARDE); excelize, formulajs, hyperformula, ironcalc (DOLLARFR) |
| POI-15 | poi | NEW | low | FIXED floors a negative fractional decimals argument (FIXED(125.45,-1.1)="100") instead of truncating it like ROUND does ("130") | closedxml, excelize, formulas |
| POI-16 | poi | NEW | low | VALUE does not recognise date text (VALUE("2024-03-05") and VALUE("3/5/2024") are #VALUE!) although DATEVALUE parses the same string | excelize, formulas, ironcalc, socialcalc |
| POI-17 | poi | NEW | low | MAXA/MINA ignore text in references (MinaMaxa does not treat strings as zero, unlike AVERAGEA) | closedxml, formulajs, hyperformula (MAXA/MINA single cell); closedxml, formulas, hyperformula, ironcalc (MINA range) |
| POI-18 | poi | NEW | medium | FREQUENCY gives wrong counts when bins_array is not sorted ascending (Arrays.binarySearch on unsorted bins; source comment "can bins be not sorted?") | excelize, ironcalc |
| POI-19 | poi | NEW | low | TREND rejects a numeric const argument (TREND(y,x,new_x,0) is #VALUE!; FALSE works) - Trend requires a BoolEval | ironcalc, pycel, socialcalc |
| POI-20 | poi | UNCONFIRMED | medium | PMT/FV/PV lose accuracy for tiny non-zero rates (cancellation in 1-(1+r)^n): PMT(1E-15,360,100000) = -250.2 (true -277.78) | none (same class as IC-6/FM-10: every engine returns the cancelled value) |
| EX-1 | excelize | PARTLY KNOWN [2484](https://github.com/qax-os/excelize/pull/2484) [417741907](https://github.com/qax-os/excelize/commit/417741907) | high | Negative numbers inside array constants: the minus sign is dropped or the formula is rejected | formulas, hyperformula, ironcalc (MIRR row) |
| EX-2 | excelize | KNOWN [2483](https://github.com/qax-os/excelize/issues/2483) [2484](https://github.com/qax-os/excelize/pull/2484) | high | NPV discounts only the first cell of a range or array argument | formulajs, formulas, hyperformula, ironcalc, pycel, socialcalc, xlcalculator |
| EX-3 | excelize | KNOWN [2495](https://github.com/qax-os/excelize/issues/2495) [2496](https://github.com/qax-os/excelize/pull/2496) | medium | HARMEAN returns #N/A for a range or array argument | ffp, formulajs, formulas, hyperformula, ironcalc |
| EX-4 | excelize | NEW | high | TRUNC overflows its int conversion for abs(x) >= 2^63 (returns -9.22E+18 on amd64) | ffp, formulajs, formulas, hyperformula, ironcalc, pycel, socialcalc, xlcalculator |
| EX-5 | excelize | NEW | medium | AMORLINC and AMORDEGRC reject date serial numbers (Microsoft's own examples return #VALUE!) | formulas, ironcalc (AMORLINC rows with DATE()) |
| EX-6 | excelize | NEW | high | CHISQ.INV.RT / CHIINV return 5*df whenever the true quantile is above 5*df | formulas, ironcalc |
| EX-7 | excelize | NEW | medium | BINOM.DIST / BINOMDIST overflow for n > 170 (factorials): +INF at n=171, #NUM! at n=1000 | ffp, formulajs, formulas, hyperformula (fullprec), ironcalc |
| EX-8 | excelize | PARTLY KNOWN [2509](https://github.com/qax-os/excelize/issues/2509) [2515](https://github.com/qax-os/excelize/pull/2515) | medium | GAMMALN overflows for x > 171.6 (+INF on v2.11.1; #NUM! on master) although GAMMALN.PRECISE is fine | ffp, formulajs, formulas, hyperformula (fullprec), ironcalc |
| EX-9 | excelize | NEW | medium | NORM.S.DIST / NORMSDIST / NORM.DIST lower tail underflows to 0 below z = -8.3 and is 1.8% off at z = -8 | formulas |
| EX-10 | excelize | NEW | low | T.INV returns 0 for very small probabilities | ffp, formulajs, formulas, hyperformula (fullprec) |
| EX-11 | excelize | NEW | medium | DATE does not add 1900 to years 0-1899 and does not reject years < 0 or > 9999 | ffp, formulas, hyperformula, ironcalc, pycel, xlcalculator |
| EX-12 | excelize | NEW | medium | YEARFRAC returns a negative fraction when start_date is after end_date | ffp, formulas, hyperformula (fullprec), ironcalc, pycel, socialcalc, xlcalculator |
| EX-13 | excelize | NEW | medium | FIXED ignores no_commas = FALSE (no thousands separators) | ffp, formulajs, formulas, ironcalc |
| EX-14 | excelize | NEW | low | DOLLARDE / DOLLARFR are wrong for negative prices | formulajs, formulas, hyperformula, ironcalc |
| EX-15 | excelize | NEW | medium | FIND treats ? and * as wildcards; SEARCH ignores the ~ escape | FIND: ffp, formulajs, formulas, hyperformula, ironcalc, pycel, socialcalc, xlcalculator; SEARCH ~: hyperformula, ironcalc |
| EX-16 | excelize | NEW | low | FIND / SEARCH accept start_num 0 (Microsoft: #VALUE! if start_num is not greater than zero) | ffp, formulas, hyperformula, ironcalc, pycel, socialcalc |
| EX-17 | excelize | KNOWN [2528](https://github.com/qax-os/excelize/issues/2528) [2529](https://github.com/qax-os/excelize/pull/2529) | medium | UNICODE returns the first UTF-8 byte instead of the code point | ffp, formulajs, formulas, hyperformula, ironcalc |
| EX-18 | excelize | NEW | low | CODE returns the first UTF-8 byte: CODE(CHAR(200)) = 195 | ffp, formulajs, formulas, hyperformula, ironcalc |
| EX-19 | excelize | NEW | low | UNICHAR rejects code points above U+FFFF | formulas, hyperformula, ironcalc |
| EX-20 | excelize | NEW | medium | WEEKNUM with return_type 21 (ISO 8601) disagrees with ISOWEEKNUM at year boundaries | ffp, formulajs, formulas, ironcalc, socialcalc |
| EX-21 | excelize | NEW | medium | NETWORKDAYS / NETWORKDAYS.INTL subtract a holiday twice when it is listed twice | ffp, formulajs, formulas, hyperformula, ironcalc, socialcalc |
| EX-22 | excelize | PARTLY KNOWN [2436](https://github.com/qax-os/excelize/issues/2436) [2439](https://github.com/qax-os/excelize/issues/2439) [2441](https://github.com/qax-os/excelize/issues/2441) | medium | AVERAGE, VAR, STDEV, VARP, STDEVP (ranges) and MIN (single cell) count numeric text stored in referenced cells | hyperformula, ironcalc, socialcalc (MIN(B3) also formulajs, pycel) |
| EX-23 | excelize | NEW | low | MAXA / MINA ignore text in referenced cells (Microsoft: text counts as 0) | formulajs, hyperformula (MAXA(-1,B7)); formulas, hyperformula, ironcalc (MINA(B3:B5)) |
| EX-24 | excelize | PARTLY KNOWN [ed31f427c](https://github.com/qax-os/excelize/commit/ed31f427c) | low | SUBSTITUTE with an empty old_text inserts new_text around every character | formulajs, ironcalc |
| EX-25 | excelize | NEW | medium | TREND / GROWTH: a scalar new_x is ignored, and a 0 in known_x gives #NUM! | formulajs, ironcalc, pycel, socialcalc (TREND); ffp, formulajs, ironcalc, socialcalc (GROWTH) |
| EX-26 | excelize | KNOWN [2509](https://github.com/qax-os/excelize/issues/2509) [2515](https://github.com/qax-os/excelize/pull/2515) | low | Non-finite results are returned as the text +INF with no error (fixed on master by #2515) | ffp, formulajs, formulas, hyperformula, ironcalc, socialcalc |
| EX-27 | excelize | NEW | low | VALUE rejects a currency symbol | formulajs, ironcalc, socialcalc |
| EX-28 | excelize | NEW | low | ROUND / ROUNDUP / ROUNDDOWN do not truncate a fractional num_digits | formulas, ironcalc, pycel, socialcalc, xlcalculator |
| EX-29 | excelize | NEW | low | Missing argument validation: NORM.DIST sd=0, WEIBULL x<0, PERMUT k<0, CODE(""), MIN("a") return numbers | NORM.DIST, WEIBULL, PERMUT, CODE(""): ffp, formulas, hyperformula, ironcalc, pycel, socialcalc, xlcalculator (and formulajs for most); MIN("a"): ffp, formulas, hyperformula, ironcalc |
| EX-30 | excelize | NEW | low | TBILLPRICE / TBILLEQ / TBILLYIELD reject a bill of exactly one year when that year has 366 days | formulas, hyperformula, ironcalc (TBILLPRICE); hyperformula (TBILLEQ/TBILLYIELD) |
| EX-31 | excelize | UNCONFIRMED | low | NORM.S.INV / NORMSINV / NORM.INV relative error about 1e-9 (rational approximation without refinement) | ffp, formulajs, formulas, hyperformula (fullprec), ironcalc (not decisive, see status) |
| EX-32 | excelize | UNCONFIRMED | low | FV / PMT / PV lose accuracy for tiny non-zero rates | none |
| CX-1 | closedxml | NEW | high | TEXT() returns #VALUE! for every positive number >= 2958466, whatever the format (TEXT(3000000,"#,##0.00") = #VALUE!) | ffp, formulajs, formulas, hyperformula (fullprec), ironcalc, pycel, socialcalc (ex.text.0122) |
| CX-2 | closedxml | NEW | high | SEARCH with a `*` wildcard returns #VALUE! unless the match runs to the end of the text (SEARCH("a*c","abcd") = #VALUE!) | ffp, hyperformula, ironcalc (xl.text.0070) |
| CX-3 | closedxml | KNOWN [2898](https://github.com/ClosedXML/ClosedXML/issues/2898) [49](https://github.com/andersnm/ExcelNumberFormat/pull/49) | medium | TEXT() rounds exact .5 ties to even (TEXT(2.5,"0") = "2", TEXT(1234.5,"#,##0") = "1,234") | ffp, formulajs, socialcalc (ex.text.0119) |
| CX-4 | closedxml | KNOWN [2763](https://github.com/ClosedXML/ClosedXML/issues/2763) [2764](https://github.com/ClosedXML/ClosedXML/pull/2764) | low | MROUND(0, multiple) returns #NUM! instead of 0 | ffp, formulajs, formulas, hyperformula, ironcalc, socialcalc |
| CX-5 | closedxml | NEW | low | TRUNC does not truncate a fractional num_digits (TRUNC(1/3,2.9) = 0.33235630871366023) | formulas, ironcalc, pycel, socialcalc, xlcalculator |
| CX-6 | closedxml | NEW | low | BINOM.DIST/BINOMDIST return #NUM! once COMBIN(n,k) overflows a double (n around 1030) | formulas, ironcalc (pmf); ffp, formulajs, formulas, hyperformula (fullprec), ironcalc (cdf) |
| CX-7 | closedxml | NEW | medium | YEARFRAC basis 1 divides by the average year length even for periods of at most one year that cross a year boundary (YEARFRAC(DATE(2000,1,1),DATE(2001,1,1),1) = 1.00137) | ffp, formulajs, hyperformula, ironcalc, xlcalculator (of.date.0105); also pycel (ex.date.0292) |
| CX-8 | closedxml | NEW | low | YEARFRAC basis 0 of two identical end-of-February dates is non-zero (YEARFRAC(DATE(2019,2,28),DATE(2019,2,28)) = 0.00556) | ffp, formulajs, hyperformula, ironcalc, pycel, socialcalc |
| CX-9 | closedxml | NEW | medium | DATE with a year that reaches 10000 throws ArgumentOutOfRangeException out of IXLCell.Value instead of returning #NUM! (not catchable by ISERROR/IFERROR) | ffp, formulas, hyperformula, ironcalc, pycel, xlcalculator |
| CX-10 | closedxml | NEW | medium | Arithmetic-operator overflow throws ArgumentException ('Value can't be NaN or infinity') instead of #NUM! (=1E+308*10, =10^400; also inside IFERROR) | ffp, formulajs, formulas, hyperformula (fullprec), ironcalc, socialcalc |
| CX-11 | closedxml | NEW | low | DATEVALUE/TIMEVALUE reject date-time text with seconds or an ISO date (DATEVALUE("2024-03-05 13:45:00") and TIMEVALUE("1999-11-22 06:05:07") = #VALUE!) | DATEVALUE: ffp, formulas, ironcalc, pycel (ex.date.0028); TIMEVALUE: ffp, formulajs, formulas, ironcalc (of.date.0068) |
| CX-12 | closedxml | NEW | low | VALUE rejects ISO date text that DATEVALUE and arithmetic coercion accept (VALUE("2024-03-05") = #VALUE!, "2024-03-05"+0 = 45356) | formulas, ironcalc, socialcalc |
| CX-U1 | closedxml | UNCONFIRMED | medium | FV/PMT lose accuracy for tiny non-zero rates (PMT(1E-15,360,100000) = -250.2, true -277.78); harness result only, no standalone repro | none (same class as IC-6/FM-10) |
| NP-1 | npoi | NEW | high | Arithmetic operators +, - and / go through System.Decimal and throw OverflowException out of IFormulaEvaluator.Evaluate when an operand or result exceeds 7.9E+28 (=1E+29+1, =A1+B1=A1 with A1=1.2E+200); IFERROR/ISERROR cannot catch it | poi, closedxml, excelize, ffp, formulajs, formulas, hyperformula, ironcalc, xlcalculator (xl.numeric.0058) |
| NP-2 | npoi | NEW | high | Arithmetic operators round each operand to 15 significant digits ((decimal)double) before computing: (1/3)*3 = 0.999999999999999, INT((1/3)*3) = 0, EXACT((1/3)*3,1) = FALSE | poi, closedxml, excelize, ffp, formulajs, formulas, hyperformula, ironcalc, pycel, socialcalc, xlcalculator (of.rounding.0508) |
| NP-3 | npoi | NEW | medium | ROUND/ROUNDUP/ROUNDDOWN overflow: ROUND(12345678901,-10) = 12884901882 ((int)10^n saturates), ROUND of abs(x) >= 7.9E+28 or with num_digits > 28 throws, ROUNDUP(1E+30,0) = -9.22E+18 (long cast) | poi, closedxml, excelize, ffp, formulajs, formulas, hyperformula (fullprec), ironcalc, pycel, socialcalc, xlcalculator (ex.rounding.0025); poi (other rows) |
| NP-4 | npoi | NEW | medium | FIXED rounds exact halves to even (FIXED(2.5,0) = "2", FIXED(123.45,1) = "123.4"; Math.Round(decimal) default) and throws OverflowException for abs(number) >= 7.9E+28 | poi, closedxml, excelize, ffp, formulajs, formulas, ironcalc (of.text.0966) |
| NP-5 | npoi | NEW | medium | TRIM removes only leading and trailing spaces (String.Trim()); runs of spaces between words are not reduced to one | poi, closedxml, excelize, formulajs, hyperformula, ironcalc, pycel, socialcalc (of.text.1027) |
| NP-6 | npoi | PARTLY KNOWN [1877](https://github.com/nissl-lab/npoi/issues/1877) [1848](https://github.com/nissl-lab/npoi/issues/1848) | high | TEXT() returns #VALUE! for every number: DataFormatter needs SkiaSharp, whose runtime assembly the NPOI 2.8.1 package excludes (exclude="Runtime"); the tracker reports the load failure only for AutoSizeColumn | poi, closedxml, excelize, ffp, formulajs, formulas, hyperformula, ironcalc, pycel, socialcalc (ex.text.0114) |
| NP-7 | npoi | NEW | high | IRR runs 20 undamped Newton steps from the guess: Microsoft's IRR example (-70000,12000,15000) gives the spurious root -1.385 instead of -0.4435; IRR({-100,1}) and IRR(...,-0.5) give #NUM! | poi, formulajs, formulas, hyperformula, ironcalc, xlcalculator (ex.financial.0056) |
| NP-8 | npoi | NEW | medium | Time text is not converted to a serial number (HOUR("14:00"), MINUTE("12:45:00"), "14:00"+0 are #VALUE!); DATEVALUE rejects date text with a time part instead of ignoring it | poi, closedxml, excelize, ffp, formulas, hyperformula, ironcalc, pycel, socialcalc (of.date.0043); poi, excelize, ffp, formulas, ironcalc, pycel (ex.date.0028) |
| NP-9 | npoi | NEW | medium | Exceptions escape Evaluate instead of error values: DATE(10000,1,1), DATE(9999,13,1), EDATE/EOMONTH/WORKDAY past 9999-12-31 and DATEVALUE("2023-02-29") throw ArgumentOutOfRangeException; REPT("X",-1) and COUNTIF(1,1) throw | poi, closedxml, excelize, hyperformula, ironcalc, pycel, socialcalc, xlcalculator (ex.date.0030, of.text.1000); ffp, formulas, hyperformula, ironcalc, pycel, xlcalculator (xl.date.0018) |
| NP-10 | npoi | NEW | low | TRUNC does not truncate a fractional num_digits (TRUNC(1/3,2.9) = 0.33235630871366023, TRUNC(1.2345,-0.5) = 0) | poi, excelize, formulas, ironcalc, pycel, socialcalc, xlcalculator (of.rounding.0556) |
| NP-11 | npoi | PARTLY KNOWN [1969](https://github.com/nissl-lab/npoi/pull/1969) | low | NETWORKDAYS/WORKDAY with a single-cell holidays reference throw "Unexpected arg eval type (LazyRefEval)" (fixed on master by the LazyRefEval branch added to OperandResolver.CoerceValueToDouble for POI bug 69418; unreleased) | poi |
| NP-12 | npoi | NEW | high | Inherited from Apache POI (POI-1): NORM.S.DIST(z,cumulative) always returns #VALUE!: only the 1-argument NORMSDIST form is implemented (NormSDist.evaluate returns VALUE_INVALID for 2 args) | excelize, fast-formula-parser, formulajs, formulas, ironcalc |
| NP-13 | npoi | NEW | high | Inherited from Apache POI (POI-2): NORMSDIST(z) returns #NUM! for every negative z (explicit `xval < 0` -> NUM_ERROR guard in NormSDist) | excelize, formulas, ironcalc |
| NP-14 | npoi | PARTLY KNOWN [1273](https://github.com/nissl-lab/npoi/issues/1273) | medium | Inherited from Apache POI (POI-3): FormulaParser rejects function names whose dotted parts both look like column letters: VAR.P, VAR.S, T.INV, T.INV.2T, F.INV, F.INV.RT throw "Dotted range ... must have exactly 2 dots" from setCellFormula; VAR.P/VAR.S are implemented and work as _xlfn.VAR.P | excelize, formulas, ironcalc (T.INV rows) |
| NP-15 | npoi | NEW | medium | Inherited from Apache POI (POI-4): CODE returns its result as a text string ("65"), so ISNUMBER(CODE("A")) is FALSE | closedxml, excelize, fast-formula-parser, formulajs, formulas, hyperformula, ironcalc |
| NP-16 | npoi | NEW | medium | Inherited from Apache POI (POI-5): SEARCH ignores the ? and * wildcards and the ~ escape (#VALUE!) | closedxml, excelize, fast-formula-parser, hyperformula, ironcalc, socialcalc |
| NP-17 | npoi | NEW | medium | WEEKNUM(date,21) is not ISO 8601 for late-December dates: Calendar.GetWeekOfYear(FirstFourDayWeek, Monday) gives 53 for 2024-12-30 and 2008-12-29 (ISO week 1; System.Globalization.ISOWeek is the ISO function). Same symptom as POI-6 for these dates, different (.NET) cause; early-January dates are right | closedxml, ffp, formulajs, formulas, ironcalc, socialcalc (ex.date.0170, ex.date.0230) |
| NP-18 | npoi | NEW | medium | Inherited from Apache POI (POI-7): NETWORKDAYS returns #NAME? when start_date is after end_date (explicit `start > end` -> NAME_INVALID); Excel returns the negative count | closedxml, excelize, fast-formula-parser, formulas, hyperformula, ironcalc, socialcalc |
| NP-19 | npoi | NEW | low | Inherited from Apache POI (POI-8): NETWORKDAYS subtracts a holiday once per occurrence when the holiday list contains the same date twice | closedxml, fast-formula-parser, formulajs, formulas, hyperformula, ironcalc, socialcalc |
| NP-20 | npoi | NEW | high | Inherited from Apache POI (POI-9 partly): IPMT with fv or type returns #VALUE! (only 4 arguments accepted); PPMT is right in NPOI (ExcelFinancialFunctions) | excelize, formulajs, formulas, hyperformula, ironcalc, socialcalc |
| NP-21 | npoi | NEW | medium | Inherited from Apache POI (POI-10): STDEVP/VARP/STDEVPA/VARPA of a single value return #NUM! (StatsLib needs n > 1); Excel returns 0. STDEV/VAR of one value give #NUM! instead of #DIV/0! | closedxml, excelize, formulajs, formulas, hyperformula, ironcalc |
| NP-22 | npoi | NEW | medium | Inherited from Apache POI (POI-11 partly): NORM.S.INV/NORMSINV return #NUM! for p = 1-2^-53 (the far tails are otherwise right in NPOI) | formulas, ironcalc |
| NP-23 | npoi | NEW | low | Inherited from Apache POI (POI-12 partly): DATE with a negative year returns #VALUE! instead of #NUM! (DATE(10000,1,1) throws instead: NP-9) | fast-formula-parser, formulas, hyperformula, ironcalc, pycel, xlcalculator (and closedxml for year < 0) |
| NP-24 | npoi | NEW | low | Inherited from Apache POI (POI-13): DATE(1900,3,0) returns 59; Excel returns 60 (its fictitious 1900-02-29, which POI emulates for DATE(1900,2,29)) | closedxml, excelize, formulas, hyperformula, ironcalc, socialcalc |
| NP-25 | npoi | NEW | low | Inherited from Apache POI (POI-14): DOLLARDE/DOLLARFR use the digit count of fraction instead of ceil(log10(fraction)), so a power-of-ten fraction is wrong: DOLLARDE(1.1,10)=2, DOLLARFR(1.1,10)=1.01 | formulajs, formulas, hyperformula, ironcalc (DOLLARDE); excelize, formulajs, hyperformula, ironcalc (DOLLARFR) |
| NP-26 | npoi | NEW | low | Inherited from Apache POI (POI-15): FIXED floors a negative fractional decimals argument (FIXED(125.45,-1.1)="100") instead of truncating it like ROUND does ("130") | closedxml, excelize, formulas |
| NP-27 | npoi | NEW | low | Inherited from Apache POI (POI-16): VALUE does not recognise date text (VALUE("2024-03-05") and VALUE("3/5/2024") are #VALUE!) although DATEVALUE parses the same string | excelize, formulas, ironcalc, socialcalc |
| NP-28 | npoi | NEW | low | Inherited from Apache POI (POI-17): MAXA/MINA ignore text in references (MinaMaxa does not treat strings as zero, unlike AVERAGEA) | closedxml, formulajs, hyperformula (MAXA/MINA single cell); closedxml, formulas, hyperformula, ironcalc (MINA range) |
| NP-29 | npoi | NEW | medium | Inherited from Apache POI (POI-18): FREQUENCY gives wrong counts when bins_array is not sorted ascending (Arrays.binarySearch on unsorted bins; source comment "can bins be not sorted?") | excelize, ironcalc |
| NP-U1 | npoi | UNCONFIRMED | medium | Inherited from Apache POI (POI-20): PMT/FV/PV lose accuracy for tiny non-zero rates (PMT(1E-15,360,100000) = -250.2, true -277.78) | none (same class as IC-6/FM-10: every engine returns the cancelled value) |
| UV-1 | univer | NEW | medium | ERF/ERF.PRECISE lose relative accuracy for small arguments: ERF(1E-300) = 1.1E-16, ERF(1E-10) = 1.12837961E-10 (true 1.12837917E-10); erf is computed as 1 - (Chebyshev erfc approximation). Still present in 1.7.0-alpha.1 (dev) | excelize, formulas, ironcalc, pycel (ex.stats.0373, ex.stats.0375) |
| UV-2 | univer | NEW | low | ROUNDUP, CEILING and CEILING.MATH return 0 for tiny non-zero values (absolute Number.EPSILON tolerance in math ceil()): ROUNDUP(1E-16,0) = 0, ROUNDUP(-1E-20,0) = 0, CEILING(1E-20,1) = 0 (Excel: 1, -1, 1). Still present in 1.7.0-alpha.1 (dev) | closedxml, excelize, ffp, formulajs, formulas, hyperformula, ironcalc, npoi, poi, pycel, xlcalculator (ex.rounding.0043) |
| UV-3 | univer | KNOWN [8255](https://github.com/dream-num/univer/pull/8255) | medium | NORM.S.DIST/NORMSDIST/NORM.DIST lower tail and ERFC/ERFC.PRECISE upper tail computed through 1 - erf: 0 for z <= -8.3 (NORM.S.DIST(-10,TRUE) = 0, ERFC(10) = 0), 1.8% off at z = -8 (fixed on dev / 1.7.0-alpha.1) | formulas (normal tail); excelize, formulas, pycel (ERFC) |
| UV-4 | univer | KNOWN [8255](https://github.com/dream-num/univer/pull/8255) | medium | NORM.S.INV/NORMSINV/NORM.INV/NORMINV inaccurate in the tails (crude start + 2 Newton steps on the cancelled erfc): NORM.S.INV(1E-20) = -9.1469 (true -9.2623), NORM.S.INV(1-1E-12) relative error 4E-7 (fixed on dev / 1.7.0-alpha.1) | formulas, ironcalc, npoi (ex.stats.0075); also poi (ex.stats.0116) |
| UV-5 | univer | NEW | medium | CHISQ.DIST.RT/CHIDIST (and CHISQ.TEST) computed as 1 - CHISQ.DIST: right-tail probabilities below 1.1E-16 become 0 (CHISQ.DIST.RT(100,3) = 0, true 1.55E-21), 6E-4 relative error at 7.8E-15 (fixed on dev / 1.7.0-alpha.1) | formulas, ironcalc (ex.stats.0255); excelize, formulas, ironcalc (ex.stats.0263) |
| UV-6 | univer | PARTLY KNOWN [8271](https://github.com/dream-num/univer/pull/8271) [8256](https://github.com/dream-num/univer/pull/8256) | high | BINOM.DIST/BINOMDIST/BINOM.DIST.RANGE/NEGBINOM.DIST overflow in COMBIN for n around 1030 and return Infinity as a number (ISNUMBER TRUE, not caught by IFERROR); POISSON.DIST(200,180,FALSE) returns NaN (fixed on dev / 1.7.0-alpha.1) | formulas, ironcalc (ex.stats.0329); ffp, formulajs, formulas, hyperformula, ironcalc (ex.stats.0331) |
| UV-7 | univer | NEW | medium | YEARFRAC basis 1 divides by the average year length even for periods of at most one year that cross a year boundary (YEARFRAC(DATE(2023,12,31),DATE(2024,1,1),1) = 1/365.5; Excel 1/365) (fixed on dev / 1.7.0-alpha.1) | excelize, ffp, formulajs, hyperformula, ironcalc, npoi, poi, pycel, xlcalculator (ex.date.0292) |
| UV-8 | univer | NEW | medium | DATE does not add 1900 to the year 1899 (`yearValue < 1899` instead of `<= 1899`): DATE(1899,12,31) = 0, DATE(1899,1,1) = #NUM! (Microsoft: 693962 and 693598) (fixed on dev / 1.7.0-alpha.1) | closedxml, ffp, formulas, hyperformula, ironcalc, npoi, poi, pycel, xlcalculator (xl.date.0014) |
| UV-9 | univer | NEW | low | DOLLARDE rounds its result to 10^(ceil(log2(fraction))+1) places: DOLLARDE(1.1,3) = 1.333 instead of 1 1/3 (fixed on dev / 1.7.0-alpha.1) | excelize, formulas, hyperformula, ironcalc, npoi, poi (of.financial.0237) |
| UV-10 | univer | NEW | low | TBILLPRICE/TBILLYIELD/TBILLEQ return #NUM! for a bill of exactly one year when that year has 366 days (limit is the settlement year's length, not settlement + 1 year) (fixed on dev / 1.7.0-alpha.1) | formulas, hyperformula, ironcalc (of.financial.0420, of.financial.0429) |
| UV-U1 | univer | UNCONFIRMED | medium | FV/PV (and PMT in 1.6.3) lose accuracy for tiny non-zero rates (cancellation in (1+r)^n - 1): FV(1E-15,360,-100) = 39968.03 (true 36000.00); PMT fixed on dev, FV/PV not | none (same class as IC-6/FM-10: every engine returns the cancelled value) |

## (b) Rows where the exact basis and Excel legitimately differ (judged DIALECT or excluded, not bugs)

| formula | exact basis (ODF reading) | Excel / engines | note |
|---|---|---|---|
| `FLOOR(-2.5,-2)` | -4 | -2 (Microsoft FLOOR example) | no excel-documented row exists for it yet: oracle gap, reported below |
| `XNPV(0,...)` | plain sum | #NUM! (IronCalc source comment; formulas agrees) | Excel-compatibility choice |
| `NPER(0.05,-50,-1000,0,0)` | error | -14.2067 (five engines) | sign-inconsistent inputs; Excel returns the negative period count |
| `DAYS360(DATE(2011,2,28),DATE(2011,3,31))`, YEARFRAC basis 0 with Feb 28/29 | NASD February rule | 31 / 33 / 0.997 across engines | Excel's February handling is undocumented; not judged |
| `DB(0,500,4,2)`, `CUMIPMT(...,61,...)` with end > nper, `CEILING(7,0)` | error / 0 | engines differ | Microsoft does not document these edges |
| `TBILLEQ` for maturities > 182 days | Excel's long-bill formula | IronCalc and formulas use the short-bill formula | Microsoft documents only the short formula |
| `SECOND(1/(24*60*60*2))` | 1 (round) | 0 in five engines | Excel's rounding of half seconds is undocumented |
| `ROUND(0.49999999999999994,0)` | 0 | 1 in all engines | Excel works on 15 significant digits; treated as binary/decimal CONTESTED |

## Remaining non-PASS rows not triaged as bugs

* WRONG_VALUE rows with relative error below about 1e-9 (ERF/NORM/T-distribution approximations accurate to 1e-11 .. 1e-9): reported as
  accuracy notes in the per-engine files only when large (IC-7, JSTAT-1).
* OpenFormula-basis rows whose formulas carry spec typos (of.date.0028/0081/0083, of.financial.0438/0479/0481, of.stats.0773/0788/0845)
  or whose data cells lose their date type: oracle issues, not engine issues.
* Harness artefacts: formulas' compiled-function API receives single-cell references as values (text-in-reference rows);
  UNICHAR(55296) crashes the py-rust harness when writing a lone surrogate (engine returns it; see FM-9); SocialCalc SUBSTITUTE hang
  is caught by the worker watchdog and reported as ERROR.
* Rows in families an engine barely implements (pycel, xlcalculator, SocialCalc): many WRONG_ERROR rows are argument-validation
  differences on unsupported argument forms; only clear-cut ones were promoted to (c).

## Oracle issues found while triaging (for the oracle owner)

* Nine OpenFormula rows are malformed (spec typos: unclosed parentheses, a space before '(' that Excel rejects, '.' as array separator).
* `FLOOR(-2.5,-2)`: add the Microsoft example (-2) as an excel-documented row so Excel-dialect engines are not judged against -4.
* `MROUND(-2.5,-1)` is already contested between bases; `MROUND(2.5,1)` = 3 in both and was kept as a bug (FM-1).
* Found while triaging POI, excelize and ClosedXML (v1.1.0): the OpenFormula VARA/VARPA expected values match no engine;
  PERMUT(2,2) = 4, NOMINAL(1%,2) and a GAMMADIST density (0.000296) look wrong; the ASC("アイウ") spec example disagrees with
  every engine that implements ASC; 23 OpenFormula rows that give #NAME? use a space before '(' or '.' as the array separator.
* Found while triaging Univer (v1.3.0), corrected in the oracle in v1.3.1: the spec printed `BINOM.DIST.RANGE(8,0.2,3,7)` = 0.20307698
  (exact sum 79328/390625 = 0.20307968, transposed digits) and `GAMMADIST(9,4,3,FALSE())` = 0.390661 (the density is 0.0746806026).
  Both rows (of.stats.0593, of.stats.0697) now carry the exact values (`ERRATA` in `oracle/gen_openformula.py`, spec tolerance and
  citation kept, spec value recorded in the row note); every engine that implements them returns the exact values and now passes.

