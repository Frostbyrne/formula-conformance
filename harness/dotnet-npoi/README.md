# harness/dotnet-npoi -- NPOI (.NET port of Apache POI) formula engine

`run.sh` starts `bin/Release/net10.0/linux-x64/harness.dll`, which speaks the JSON-lines protocol of `../README.md`.
Build: `./build.sh` (.NET SDK 10).  `NUGET_PACKAGES` and the CLI home live inside this directory.  The restore downloads about 760 MB
(SkiaSharp native assets for every platform); `build.sh` deletes that package cache after a successful build (`KEEP_NUGET=1` keeps it)
because the harness runs from `bin/` alone, which is about 25 MB thanks to `RuntimeIdentifier=linux-x64` (framework-dependent).
Everything is regenerable; clean with `rm -rf .nuget obj bin .dotnet-home`.

| impls.json name | engine (pinned)                                     | runtime                              | dialect |
|-----------------|-----------------------------------------------------|--------------------------------------|---------|
| npoi-2.8.1      | NPOI 2.8.1 (NuGet, latest release on 2026-12-10; source commit ab1aa0f) | .NET 10.0.9 (SDK 10.0.301) | excel |

The direct pin is `Version="[2.8.1]"` in `harness.csproj`; transitive packages are locked in `packages.lock.json`
(BouncyCastle.Cryptography 2.6.2, Enums.NET 5.0.0, ExtendedNumerics.BigDecimal 2025.1001.2.129, MathNet.Numerics.Signed 5.0.0,
Microsoft.IO.RecyclableMemoryStream 3.0.1, SharpZipLib 1.4.2, SkiaSharp 3.119.4 (+ native-asset packages), System.Security.Cryptography.Pkcs/Xml 10.0.10,
ZString 2.6.0; resolved for net10.0 and net10.0/linux-x64); `build.sh` restores in `--locked-mode` once the lock file exists.  Restore prints NU1902/NU1903 advisories for
System.Security.Cryptography.Pkcs/Xml 10.0.10 (NPOI's own minimum versions; irrelevant to formula evaluation, not overridden so the
package graph is what a user gets).

Licence note: the NPOI 2.8.x package ships an "Open Source Maintenance Fee" EULA (`OSMFEULA.txt` in the package) for the binary
release, next to the Apache-2.0 source licence; its build targets print a warning unless a project sets
`<AcceptNPOIOSMFLicense>true</AcceptNPOIOSMFLicense>`.  The fee applies only to revenue-generating users with annual gross revenue of
US$10,000 or more.  This harness does not set the property (accepting a licence is the repository owner's decision); the warning is
harmless and does not change the build.

## How the engine is driven

* Per case: `new XSSFWorkbook()`, one sheet `Sheet1`; input cells via the typed `ICell.SetCellValue` overloads
  (double / string / bool, so text is never parsed).
* The formula (leading `=` stripped) is set on Z100 with `ICell.SetCellFormula` and evaluated with
  `wb.GetCreationHelper().CreateFormulaEvaluator().Evaluate(cell)` (`IFormulaEvaluator`, an `XSSFFormulaEvaluator`), which returns a
  `CellValue` without caching it in the workbook - the same path as `harness/java-poi`.
* Process culture fixed to en-US (ICU enabled, `LANG/LC_ALL=en_US.UTF-8`, `TZ=UTC`).
* Pinned to one core (`taskset`, `DOTNET_PROCESSOR_COUNT=1`, workstation GC); the driver adds `nice -n 19`.  The full suite takes about 3 s.
* Only the NPOI package is referenced, exactly as a user who installs `NPOI` gets it.  In 2.8.1 that means SkiaSharp.dll is not
  deployed (the package's SkiaSharp dependency carries `exclude="Runtime"`), so `DataFormatter` - and with it TEXT() - fails; see
  findings/npoi.md NP-6.  Adding a SkiaSharp 3.119.4 reference fixes TEXT() (`findings/repro/npoi/NP-6-skiasharp.cs`); the harness
  deliberately does not add it.

## Result mapping (harness decisions)

* `CellValue.CellType` Numeric -> `t:n`, String -> `t:s`, Boolean -> `t:b`, Blank / null -> number 0,
  Error -> `FormulaError.ForInt(code).String` (Excel text, e.g. `#DIV/0!`).  Non-finite numbers would be reported as
  `"NaN"/"Infinity"` strings (never matched); none occurred.
* Unimplemented functions: NPOI, like POI, throws `NotImplementedException` / `NotImplementedFunctionException` rather
  than returning #NAME?, so the harness reports `"err:not implemented: <FUNC>"` (status ERROR), as `harness/java-poi` does.  No
  translation to #NAME? is made.  834 judged cases (108 functions) end this way.
* `FormulaParseException` from `SetCellFormula` -> `"err:parse: <message>"` (83 cases: OpenFormula-only call forms with the wrong
  argument count, rows with a space before `(` or `.` as array separator, and the dotted-name parser defect NP-14).
* Any other exception -> `"err:<Type>: <message>"`, never translated into a spreadsheet error.  Seen in the full run:
  `OverflowException` from decimal arithmetic (NP-1, NP-3), `ArgumentOutOfRangeException` from DATE/DATEVALUE/REPT (NP-9) and
  `ArgumentException` from COUNTIF (NP-9).
* Array results are whatever NPOI returns for the single formula cell (no spill handling).
* Per-case timeout 15 s (`--case-timeout`): the case answers `err:timeout ...` and the process exits after the batch so the runaway
  thread dies (the driver restarts it).  No case timed out.

## Limitations

* Only the XSSF (.xlsx) evaluator is exercised; HSSF (.xls) uses the same function library and is not run separately.
* NPOI implements fewer functions than Apache POI 6.0.0: AVERAGEA, CORREL, COVAR, GEOMEAN, PEARSON, STDEVA, STDEVPA, T.DIST,
  T.DIST.2T, T.DIST.RT, TIMEVALUE, TREND, VARA, VARPA are implemented in POI 6.0.0 but not in NPOI 2.8.1.
