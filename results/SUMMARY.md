# Conformance summary

Cases loaded: 2233. Each cell is PASS / judged (judged = cases of the basis selected for the engine's dialect;
CONTESTED cases are counted in the denominator but never as PASS). See driver/run.py for category definitions.

| engine | dialect | stats | financial | rounding | date | text | numeric | all |
|---|---|---|---|---|---|---|---|---|
| hyperformula-3.5.0-fullprec (HyperFormula 3.5.0 (smartRounding=false; harness rewrites 1E5->1e5 and bare TRUE/FALSE->TRUE()/FALSE())) | excel | 473/793 | 187/439 | 121/164 | 452/506 | 185/248 | 3/6 | 1421/2156 |
| formulas-1.3.4 (formulas 1.3.4 (schedula 1.6.15, numpy 1.26.4, Python 3.14.6)) | excel | 672/793 | 280/439 | 121/164 | 470/506 | 186/248 | 3/6 | 1732/2156 |
| pycel-1.0b30 (pycel 1.0b30 (openpyxl 3.0.10, Python 3.12.12)) | excel | 98/793 | 48/439 | 115/164 | 208/506 | 114/248 | 1/6 | 584/2156 |
| hyperformula-3.5.0 (HyperFormula 3.5.0 (default config)) | excel | 254/793 | 150/439 | 114/164 | 383/506 | 184/248 | 3/6 | 1088/2156 |
| formulajs-4.6.1 (@formulajs/formulajs 4.6.1 (functions called directly; harness mini-parser/operators)) | excel | 411/793 | 180/439 | 131/164 | 403/506 | 167/248 | 3/6 | 1295/2156 |
| xlcalculator-0.5.0 (xlcalculator 0.5.0 (openpyxl 3.1.5, Python 3.14.6)) | excel | 63/793 | 98/439 | 117/164 | 249/506 | 88/248 | 2/6 | 617/2156 |
| ironcalc-0.9.1-py (IronCalc 0.9.1 (python binding, locale en, tz UTC, Python 3.14.6)) | excel | 586/793 | 356/439 | 126/164 | 484/506 | 206/248 | 3/6 | 1761/2156 |
| fast-formula-parser-1.0.19 (fast-formula-parser 1.0.19) | excel | 278/793 | 29/439 | 118/164 | 399/506 | 161/248 | 3/6 | 988/2156 |
| socialcalc-3.2.0 (SocialCalc 3.2.0 (npm socialcalc, headless)) | own | 106/793 | 135/439 | 109/164 | 390/506 | 147/247 | 4/7 | 891/2156 |
| ironcalc-0.9.1 (IronCalc 0.9.1 (@ironcalc/nodejs 0.9.1, locale en, tz UTC)) | excel | 586/793 | 356/439 | 126/164 | 484/506 | 206/248 | 3/6 | 1761/2156 |
| poi-6.0.0 (Apache POI 6.0.0 (XSSFWorkbook + XSSFFormulaEvaluator; Java 26.0.2)) | excel | 266/793 | 80/439 | 126/164 | 456/506 | 169/248 | 5/6 | 1102/2156 |
| excelize-2.11.1 (excelize v2.11.1 (Go 1.26.5-X:nodwarf5, CalcCellValue RawCellValue)) | excel | 534/793 | 282/439 | 121/164 | 475/506 | 182/248 | 2/6 | 1596/2156 |
| closedxml-0.105.1 (ClosedXML 0.105.1) | excel | 163/793 | 48/439 | 122/164 | 471/506 | 185/248 | 2/6 | 991/2156 |
| npoi-2.8.1 (NPOI 2.8.1 (XSSFWorkbook + XSSFFormulaEvaluator; .NET 10.0.9)) | excel | 212/793 | 79/439 | 123/164 | 457/506 | 151/248 | 4/6 | 1026/2156 |
| univer-1.6.3 (Univer 1.6.3 (@univerjs/core 1.6.3, engine-formula + sheets + sheets-formula, headless Node, locale en-US)) | excel | 552/793 | 327/439 | 125/164 | 475/506 | 209/248 | 3/6 | 1691/2156 |
| epplus-8.7.3 (EPPlus 8.7.3 (ExcelPackage + ExcelWorksheet.Calculate; .NET 10.0.9)) | excel | 558/793 | 261/439 | 123/164 | 440/506 | 171/248 | 2/6 | 1555/2156 |

## Status totals

| engine | PASS | WRONG_VALUE | WRONG_ERROR | UNSUPPORTED | DIALECT_DIFF | CONTESTED | ERROR | CRASH | TIMEOUT |
|---|---|---|---|---|---|---|---|---|---|
| hyperformula-3.5.0-fullprec | 1421 | 186 | 152 | 313 | 9 | 75 | 0 | 0 | 0 |
| formulas-1.3.4 | 1732 | 154 | 102 | 46 | 5 | 70 | 46 | 1 | 0 |
| pycel-1.0b30 | 584 | 21 | 12 | 1352 | 2 | 67 | 118 | 0 | 0 |
| hyperformula-3.5.0 | 1088 | 295 | 221 | 466 | 11 | 75 | 0 | 0 | 0 |
| formulajs-4.6.1 | 1295 | 342 | 142 | 290 | 4 | 70 | 13 | 0 | 0 |
| xlcalculator-0.5.0 | 617 | 51 | 15 | 1356 | 2 | 71 | 44 | 0 | 0 |
| ironcalc-0.9.1-py | 1761 | 166 | 100 | 46 | 8 | 75 | 0 | 0 | 0 |
| fast-formula-parser-1.0.19 | 988 | 195 | 38 | 855 | 5 | 75 | 0 | 0 | 0 |
| socialcalc-3.2.0 | 891 | 47 | 68 | 1048 | 4 | 95 | 3 | 0 | 0 |
| ironcalc-0.9.1 | 1761 | 166 | 100 | 46 | 8 | 75 | 0 | 0 | 0 |
| poi-6.0.0 | 1102 | 79 | 77 | 1 | 1 | 62 | 834 | 0 | 0 |
| excelize-2.11.1 | 1596 | 243 | 159 | 23 | 2 | 72 | 61 | 0 | 0 |
| closedxml-0.105.1 | 991 | 32 | 20 | 995 | 3 | 66 | 49 | 0 | 0 |
| npoi-2.8.1 | 1026 | 50 | 93 | 1 | 1 | 61 | 924 | 0 | 0 |
| univer-1.6.3 | 1691 | 249 | 93 | 46 | 2 | 75 | 0 | 0 | 0 |
| epplus-8.7.3 | 1555 | 230 | 196 | 96 | 4 | 75 | 0 | 0 | 0 |

## Engine x family x status

### hyperformula-3.5.0-fullprec

| family | PASS | WRONG_VALUE | WRONG_ERROR | UNSUPPORTED | DIALECT_DIFF | CONTESTED | ERROR | CRASH | TIMEOUT |
|---|---|---|---|---|---|---|---|---|---|
| stats | 473 | 133 | 90 | 95 | 1 | 1 | 0 | 0 | 0 |
| financial | 187 | 13 | 25 | 208 | 0 | 6 | 0 | 0 | 0 |
| rounding | 121 | 10 | 9 | 0 | 2 | 22 | 0 | 0 | 0 |
| date | 452 | 16 | 21 | 0 | 5 | 12 | 0 | 0 | 0 |
| text | 185 | 13 | 7 | 10 | 0 | 33 | 0 | 0 | 0 |
| numeric | 3 | 1 | 0 | 0 | 1 | 1 | 0 | 0 | 0 |

Top non-PASS functions: NORMSDIST WRONG_ERROR x27; ODDLPRICE UNSUPPORTED x16; ODDLYIELD UNSUPPORTED x16; ODDFPRICE UNSUPPORTED x15; ODDFYIELD UNSUPPORTED x15; YIELD WRONG_ERROR x14; NORM.S.INV WRONG_VALUE x13; ERF.PRECISE UNSUPPORTED x13; PRICE UNSUPPORTED x13; TDIST WRONG_VALUE x12; BETAINV WRONG_ERROR x12; BETADIST WRONG_ERROR x11

Contested cases matched: decimal: 7; exact: 29; no-feb29-365: 1; no-feb29-365,openformula: 2; none: 19; openformula: 4; utf16: 13

### formulas-1.3.4

| family | PASS | WRONG_VALUE | WRONG_ERROR | UNSUPPORTED | DIALECT_DIFF | CONTESTED | ERROR | CRASH | TIMEOUT |
|---|---|---|---|---|---|---|---|---|---|
| stats | 672 | 22 | 44 | 44 | 0 | 1 | 10 | 0 | 0 |
| financial | 280 | 101 | 22 | 0 | 0 | 3 | 33 | 0 | 0 |
| rounding | 121 | 5 | 12 | 0 | 4 | 22 | 0 | 0 | 0 |
| date | 470 | 16 | 7 | 0 | 0 | 10 | 3 | 0 | 0 |
| text | 186 | 9 | 17 | 2 | 0 | 33 | 0 | 1 | 0 |
| numeric | 3 | 1 | 0 | 0 | 1 | 1 | 0 | 0 | 0 |

Top non-PASS functions: YIELD ERROR x14; ODDLPRICE WRONG_VALUE x13; ODDLYIELD WRONG_VALUE x13; LEGACY.CHIINV UNSUPPORTED x11; CHISQINV UNSUPPORTED x11; YEARFRAC WRONG_VALUE x10; SEARCH WRONG_ERROR x10; ODDFPRICE WRONG_VALUE x9; COUPNCD ERROR x8; ODDFYIELD WRONG_VALUE x8; VDB WRONG_VALUE x8; BETADIST WRONG_ERROR x8

Contested cases matched: decimal: 7; exact: 43; excel-documented: 1; none: 18; openformula: 1

### pycel-1.0b30

| family | PASS | WRONG_VALUE | WRONG_ERROR | UNSUPPORTED | DIALECT_DIFF | CONTESTED | ERROR | CRASH | TIMEOUT |
|---|---|---|---|---|---|---|---|---|---|
| stats | 98 | 0 | 2 | 684 | 0 | 1 | 8 | 0 | 0 |
| financial | 48 | 1 | 0 | 352 | 0 | 3 | 35 | 0 | 0 |
| rounding | 115 | 4 | 3 | 14 | 0 | 18 | 10 | 0 | 0 |
| date | 208 | 10 | 0 | 215 | 0 | 11 | 62 | 0 | 0 |
| text | 114 | 5 | 7 | 87 | 0 | 33 | 2 | 0 | 0 |
| numeric | 1 | 1 | 0 | 0 | 2 | 1 | 1 | 0 | 0 |

Top non-PASS functions: WEEKNUM UNSUPPORTED x136; WEEKDAY ERROR x52; NORM.S.DIST UNSUPPORTED x37; DAYS360 UNSUPPORTED x34; NORM.S.INV UNSUPPORTED x29; NORMSDIST UNSUPPORTED x27; NORMSINV UNSUPPORTED x25; T.DIST UNSUPPORTED x24; BINOMDIST UNSUPPORTED x24; XNPV UNSUPPORTED x21; TDIST UNSUPPORTED x20; CHISQ.DIST UNSUPPORTED x20

Contested cases matched: decimal: 9; exact: 36; excel-documented: 1; no-feb29-365: 1; no-feb29-365,openformula: 2; none: 14; openformula: 4

### hyperformula-3.5.0

| family | PASS | WRONG_VALUE | WRONG_ERROR | UNSUPPORTED | DIALECT_DIFF | CONTESTED | ERROR | CRASH | TIMEOUT |
|---|---|---|---|---|---|---|---|---|---|
| stats | 254 | 168 | 140 | 226 | 4 | 1 | 0 | 0 | 0 |
| financial | 150 | 42 | 33 | 208 | 0 | 6 | 0 | 0 | 0 |
| rounding | 114 | 9 | 17 | 0 | 2 | 22 | 0 | 0 | 0 |
| date | 383 | 63 | 21 | 22 | 5 | 12 | 0 | 0 | 0 |
| text | 184 | 13 | 8 | 10 | 0 | 33 | 0 | 0 | 0 |
| numeric | 3 | 0 | 2 | 0 | 0 | 1 | 0 | 0 | 0 |

Top non-PASS functions: YEARFRAC WRONG_VALUE x51; NORM.S.DIST UNSUPPORTED x35; NORMSDIST WRONG_ERROR x27; DAYS360 UNSUPPORTED x22; T.DIST UNSUPPORTED x22; BINOM.DIST UNSUPPORTED x20; BINOMDIST UNSUPPORTED x20; TDIST WRONG_VALUE x18; CHISQ.DIST UNSUPPORTED x18; NORM.S.INV WRONG_VALUE x16; NORMSINV WRONG_VALUE x16; ODDLPRICE UNSUPPORTED x16

Contested cases matched: decimal: 7; exact: 26; none: 23; openformula: 6; utf16: 13

### formulajs-4.6.1

| family | PASS | WRONG_VALUE | WRONG_ERROR | UNSUPPORTED | DIALECT_DIFF | CONTESTED | ERROR | CRASH | TIMEOUT |
|---|---|---|---|---|---|---|---|---|---|
| stats | 411 | 197 | 84 | 93 | 1 | 1 | 6 | 0 | 0 |
| financial | 180 | 44 | 16 | 193 | 0 | 3 | 3 | 0 | 0 |
| rounding | 131 | 7 | 4 | 0 | 0 | 22 | 0 | 0 | 0 |
| date | 403 | 78 | 10 | 0 | 2 | 10 | 3 | 0 | 0 |
| text | 167 | 15 | 28 | 4 | 0 | 33 | 1 | 0 | 0 |
| numeric | 3 | 1 | 0 | 0 | 1 | 1 | 0 | 0 | 0 |

Top non-PASS functions: WEEKNUM WRONG_VALUE x47; NORMSDIST WRONG_VALUE x27; T.DIST WRONG_ERROR x24; ODDLPRICE UNSUPPORTED x16; ODDLYIELD UNSUPPORTED x16; YIELD UNSUPPORTED x16; YEARFRAC WRONG_VALUE x15; ODDFPRICE UNSUPPORTED x15; ODDFYIELD UNSUPPORTED x15; NORM.S.INV WRONG_VALUE x13; ERF.PRECISE UNSUPPORTED x13; PRICE UNSUPPORTED x13

Contested cases matched: decimal: 9; exact: 25; no-feb29-365: 1; no-feb29-365,openformula: 2; none: 14; openformula: 4; utf16: 15

### xlcalculator-0.5.0

| family | PASS | WRONG_VALUE | WRONG_ERROR | UNSUPPORTED | DIALECT_DIFF | CONTESTED | ERROR | CRASH | TIMEOUT |
|---|---|---|---|---|---|---|---|---|---|
| stats | 63 | 0 | 1 | 715 | 0 | 1 | 13 | 0 | 0 |
| financial | 98 | 18 | 0 | 299 | 0 | 3 | 21 | 0 | 0 |
| rounding | 117 | 4 | 3 | 14 | 0 | 22 | 4 | 0 | 0 |
| date | 249 | 24 | 5 | 211 | 1 | 11 | 5 | 0 | 0 |
| text | 88 | 4 | 6 | 117 | 0 | 33 | 0 | 0 | 0 |
| numeric | 2 | 1 | 0 | 0 | 1 | 1 | 1 | 0 | 0 |

Top non-PASS functions: WEEKNUM UNSUPPORTED x136; NORM.S.DIST UNSUPPORTED x37; DAYS360 UNSUPPORTED x34; NORM.S.INV UNSUPPORTED x29; NORMSDIST UNSUPPORTED x27; NORMSINV UNSUPPORTED x25; T.DIST UNSUPPORTED x24; BINOMDIST UNSUPPORTED x24; YEARFRAC WRONG_VALUE x21; TDIST UNSUPPORTED x20; CHISQ.DIST UNSUPPORTED x20; BINOM.DIST UNSUPPORTED x20

Contested cases matched: decimal: 8; exact: 35; no-feb29-365: 1; no-feb29-365,openformula: 2; none: 21; openformula: 4

### ironcalc-0.9.1-py

| family | PASS | WRONG_VALUE | WRONG_ERROR | UNSUPPORTED | DIALECT_DIFF | CONTESTED | ERROR | CRASH | TIMEOUT |
|---|---|---|---|---|---|---|---|---|---|
| stats | 586 | 95 | 65 | 44 | 2 | 1 | 0 | 0 | 0 |
| financial | 356 | 60 | 17 | 0 | 0 | 6 | 0 | 0 | 0 |
| rounding | 126 | 4 | 12 | 0 | 0 | 22 | 0 | 0 | 0 |
| date | 484 | 2 | 3 | 0 | 5 | 12 | 0 | 0 | 0 |
| text | 206 | 4 | 3 | 2 | 0 | 33 | 0 | 0 | 0 |
| numeric | 3 | 1 | 0 | 0 | 1 | 1 | 0 | 0 | 0 |

Top non-PASS functions: NORM.S.DIST WRONG_VALUE x14; NORMSDIST WRONG_VALUE x14; LOGNORMDIST WRONG_ERROR x12; LEGACY.CHIINV UNSUPPORTED x11; CHISQINV UNSUPPORTED x11; LOGINV WRONG_ERROR x11; ERF WRONG_VALUE x9; VDB WRONG_VALUE x9; ODDFYIELD WRONG_VALUE x8; BETADIST WRONG_ERROR x8; ERFC.PRECISE WRONG_VALUE x7; XNPV WRONG_ERROR x6

Contested cases matched: decimal: 13; exact: 36; excel-documented: 1; no-feb29-365: 1; no-feb29-365,openformula: 2; none: 16; openformula: 6

### fast-formula-parser-1.0.19

| family | PASS | WRONG_VALUE | WRONG_ERROR | UNSUPPORTED | DIALECT_DIFF | CONTESTED | ERROR | CRASH | TIMEOUT |
|---|---|---|---|---|---|---|---|---|---|
| stats | 278 | 87 | 10 | 416 | 1 | 1 | 0 | 0 | 0 |
| financial | 29 | 0 | 0 | 404 | 0 | 6 | 0 | 0 | 0 |
| rounding | 118 | 13 | 9 | 0 | 2 | 22 | 0 | 0 | 0 |
| date | 399 | 87 | 7 | 0 | 1 | 12 | 0 | 0 | 0 |
| text | 161 | 7 | 12 | 35 | 0 | 33 | 0 | 0 | 0 |
| numeric | 3 | 1 | 0 | 0 | 1 | 1 | 0 | 0 | 0 |

Top non-PASS functions: WEEKNUM WRONG_VALUE x44; NORMSDIST UNSUPPORTED x27; NORMSINV UNSUPPORTED x25; BINOMDIST UNSUPPORTED x24; XNPV UNSUPPORTED x21; TDIST UNSUPPORTED x20; YEARFRAC WRONG_VALUE x17; NORMDIST UNSUPPORTED x16; ODDLPRICE UNSUPPORTED x16; ODDLYIELD UNSUPPORTED x16; YIELD UNSUPPORTED x16; ODDFPRICE UNSUPPORTED x15

Contested cases matched: decimal: 6; exact: 21; excel-documented: 1; none: 31; openformula: 1; utf16: 15

### socialcalc-3.2.0

| family | PASS | WRONG_VALUE | WRONG_ERROR | UNSUPPORTED | DIALECT_DIFF | CONTESTED | ERROR | CRASH | TIMEOUT |
|---|---|---|---|---|---|---|---|---|---|
| stats | 106 | 0 | 6 | 680 | 0 | 1 | 0 | 0 | 0 |
| financial | 135 | 12 | 9 | 277 | 0 | 6 | 0 | 0 | 0 |
| rounding | 109 | 16 | 6 | 0 | 4 | 29 | 0 | 0 | 0 |
| date | 390 | 13 | 40 | 45 | 0 | 18 | 0 | 0 | 0 |
| text | 147 | 6 | 7 | 46 | 0 | 38 | 3 | 0 | 0 |
| numeric | 4 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 |

Top non-PASS functions: NORM.S.DIST UNSUPPORTED x37; WEEKDAY WRONG_ERROR x35; DAYS360 UNSUPPORTED x34; NORM.S.INV UNSUPPORTED x29; NORMSDIST UNSUPPORTED x27; NORMSINV UNSUPPORTED x25; T.DIST UNSUPPORTED x24; BINOMDIST UNSUPPORTED x24; TDIST UNSUPPORTED x20; CHISQ.DIST UNSUPPORTED x20; BINOM.DIST UNSUPPORTED x20; ERF UNSUPPORTED x20

Contested cases matched: decimal: 10; decimal,excel-documented: 4; exact: 28; exact,excel-documented: 1; excel-documented,ieee754: 1; ieee754: 1; none: 37; utf16: 13

### ironcalc-0.9.1

| family | PASS | WRONG_VALUE | WRONG_ERROR | UNSUPPORTED | DIALECT_DIFF | CONTESTED | ERROR | CRASH | TIMEOUT |
|---|---|---|---|---|---|---|---|---|---|
| stats | 586 | 95 | 65 | 44 | 2 | 1 | 0 | 0 | 0 |
| financial | 356 | 60 | 17 | 0 | 0 | 6 | 0 | 0 | 0 |
| rounding | 126 | 4 | 12 | 0 | 0 | 22 | 0 | 0 | 0 |
| date | 484 | 2 | 3 | 0 | 5 | 12 | 0 | 0 | 0 |
| text | 206 | 4 | 3 | 2 | 0 | 33 | 0 | 0 | 0 |
| numeric | 3 | 1 | 0 | 0 | 1 | 1 | 0 | 0 | 0 |

Top non-PASS functions: NORM.S.DIST WRONG_VALUE x14; NORMSDIST WRONG_VALUE x14; LOGNORMDIST WRONG_ERROR x12; LEGACY.CHIINV UNSUPPORTED x11; CHISQINV UNSUPPORTED x11; LOGINV WRONG_ERROR x11; ERF WRONG_VALUE x9; VDB WRONG_VALUE x9; ODDFYIELD WRONG_VALUE x8; BETADIST WRONG_ERROR x8; ERFC.PRECISE WRONG_VALUE x7; XNPV WRONG_ERROR x6

Contested cases matched: decimal: 13; exact: 36; excel-documented: 1; no-feb29-365: 1; no-feb29-365,openformula: 2; none: 16; openformula: 6

### poi-6.0.0

| family | PASS | WRONG_VALUE | WRONG_ERROR | UNSUPPORTED | DIALECT_DIFF | CONTESTED | ERROR | CRASH | TIMEOUT |
|---|---|---|---|---|---|---|---|---|---|
| stats | 266 | 34 | 53 | 0 | 0 | 0 | 440 | 0 | 0 |
| financial | 80 | 20 | 4 | 0 | 0 | 2 | 333 | 0 | 0 |
| rounding | 126 | 4 | 3 | 0 | 0 | 18 | 13 | 0 | 0 |
| date | 456 | 12 | 4 | 1 | 1 | 10 | 22 | 0 | 0 |
| text | 169 | 9 | 13 | 0 | 0 | 31 | 26 | 0 | 0 |
| numeric | 5 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |

Top non-PASS functions: NORM.S.DIST WRONG_ERROR x37; BINOMDIST ERROR x24; BINOM.DIST ERROR x22; XNPV ERROR x21; CHISQ.DIST ERROR x21; ERF ERROR x20; GAMMALN ERROR x19; ODDLPRICE ERROR x16; ODDLYIELD ERROR x16; YIELD ERROR x16; GAMMALN.PRECISE ERROR x15; ODDFPRICE ERROR x15

Contested cases matched: decimal: 16; exact: 16; no-feb29-365: 1; no-feb29-365,openformula: 2; none: 9; openformula: 5; utf16: 13

### excelize-2.11.1

| family | PASS | WRONG_VALUE | WRONG_ERROR | UNSUPPORTED | DIALECT_DIFF | CONTESTED | ERROR | CRASH | TIMEOUT |
|---|---|---|---|---|---|---|---|---|---|
| stats | 534 | 118 | 82 | 6 | 0 | 0 | 53 | 0 | 0 |
| financial | 282 | 89 | 45 | 16 | 0 | 5 | 2 | 0 | 0 |
| rounding | 121 | 7 | 14 | 0 | 0 | 22 | 0 | 0 | 0 |
| date | 475 | 14 | 3 | 1 | 1 | 11 | 1 | 0 | 0 |
| text | 182 | 14 | 15 | 0 | 0 | 33 | 4 | 0 | 0 |
| numeric | 2 | 1 | 0 | 0 | 1 | 1 | 1 | 0 | 0 |

Top non-PASS functions: NORM.S.INV WRONG_VALUE x28; NORMSINV WRONG_VALUE x24; YIELD UNSUPPORTED x14; ODDFPRICE WRONG_VALUE x12; LOGNORMDIST WRONG_ERROR x12; ODDFYIELD WRONG_ERROR x11; LEGACY.CHIINV ERROR x11; CHISQINV ERROR x11; LOGINV WRONG_ERROR x11; IRR WRONG_VALUE x10; AMORLINC WRONG_ERROR x9; VDB WRONG_VALUE x9

Contested cases matched: decimal: 7; exact: 23; excel-documented: 2; no-feb29-365: 1; no-feb29-365,openformula: 2; none: 20; openformula: 6; simple-case-mapping: 6; utf16: 5

### closedxml-0.105.1

| family | PASS | WRONG_VALUE | WRONG_ERROR | UNSUPPORTED | DIALECT_DIFF | CONTESTED | ERROR | CRASH | TIMEOUT |
|---|---|---|---|---|---|---|---|---|---|
| stats | 163 | 4 | 4 | 611 | 0 | 1 | 10 | 0 | 0 |
| financial | 48 | 6 | 0 | 363 | 0 | 3 | 19 | 0 | 0 |
| rounding | 122 | 5 | 4 | 0 | 2 | 18 | 13 | 0 | 0 |
| date | 471 | 13 | 6 | 0 | 0 | 10 | 6 | 0 | 0 |
| text | 185 | 3 | 6 | 21 | 0 | 33 | 0 | 0 | 0 |
| numeric | 2 | 1 | 0 | 0 | 1 | 1 | 1 | 0 | 0 |

Top non-PASS functions: NORM.S.DIST UNSUPPORTED x37; NORM.S.INV UNSUPPORTED x29; NORMSDIST UNSUPPORTED x27; NORMSINV UNSUPPORTED x25; T.DIST UNSUPPORTED x24; XNPV UNSUPPORTED x21; TDIST UNSUPPORTED x20; CHISQ.DIST UNSUPPORTED x20; ERF UNSUPPORTED x20; GAMMALN UNSUPPORTED x17; NORMDIST UNSUPPORTED x16; ODDLPRICE UNSUPPORTED x16

Contested cases matched: decimal: 7; exact: 23; none: 24; openformula-alt: 1; simple-case-mapping: 5; utf16: 6

### npoi-2.8.1

| family | PASS | WRONG_VALUE | WRONG_ERROR | UNSUPPORTED | DIALECT_DIFF | CONTESTED | ERROR | CRASH | TIMEOUT |
|---|---|---|---|---|---|---|---|---|---|
| stats | 212 | 8 | 52 | 0 | 0 | 0 | 521 | 0 | 0 |
| financial | 79 | 19 | 6 | 0 | 0 | 2 | 333 | 0 | 0 |
| rounding | 123 | 7 | 2 | 0 | 0 | 18 | 14 | 0 | 0 |
| date | 457 | 4 | 6 | 1 | 1 | 9 | 28 | 0 | 0 |
| text | 151 | 12 | 27 | 0 | 0 | 31 | 27 | 0 | 0 |
| numeric | 4 | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 0 |

Top non-PASS functions: NORM.S.DIST WRONG_ERROR x37; T.DIST ERROR x25; BINOMDIST ERROR x24; BINOM.DIST ERROR x22; XNPV ERROR x21; CHISQ.DIST ERROR x21; ERF ERROR x20; GAMMALN ERROR x19; ODDLPRICE ERROR x16; ODDLYIELD ERROR x16; YIELD ERROR x16; GAMMALN.PRECISE ERROR x15

Contested cases matched: decimal: 9; exact: 13; nfc: 1; no-feb29-365: 1; no-feb29-365,openformula: 2; none: 18; openformula: 5; simple-case-mapping: 6; utf16: 6

### univer-1.6.3

| family | PASS | WRONG_VALUE | WRONG_ERROR | UNSUPPORTED | DIALECT_DIFF | CONTESTED | ERROR | CRASH | TIMEOUT |
|---|---|---|---|---|---|---|---|---|---|
| stats | 552 | 135 | 60 | 44 | 1 | 1 | 0 | 0 | 0 |
| financial | 327 | 94 | 12 | 0 | 0 | 6 | 0 | 0 | 0 |
| rounding | 125 | 5 | 12 | 0 | 0 | 22 | 0 | 0 | 0 |
| date | 475 | 13 | 6 | 0 | 0 | 12 | 0 | 0 | 0 |
| text | 209 | 1 | 3 | 2 | 0 | 33 | 0 | 0 | 0 |
| numeric | 3 | 1 | 0 | 0 | 1 | 1 | 0 | 0 | 0 |

Top non-PASS functions: NORM.S.INV WRONG_VALUE x13; ODDFPRICE WRONG_VALUE x13; TDIST WRONG_VALUE x12; ODDFYIELD WRONG_VALUE x12; LOGNORMDIST WRONG_ERROR x12; LEGACY.CHIINV UNSUPPORTED x11; CHISQINV UNSUPPORTED x11; LOGINV WRONG_ERROR x11; T.DIST WRONG_VALUE x10; NORMSINV WRONG_VALUE x9; ODDLPRICE WRONG_VALUE x9; VDB WRONG_VALUE x9

Contested cases matched: decimal: 15; exact: 21; excel-documented: 1; none: 23; openformula: 2; utf16: 13

### epplus-8.7.3

| family | PASS | WRONG_VALUE | WRONG_ERROR | UNSUPPORTED | DIALECT_DIFF | CONTESTED | ERROR | CRASH | TIMEOUT |
|---|---|---|---|---|---|---|---|---|---|
| stats | 558 | 89 | 62 | 83 | 0 | 1 | 0 | 0 | 0 |
| financial | 261 | 92 | 70 | 9 | 1 | 6 | 0 | 0 | 0 |
| rounding | 123 | 10 | 9 | 0 | 0 | 22 | 0 | 0 | 0 |
| date | 440 | 24 | 28 | 0 | 2 | 12 | 0 | 0 | 0 |
| text | 171 | 14 | 26 | 4 | 0 | 33 | 0 | 0 | 0 |
| numeric | 2 | 1 | 1 | 0 | 1 | 1 | 0 | 0 | 0 |

Top non-PASS functions: WEEKNUM WRONG_ERROR x24; TDIST WRONG_VALUE x20; ODDFPRICE WRONG_VALUE x14; YIELD WRONG_ERROR x14; LOGNORMDIST UNSUPPORTED x13; LEGACY.CHIINV UNSUPPORTED x11; CHISQINV UNSUPPORTED x11; SEARCH WRONG_ERROR x10; ODDLPRICE WRONG_VALUE x10; ODDLYIELD WRONG_VALUE x10; LOGINV UNSUPPORTED x10; TINV UNSUPPORTED x9

Contested cases matched: decimal: 15; exact: 11; no-feb29-365: 1; no-feb29-365,openformula: 2; none: 28; openformula: 6; simple-case-mapping: 6; utf16: 6

## Judged under every basis order

The same answers re-judged under each dialect's basis order (`scripts/analyze.py`; `results/rescored.json`).

### Judged with the 'excel' basis order (excel-documented > exact > openformula)

| engine | claimed dialect | stats | financial | rounding | date | text | numeric | all |
|---|---|---|---|---|---|---|---|---|
| closedxml-0.105.1 | excel | 163/793 (21%) | 48/439 (11%) | 122/164 (74%) | 471/506 (93%) | 185/248 (75%) | 2/6 (33%) | 991/2156 (46%) |
| epplus-8.7.3 | excel | 558/793 (70%) | 261/439 (59%) | 123/164 (75%) | 440/506 (87%) | 171/248 (69%) | 2/6 (33%) | 1555/2156 (72%) |
| excelize-2.11.1 | excel | 534/793 (67%) | 282/439 (64%) | 121/164 (74%) | 475/506 (94%) | 182/248 (73%) | 2/6 (33%) | 1596/2156 (74%) |
| fast-formula-parser-1.0.19 | excel | 278/793 (35%) | 29/439 (7%) | 118/164 (72%) | 399/506 (79%) | 161/248 (65%) | 3/6 (50%) | 988/2156 (46%) |
| formulajs-4.6.1 | excel | 411/793 (52%) | 180/439 (41%) | 131/164 (80%) | 403/506 (80%) | 167/248 (67%) | 3/6 (50%) | 1295/2156 (60%) |
| formulas-1.3.4 | excel | 672/793 (85%) | 280/439 (64%) | 121/164 (74%) | 470/506 (93%) | 186/248 (75%) | 3/6 (50%) | 1732/2156 (80%) |
| hyperformula-3.5.0-fullprec | excel | 473/793 (60%) | 187/439 (43%) | 121/164 (74%) | 452/506 (89%) | 185/248 (75%) | 3/6 (50%) | 1421/2156 (66%) |
| hyperformula-3.5.0 | excel | 254/793 (32%) | 150/439 (34%) | 114/164 (70%) | 383/506 (76%) | 184/248 (74%) | 3/6 (50%) | 1088/2156 (50%) |
| ironcalc-0.9.1-py | excel | 586/793 (74%) | 356/439 (81%) | 126/164 (77%) | 484/506 (96%) | 206/248 (83%) | 3/6 (50%) | 1761/2156 (82%) |
| ironcalc-0.9.1 | excel | 586/793 (74%) | 356/439 (81%) | 126/164 (77%) | 484/506 (96%) | 206/248 (83%) | 3/6 (50%) | 1761/2156 (82%) |
| npoi-2.8.1 | excel | 212/793 (27%) | 79/439 (18%) | 123/164 (75%) | 457/506 (90%) | 151/248 (61%) | 4/6 (67%) | 1026/2156 (48%) |
| poi-6.0.0 | excel | 266/793 (34%) | 80/439 (18%) | 126/164 (77%) | 456/506 (90%) | 169/248 (68%) | 5/6 (83%) | 1102/2156 (51%) |
| pycel-1.0b30 | excel | 98/793 (12%) | 48/439 (11%) | 115/164 (70%) | 208/506 (41%) | 114/248 (46%) | 1/6 (17%) | 584/2156 (27%) |
| socialcalc-3.2.0 | own | 106/793 (13%) | 135/439 (31%) | 117/164 (71%) | 391/506 (77%) | 145/248 (58%) | 3/6 (50%) | 897/2156 (42%) |
| univer-1.6.3 | excel | 552/793 (70%) | 327/439 (74%) | 125/164 (76%) | 475/506 (94%) | 209/248 (84%) | 3/6 (50%) | 1691/2156 (78%) |
| xlcalculator-0.5.0 | excel | 63/793 (8%) | 98/439 (22%) | 117/164 (71%) | 249/506 (49%) | 88/248 (35%) | 2/6 (33%) | 617/2156 (29%) |

### Judged with the 'openformula' basis order (openformula > exact > excel-documented)

| engine | claimed dialect | stats | financial | rounding | date | text | numeric | all |
|---|---|---|---|---|---|---|---|---|
| closedxml-0.105.1 | excel | 163/793 (21%) | 49/439 (11%) | 113/164 (69%) | 465/506 (92%) | 181/247 (73%) | 3/7 (43%) | 974/2156 (45%) |
| epplus-8.7.3 | excel | 558/793 (70%) | 262/439 (60%) | 112/164 (68%) | 436/506 (86%) | 172/247 (70%) | 3/7 (43%) | 1543/2156 (72%) |
| excelize-2.11.1 | excel | 534/793 (67%) | 282/439 (64%) | 110/164 (67%) | 470/506 (93%) | 177/247 (72%) | 1/7 (14%) | 1574/2156 (73%) |
| fast-formula-parser-1.0.19 | excel | 279/793 (35%) | 30/439 (7%) | 109/164 (66%) | 395/506 (78%) | 156/247 (63%) | 3/7 (43%) | 972/2156 (45%) |
| formulajs-4.6.1 | excel | 412/793 (52%) | 180/439 (41%) | 120/164 (73%) | 399/506 (79%) | 168/247 (68%) | 4/7 (57%) | 1283/2156 (60%) |
| formulas-1.3.4 | excel | 672/793 (85%) | 280/439 (64%) | 115/164 (70%) | 464/506 (92%) | 187/247 (76%) | 4/7 (57%) | 1722/2156 (80%) |
| hyperformula-3.5.0-fullprec | excel | 474/793 (60%) | 187/439 (43%) | 112/164 (68%) | 451/506 (89%) | 179/247 (72%) | 4/7 (57%) | 1407/2156 (65%) |
| hyperformula-3.5.0 | excel | 258/793 (33%) | 150/439 (34%) | 105/164 (64%) | 380/506 (75%) | 177/247 (72%) | 1/7 (14%) | 1071/2156 (50%) |
| ironcalc-0.9.1-py | excel | 588/793 (74%) | 356/439 (81%) | 115/164 (70%) | 483/506 (95%) | 200/247 (81%) | 4/7 (57%) | 1746/2156 (81%) |
| ironcalc-0.9.1 | excel | 588/793 (74%) | 356/439 (81%) | 115/164 (70%) | 483/506 (95%) | 200/247 (81%) | 4/7 (57%) | 1746/2156 (81%) |
| npoi-2.8.1 | excel | 212/793 (27%) | 79/439 (18%) | 112/164 (68%) | 452/506 (89%) | 152/247 (62%) | 4/7 (57%) | 1011/2156 (47%) |
| poi-6.0.0 | excel | 266/793 (34%) | 80/439 (18%) | 115/164 (70%) | 451/506 (89%) | 170/247 (69%) | 4/7 (57%) | 1086/2156 (50%) |
| pycel-1.0b30 | excel | 98/793 (12%) | 49/439 (11%) | 108/164 (66%) | 202/506 (40%) | 116/247 (47%) | 3/7 (43%) | 576/2156 (27%) |
| socialcalc-3.2.0 | own | 106/793 (13%) | 135/439 (31%) | 109/164 (66%) | 390/506 (77%) | 147/247 (60%) | 4/7 (57%) | 891/2156 (41%) |
| univer-1.6.3 | excel | 553/793 (70%) | 327/439 (74%) | 114/164 (70%) | 469/506 (93%) | 203/247 (82%) | 4/7 (57%) | 1670/2156 (77%) |
| xlcalculator-0.5.0 | excel | 63/793 (8%) | 98/439 (22%) | 110/164 (67%) | 247/506 (49%) | 89/247 (36%) | 2/7 (29%) | 609/2156 (28%) |

### Judged with the 'own' basis order (exact > openformula > excel-documented)

| engine | claimed dialect | stats | financial | rounding | date | text | numeric | all |
|---|---|---|---|---|---|---|---|---|
| closedxml-0.105.1 | excel | 163/793 (21%) | 49/439 (11%) | 113/164 (69%) | 465/506 (92%) | 181/247 (73%) | 3/7 (43%) | 974/2156 (45%) |
| epplus-8.7.3 | excel | 558/793 (70%) | 262/439 (60%) | 112/164 (68%) | 436/506 (86%) | 172/247 (70%) | 3/7 (43%) | 1543/2156 (72%) |
| excelize-2.11.1 | excel | 534/793 (67%) | 282/439 (64%) | 110/164 (67%) | 470/506 (93%) | 177/247 (72%) | 1/7 (14%) | 1574/2156 (73%) |
| fast-formula-parser-1.0.19 | excel | 278/793 (35%) | 30/439 (7%) | 109/164 (66%) | 395/506 (78%) | 156/247 (63%) | 3/7 (43%) | 971/2156 (45%) |
| formulajs-4.6.1 | excel | 411/793 (52%) | 180/439 (41%) | 120/164 (73%) | 399/506 (79%) | 168/247 (68%) | 4/7 (57%) | 1282/2156 (59%) |
| formulas-1.3.4 | excel | 672/793 (85%) | 280/439 (64%) | 115/164 (70%) | 464/506 (92%) | 187/247 (76%) | 4/7 (57%) | 1722/2156 (80%) |
| hyperformula-3.5.0-fullprec | excel | 473/793 (60%) | 187/439 (43%) | 112/164 (68%) | 451/506 (89%) | 179/247 (72%) | 4/7 (57%) | 1406/2156 (65%) |
| hyperformula-3.5.0 | excel | 254/793 (32%) | 150/439 (34%) | 105/164 (64%) | 380/506 (75%) | 177/247 (72%) | 1/7 (14%) | 1067/2156 (49%) |
| ironcalc-0.9.1-py | excel | 586/793 (74%) | 356/439 (81%) | 115/164 (70%) | 483/506 (95%) | 200/247 (81%) | 4/7 (57%) | 1744/2156 (81%) |
| ironcalc-0.9.1 | excel | 586/793 (74%) | 356/439 (81%) | 115/164 (70%) | 483/506 (95%) | 200/247 (81%) | 4/7 (57%) | 1744/2156 (81%) |
| npoi-2.8.1 | excel | 212/793 (27%) | 79/439 (18%) | 112/164 (68%) | 452/506 (89%) | 152/247 (62%) | 4/7 (57%) | 1011/2156 (47%) |
| poi-6.0.0 | excel | 266/793 (34%) | 80/439 (18%) | 115/164 (70%) | 451/506 (89%) | 170/247 (69%) | 4/7 (57%) | 1086/2156 (50%) |
| pycel-1.0b30 | excel | 98/793 (12%) | 49/439 (11%) | 108/164 (66%) | 202/506 (40%) | 116/247 (47%) | 3/7 (43%) | 576/2156 (27%) |
| socialcalc-3.2.0 | own | 106/793 (13%) | 135/439 (31%) | 109/164 (66%) | 390/506 (77%) | 147/247 (60%) | 4/7 (57%) | 891/2156 (41%) |
| univer-1.6.3 | excel | 552/793 (70%) | 327/439 (74%) | 114/164 (70%) | 469/506 (93%) | 203/247 (82%) | 4/7 (57%) | 1669/2156 (77%) |
| xlcalculator-0.5.0 | excel | 63/793 (8%) | 98/439 (22%) | 110/164 (67%) | 247/506 (49%) | 89/247 (36%) | 2/7 (29%) | 609/2156 (28%) |

## Verified candidate bugs per engine (findings/CLASSIFICATION.md)

| engine | NEW | PARTLY KNOWN | KNOWN | UNCONFIRMED |
|---|---|---|---|---|
| ironcalc | 3 | 0 | 3 | 2 |
| hyperformula | 1 | 1 | 8 | 0 |
| formulajs | 5 | 2 | 9 | 0 |
| ffp | 10 | 0 | 0 | 0 |
| formulas | 7 | 0 | 1 | 2 |
| pycel | 4 | 0 | 4 | 0 |
| xlcalculator | 10 | 0 | 0 | 0 |
| socialcalc | 7 | 0 | 0 | 0 |
| poi | 18 | 0 | 1 | 1 |
| excelize | 22 | 4 | 4 | 2 |
| closedxml | 10 | 0 | 2 | 1 |
| npoi | 26 | 3 | 0 | 1 |
| univer | 7 | 1 | 2 | 1 |
| epplus | 35 | 1 | 0 | 1 |
