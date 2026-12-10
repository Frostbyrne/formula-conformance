# harness/js-univer -- Univer formula engine (headless Node)

`main.js` speaks the JSON-lines protocol of `../README.md` for [Univer](https://github.com/dream-num/univer)
(Apache-2.0), the formula engine behind the Univer sheets SDK.  It reuses the protocol loop and worker-thread
watchdog of the other JS harnesses (`../js/common.js`); everything Univer-specific is in `engine.js`.

```sh
./build.sh          # npm ci (exact pins in package.json, integrity hashes in package-lock.json) + smoke test
```

`node_modules/` (~120 MB) is regenerable; delete it when not in use.  Requires Node >= 22.

| impls.json name | packages (pinned) | dialect |
|---|---|---|
| `univer-1.6.3` | `@univerjs/core`, `@univerjs/engine-formula`, `@univerjs/sheets`, `@univerjs/sheets-formula` 1.6.3 (latest release on 2026-12-10, published 2026-12-05), `rxjs` 7.8.2 (peer dependency) | excel |

## How the engine is driven

* One `Univer` instance per worker thread (locale en-US, the en-US locale packs of sheets, sheets-formula and
  engine-formula merged), plugins `UniverFormulaEnginePlugin`, `UniverSheetsPlugin`, `UniverSheetsFormulaPlugin`;
  no UI, render or docs plugins.  One workbook with one sheet (`Sheet1`, 1000 x 60 cells).
* Public facade API only (`FUniver.newAPI(univer)`, `@univerjs/*/facade`): input cells are written with
  `FRange.setValue({v, t})` (numbers `t: NUMBER`; booleans `t: BOOLEAN`, v 1/0; text `t: FORCE_STRING`, the type Univer
  stores for apostrophe-prefixed input, so "123", "TRUE" or "2020-01-01" stay text); the formula goes into Z100 with
  `FRange.setValue("=...")` (the `sheet.command.set-range-values` command); the harness then awaits
  `univerAPI.getFormula().onCalculationResultApplied()` (FormulaCalculationSessionService), i.e. until the calculation
  result has been written back to the sheet.
* Cases are independent: before each case the cells written by the previous case are reset to empty and the
  recalculation is awaited.  Checked: the full suite run in reverse order gives identical answers for all 2,156 rows,
  and each of the 467 non-PASS rows run in a brand-new process (one case per Univer instance) gives the same answer.
* Value: `FRange.getValue()` (the stored computed value, full binary64 precision).  `FRange.getCellData().v` is the
  display-oriented value (an interceptor rounds numbers to 12 significant digits, `stripErrorMargin`) and is not used.
* Run under `taskset -c 0` (impls.json); the driver adds `nice -n 19`.  The full suite takes about 50 s.

## Result mapping (harness decisions)

* Cell type `NUMBER` (2) -> `t:n`; `BOOLEAN` (3) -> `t:b` (v 1/0 or TRUE/FALSE); `STRING` (1) whose value is one of
  Univer's error strings (`#DIV/0!`, `#NAME?`, `#VALUE!`, `#NUM!`, `#N/A`, `#REF!`, `#NULL!`, `#SPILL!`, `#CALC!`,
  `#CYCLE!`, `#ERROR!`, `#GETTING_DATA`) -> `t:e`; any other `STRING` / `FORCE_STRING` (4) -> `t:s`.  Univer stores
  errors as strings; a formula that returns the *text* "#N/A" (`="#N/A"`) gets type `FORCE_STRING` and stays text -
  this is the same rule Univer's own `extractFormulaError` / `FRange.getFormulaError()` uses.
* Empty result -> number 0 (as displayed).  Non-finite numbers are reported as `{"t":"n","v":"NaN"|"Infinity"}` and never
  match (Univer 1.6.3 lets `Infinity`/`NaN` into cells: findings/univer.md UV-6).
* Array results: the formula cell holds the top-left element (Univer spills the rest).
* Per-case watchdog 15 s (`--case-timeout`, worker restarted), per-case wait for the calculation 10 s.  No case timed out.

## Re-checking a pre-release

`node main.js --root <dir>` loads the four packages from `<dir>/node_modules` instead (via `createRequire`).  It was used
with `@univerjs/*@1.7.0-alpha.1` (published 2026-12-10 from dev c88aaec0f) installed in `.dev-check/` (git-ignored) to see
which findings the new unified TypeScript engine on dev (PR #8470) already fixes; see
`findings/verification/univer.dev-1.7.0-alpha.1.txt`.  The registered impl always uses `./node_modules`.
