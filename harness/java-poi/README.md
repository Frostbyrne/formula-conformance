# Apache POI harness

`poi-6.0.0`: the Apache POI formula evaluator (`XSSFWorkbook` + `XSSFFormulaEvaluator`), dialect `excel`,
speaking the JSON-lines protocol of `../README.md`.

```sh
./build.sh      # curl pinned jars from Maven Central into lib/ (sha1-checked), javac into classes/, prints info
./run.sh        # the harness process (what impls.json starts)
```

`lib/` (~20 MB) and `classes/` are regenerable and git-ignored; `rm -rf lib classes` to clean.

## Versions

| artifact | version |
|---|---|
| poi, poi-ooxml, poi-ooxml-lite | 6.0.0 (latest on Maven Central, 2026-12-10) |
| xmlbeans | 5.4.1 |
| log4j-api | 2.26.1 (no log4j-core: logging is a no-op, status logger off) |
| commons-codec / -collections4 / -math3 / -io / -compress / -lang3 | 1.23.0 / 4.6.0 / 3.6.1 / 2.22.0 / 1.28.0 / 3.18.0 |
| SparseBitSet | 1.3 |

Versions are the ones declared in the poi / poi-ooxml / commons-compress 6.0.0-era POMs.  Optional
poi-ooxml dependencies (xmlsec, Bouncy Castle, PDFBox, Batik, curvesapi) are not needed for formula
evaluation and are not fetched.

**JDK.** POI 6.0.0 does not run on the system OpenJDK 1.8 (`/usr/bin/java`), so the harness uses the
local OpenJDK 26.0.2 at `/usr/lib/jvm/java-26-openjdk` (override with `JAVA_HOME`).  No JDK download was
needed.  `run.sh` pins the JVM to one core (`taskset -c ${POI_CPU:-3}`, `-XX:ActiveProcessorCount=1`,
serial GC, `-Xmx768m`).

## How a case is evaluated

Fresh `XSSFWorkbook` per case with one sheet `Sheet1`.  Input cells use the typed `setCellValue`
overloads (double / String / boolean), so text is never parsed.  The formula (leading `=` stripped) is
set on `Z100` with `Cell.setCellFormula` and evaluated with `FormulaEvaluator.evaluate(cell)`.

| POI outcome | reported as |
|---|---|
| `CellValue` NUMERIC | `{"t":"n"}` (dates are 1900-system serials; POI keeps Excel's fictitious 1900-02-29) |
| NUMERIC that is NaN / +-Infinity | `{"t":"n","v":"NaN"/"Infinity"/"-Infinity"}` (never matches; as in harness/js) |
| STRING / BOOLEAN | `{"t":"s"}` / `{"t":"b"}` |
| ERROR | `{"t":"e","v":FormulaError.forInt(code).getString()}` |
| BLANK (formula refers to an empty cell) | `{"t":"n","v":0}` |
| `NotImplementedException` / `NotImplementedFunctionException` | `"err:not implemented: <FUNC>"` |
| `FormulaParseException` from `setCellFormula` | `"err:parse: <message>"` |
| any other exception | `"err:<Class>: <message>"` |

**Unsupported functions are `err:`, not `#NAME?`.**  POI never returns `#NAME?` for a missing function:
both functions it knows but does not implement (e.g. `ERF`, `YIELD`, `BINOM.DIST`) and completely unknown
names (`FOOBAR(1)`) raise `NotImplementedFunctionException` from `evaluate()`.  Because that is an
exception rather than a cell value, the harness reports it as `"err:not implemented: <FUNC>"`, so the
driver counts these rows as ERROR, not UNSUPPORTED.  When classifying, rows whose `got` starts with
`err:not implemented:` are class (a) (unsupported), and `err:parse:` rows are formulas POI's parser
rejects (see below).

Per-case guard: each case runs on a worker thread with a 15 s deadline; on expiry the case is
`"err:engine hang ..."` and the thread is abandoned (Java cannot kill it); after two abandoned threads
the process exits after answering, and the driver restarts it.  No case hit the guard in the full run.

## Full-run notes (2,156 judged cases, ~7 s)

* ERROR 834 = 751 `not implemented` (102 distinct functions; mostly Analysis-ToolPak financial
  functions, the error-function and chi-square/binomial families, legacy statistical names) + 83 `parse`.
* Parse errors: `T.INV` and `T.INV.2T` fail with "Dotted range (full row or column) expression 'T.INV'
  must have exactly 2 dots" (POI's parser reads them as a range; `NORM.S.INV` parses fine; prefixing
  `_xlfn.` turns it into "not implemented"); arity is checked at parse time, so one-argument `ROUND`,
  3-argument `GAMMADIST`, 6-argument `BETADIST` etc. are parse errors rather than `#VALUE!`/`#N/A`;
  a few OpenFormula-suite rows are malformed formulas.
* Values that look like engine behaviour (not harness mapping): `CODE("A")` returns the *string* "65"
  (confirmed with `ISTEXT(CODE("A"))` = TRUE); `NORM.S.DIST` returns `#VALUE!` for every input;
  `NORMSDIST(x<0)` returns `#NUM!`; `NORM.S.INV(1E-20)` returns -Infinity; `TIMEVALUE("06:05")` is off by
  ~3e-12 from `TIME(6,5,0)`; `SEARCH` wildcards give `#VALUE!`.  These are candidates only and have not
  been through the class (c) verification steps.
