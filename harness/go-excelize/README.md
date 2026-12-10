# harness/go-excelize -- excelize (Go)

`harness-excelize` speaks the JSON-lines protocol of `../README.md`.  Build: `./build.sh`
(Go toolchain `/usr/bin/go` 1.26; module and build caches are kept inside this directory in
`.gopath/` and `.gocache/`, both gitignored, ~100 MB; clean with
`chmod -R u+w .gopath && rm -rf .gopath .gocache harness-excelize`).

| impls.json name | engine (pinned)                                      | dialect |
|-----------------|------------------------------------------------------|---------|
| excelize-2.11.1 | github.com/xuri/excelize/v2 v2.11.1 (latest release tag on 2026-12-10; `go.mod` + `go.sum`) | excel |

Indirect pins (from `go.sum`): xuri/efp v0.0.3-0.20260924042702-217b81952dec, xuri/nfp
v0.0.2-0.20250530014748-2ddeb826f9a9, golang.org/x/text v0.43.0.

## How the engine is driven

* One fresh workbook per case (`excelize.NewFile()`, sheet `Sheet1`).
* Cells: numbers `SetCellFloat(v, -1, 64)`, strings `SetCellStr` (text starting with `=` stays text),
  booleans `SetCellBool`.
* Formula: `SetCellFormula("Sheet1", "Z100", formula)`; result
  `CalcCellValue("Sheet1", "Z100", excelize.Options{RawCellValue: true})` (no number formatting).
* `CalcCellValue` returns a plain string, so the result type is taken from the engine itself:
  `Z101` holds `=TYPE(Z100)`; excelize resolves a reference to a formula cell to its typed internal
  value (1 number, 2 text, 4 logical, 16 error, 64 array).

## Result mapping (harness decisions)

* TYPE 1 -> `t:n` (empty string = blank result -> 0), 2 -> `t:s`, 4 -> `t:b`, 16 -> `t:e` with the
  error text.  TYPE 64 (array): `CalcCellValue` already returns one element; its type is inferred from
  the string (error code / TRUE / FALSE / number / text).
* `CalcCellValue` returning a Go error whose value is an error code -> `t:e` with that code.
* **Unsupported functions**: excelize does *not* report #NAME? for a function it does not implement;
  the cell value is `#VALUE!` and the Go error is `not support <NAME> function`.  Since this is not
  #NAME?, the harness reports it as `"err:not support <NAME> function (excelize cell value #VALUE!)"`
  (driver status ERROR, class (a) in substance).  `#NAME?` results that do appear come from the
  engine itself (e.g. a space between the function name and `(`, unknown names in references).
* Parse failures (`formula not valid`) -> `"err:CalcCellValue: ..."`.
* `+Inf` / `NaN` strings leaking out of the engine -> `"err:non-finite ..."` (as in py-rust).
* Per-case timeout 20 s in a goroutine (`err:timeout`); a timed-out goroutine cannot be killed and is
  abandoned.  Panics are recovered per case (`err:panic: ...`).

## Limitations

* **15 significant digits**: for results with more than 15 significant digits `CalcCellValue`
  formats with `strconv.FormatFloat(x, 'G', 15, 64)` even with `RawCellValue` (Excel display
  precision).  Relative error up to ~5e-15 is introduced by the public API, below the suite's 1e-12
  tolerance but visible in e.g. `=1.333+1.225-1.333-1.225` = `-2.22044604925031e-16`.
* The TYPE probe relies on excelize's own TYPE function and reference resolution; if those were wrong
  the reported type would be too (no mismatch seen: every string parsed under its reported type).
* Error values carry no message in the protocol; excelize's diagnostic text (e.g. `requires 3
  arguments`) is discarded.
