# harness/dotnet-closedxml -- ClosedXML (.NET) formula engine

`run.sh` starts `bin/Release/net10.0/harness.dll`, which speaks the JSON-lines protocol of `../README.md`.
Build: `./build.sh` (.NET SDK 10; about 160 MB, all regenerable; clean with
`rm -rf .nuget obj bin .dotnet-home`).  `NUGET_PACKAGES` and the CLI home live inside this directory.

| impls.json name   | engine (pinned)                                        | runtime              | dialect |
|-------------------|--------------------------------------------------------|----------------------|---------|
| closedxml-0.105.1 | ClosedXML 0.105.1 (NuGet, latest release on 2026-12-10) | .NET 10 (SDK 10.0.301) | excel |

The direct pin is `Version="[0.105.1]"` in `harness.csproj`; transitive packages are locked in
`packages.lock.json` (ClosedXML.Parser 2.0.0, DocumentFormat.OpenXml 3.1.1, ExcelNumberFormat 1.1.0,
RBush.Signed 4.0.0, SixLabors.Fonts 1.0.0, System.IO.Packaging 8.0.1); `build.sh` restores in
`--locked-mode` once the lock file exists.

## How the engine is driven

* Per case: `new XLWorkbook()`, one sheet `Sheet1`; input cells via `IXLCell.Value`
  (number -> Number, string -> Text stored verbatim, not parsed; bool -> Boolean).
* The formula (leading `=` stripped) is assigned to Z100 with `IXLCell.FormulaA1`; the result is read
  with `IXLCell.Value`, which makes ClosedXML evaluate the dirty formula.
* Process culture fixed to en-US (ICU enabled, `LANG/LC_ALL=en_US.UTF-8`, `TZ=UTC`); ClosedXML uses the
  current culture for text<->number conversion and casing.  With `InvariantGlobalization=true`
  .NET's invariant casing leaves `UPPER("ı")` unchanged, so ICU is deliberately kept on.
* Pinned to one core (`taskset`, `DOTNET_PROCESSOR_COUNT=1`, workstation GC); the driver adds `nice -n 19`.

## Result mapping (harness decisions)

* `XLCellValue` Number -> `t:n`, Text -> `t:s`, Boolean -> `t:b`, Blank -> number 0,
  DateTime/TimeSpan -> serial via ClosedXML's own `GetUnifiedNumber()` (1900 system).
* `XLError` -> Excel text: NullValue `#NULL!`, DivisionByZero `#DIV/0!`, IncompatibleValue `#VALUE!`,
  CellReference `#REF!`, NameNotRecognized `#NAME?`, NumberInvalid `#NUM!`, NoValueAvailable `#N/A`.
* Unknown / unimplemented functions: ClosedXML itself returns `#NAME?` as a cell value (no exception), so
  no harness translation is involved.  Both `STDEV.S(...)` and `_xlfn.STDEV.S(...)` are accepted.
* Exceptions are reported as `"err:..."` with the exception type and message, never translated into
  spreadsheet errors.  Seen in the full run: `ExpressionParseException` (wrong argument count for a
  function, e.g. one-argument `ROUND`, `FLOOR`/`CEILING` with a mode argument; a space between function
  name and `(` as written in some OpenFormula test formulas; `{1.2.4}` array literals), an
  `ArgumentException` when a result is infinite (`=1E+308*10`), and an `ArgumentOutOfRangeException`
  from `DATE` with an out-of-range date.
* Array results are whatever ClosedXML stores in the single formula cell (no spill handling).
* Per-case timeout 15 s (`--case-timeout`): the case answers `err:timeout ...`, the remaining cases of the
  batch still run, and the process exits after answering so the runaway thread dies (the driver restarts it).
  A stack overflow cannot be caught in .NET and kills the process; the driver's bisection isolates it (CRASH).

## Limitations

* Only the `IXLCell.FormulaA1` + `Value` path is exercised; `XLWorkbook.Evaluate(expression)` uses the
  same CalcEngine and is not run as a separate configuration.
* Function coverage of ClosedXML is narrow (133 functions in the suite return `#NAME?`, including PV,
  NPV, RATE, SMALL, RANK, NORM.S.DIST, T.DIST); see `results/closedxml-0.105.1.jsonl` (UNSUPPORTED rows).
