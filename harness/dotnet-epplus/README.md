# harness/dotnet-epplus -- EPPlus (.NET) formula engine

`run.sh` starts `bin/Release/net10.0/linux-x64/harness.dll`, which speaks the JSON-lines protocol of `../README.md`.
Build: `./build.sh` (.NET SDK 10).  `NUGET_PACKAGES` and the CLI home live inside this directory; the restore downloads about 90 MB,
which `build.sh` deletes after a successful build (`KEEP_NUGET=1` keeps it) because the harness runs from `bin/` alone (about 5 MB,
framework-dependent, `RuntimeIdentifier=linux-x64`).  Everything is regenerable; clean with `rm -rf .nuget obj bin .dotnet-home`.

| impls.json name | engine (pinned)                                                                 | runtime                    | dialect |
|-----------------|---------------------------------------------------------------------------------|----------------------------|---------|
| epplus-8.7.3    | EPPlus 8.7.3 (NuGet, latest release on 2026-12-10, published 2026-11-23; tag v8.7.3 = 94796b0) | .NET 10.0.9 (SDK 10.0.301) | excel   |

The direct pin is `Version="[8.7.3]"` in `harness.csproj`; transitive packages are locked in `packages.lock.json` (EPPlus.Interfaces 8.6.2,
Microsoft.Extensions.Configuration(.Abstractions/.FileExtensions/.Json) 10.0.13, Microsoft.Extensions.FileProviders.Abstractions/Physical 10.0.13,
Microsoft.Extensions.FileSystemGlobbing 10.0.13, Microsoft.Extensions.Primitives 10.0.13, Microsoft.IO.RecyclableMemoryStream 3.0.1,
System.ComponentModel.Annotations 5.0.0, System.Security.Cryptography.Pkcs/Xml 10.0.13); `build.sh` restores in `--locked-mode` once the
lock file exists.  `build.sh` runs restore and build under `nice -n 19` and `taskset` on one core with `DOTNET_PROCESSOR_COUNT=1`, `-m:1`.

## Licence mode

EPPlus 5 and later is dual-licensed: PolyForm Noncommercial 1.0.0 or a commercial licence.  EPPlus 8 refuses to create an `ExcelPackage`
until a licence is set in code.  This lab is a non-commercial research and testing project, so the harness (and every reproducer in
`findings/repro/epplus/`) sets the non-commercial organisation mode, with the project name as the organisation and no personal data:

```csharp
ExcelPackage.License.SetNonCommercialOrganization("formula-conformance");
```

Commercial use of EPPlus needs a commercial licence; nothing here is that.

## How the engine is driven

* Per case: `new ExcelPackage()` and `Workbook.Worksheets.Add("Sheet1")`; input cells via `ExcelRange.Value` with a typed object
  (double / string / bool, so text is never parsed).
* The formula (leading `=` stripped; EPPlus's `Formula` property takes it without `=`) is assigned to `Cells["Z100"].Formula`, the sheet is
  calculated with `ExcelWorksheet.Calculate()` (default `ExcelCalculationOption`: `PrecisionAndRoundingStrategy.DotNet`, no circular
  references) and `Cells["Z100"].Value` is read back.
* Process culture fixed to en-US (ICU enabled, `LANG/LC_ALL=en_US.UTF-8`, `TZ=UTC`); EPPlus uses the current culture for VALUE,
  DATEVALUE and number formatting.
* Pinned to one core (`taskset`, `DOTNET_PROCESSOR_COUNT=1`, workstation GC); the driver adds `nice -n 19`.  The full suite takes about 5 s.

## Result mapping (harness decisions)

* `ExcelErrorValue` -> `t:e` with `ExcelErrorValue.ToString()` (the Excel text, e.g. `#DIV/0!`, `#NAME?`).
* `double` and the other numeric CLR types EPPlus returns (`int` for INT, FIND, NETWORKDAYS, WEEKNUM, ...) -> `t:n`; `string` -> `t:s`;
  `bool` -> `t:b`; `null` -> number 0; `DateTime` -> `t:n` via `ToOADate()` (none occurred).  Non-finite doubles are reported as
  `"NaN"/"Infinity"` strings and never match (EPPlus stores the result of `=1E+308*10` as Infinity: findings/epplus.md EP-6).
* Text that happens to read `#VALUE!` stays text (`t:s`): UNICHAR and UNICODE return such strings instead of error values (EP-19), and the
  harness does not translate them.
* Unimplemented functions: EPPlus itself returns `#NAME?` as the cell value, so no harness translation is involved.  A formula EPPlus cannot
  parse also comes back as an error value (`=1+` gives #VALUE!), not as an exception.
* Exceptions (none occurred in the full run) are reported as `"err:<Type>: <message>"`, per case, and never translated into spreadsheet
  errors; one failing case never affects the rest of the batch.
* Per-case timeout 15 s (`--case-timeout`): the case answers `err:timeout ...` and the process exits after the batch (the driver restarts
  it).  No case timed out.

## Pre-release check

`findings/verification/epplus.preview-9.0.0-preview2.txt` was produced with the same `Program.cs` built against EPPlus 9.0.0-preview2 in the
git-ignored `.preview-check/` directory (copy `harness.csproj` there with the version changed, `dotnet build`, then
`driver/run.py --impls 'harness/dotnet-epplus/.preview-check/impls.json' --all --out <scratch dir>`).  It is not registered as an impl.
