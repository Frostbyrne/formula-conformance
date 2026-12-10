# JS engine harnesses

One Node.js entry point (`main.js --engine <name> [--config <c>]`) serving the JSON-lines protocol
of `../README.md`.  Each `impls.json` entry is one engine configuration.

```sh
./build.sh            # npm ci (exact pins in package.json + package-lock.json), then selftest.js
node selftest.js      # smoke formulas through every impls.json entry
```

`node_modules/` (~40 MB) is regenerable; delete it when not in use.  Requires Node >= 22.

## Engines

| impls.json name | package (pinned) | dialect | how a case is evaluated |
|---|---|---|---|
| `hyperformula-3.5.0` | `hyperformula@3.5.0` | excel | `HyperFormula.buildFromArray(sheet, {licenseKey:'gpl-v3'})`, out-of-the-box config |
| `hyperformula-3.5.0-fullprec` | same | excel | `smartRounding:false`; harness rewrites `1E5`->`1e5` and bare `TRUE`/`FALSE`->`TRUE()`/`FALSE()` (see below) |
| `formulajs-4.6.1` | `@formulajs/formulajs@4.6.1` | excel | functions called directly by name through a harness mini-parser (see below) |
| `fast-formula-parser-1.0.19` | `fast-formula-parser@1.0.19` | excel | `new FormulaParser({onCell,onRange}).parse(formula)` |
| `socialcalc-3.2.0` | `socialcalc@3.2.0` | own | headless `SocialCalc.Sheet` + sheet commands + `RecalcSheet` (awaits `calcfinished`) |
| `ironcalc-0.9.1` | `@ironcalc/nodejs@0.9.1` | excel | `new Model('w','en','UTC','en')`, `setUserInput`, `evaluate()` (native N-API build of the Rust engine) |

Common rules: every case gets a fresh sheet/model; the formula goes into Z100; text cells are entered
so they stay text (`'` prefix for HyperFormula/IronCalc, `text t` command for SocialCalc, raw JS string for
the library engines); numbers are passed as JS doubles (or their shortest round-trip decimal where the
engine only takes typed input); an array result is reported as its top-left element; an empty result as 0;
non-finite numbers as `{"t":"n","v":"NaN"|"Infinity"}` (never matches).  The engine runs in a worker
thread: a case with no result within 15 s (`--case-timeout`) is answered `"err:engine hang ..."` and the
worker is restarted (SocialCalc `SUBSTITUTE(x,"",y)` loops forever).

### HyperFormula: why 3.5.0

HyperFormula 4.0.0 (2026-12-02) changed licence from GPLv3 to proprietary; with `licenseKey:'gpl-v3'`
every function returns `#LIC!` (CHANGELOG 4.0.0).  3.5.0 is the last GPLv3 release and is pinned here.

`default` is HyperFormula's out-of-the-box configuration: `smartRounding:true` with
`precisionRounding:10` rounds every numeric result to 10 significant digits, `precisionEpsilon:1e-13`,
`leapYear1900:false`, `nullDate` 1899-12-30.  Its lexer rejects an upper-case exponent (`=1E-10` is a
`#ERROR!` parse error; `=1e-10` works), and it has no boolean literals (bare `TRUE` is an unknown named
expression, `#NAME?`; `TRUE()` works).  `fullprec` turns smartRounding off and, outside string literals,
lower-cases the exponent marker of numeric literals and rewrites bare `TRUE`/`FALSE` to `TRUE()`/`FALSE()`,
so the functions themselves can be judged; nothing else differs.

### formulajs: how values are passed

formulajs is a function library (no parser, cells, or operators).  `engines/formulajs.js` contains a small
Excel-syntax front end; its comment header is the specification.  In short: function names are looked up by
walking the export object (`NORM.S.INV` -> `formulajs.NORM.S.INV`), missing -> `#NAME?`; a single cell
reference is passed as its value (number / string / boolean / `null` if empty); a range or array constant as a
2-D row-major array (`[[A1,B1],[A2,B2]]`, `null` for empty); an omitted argument as `null`.  Operators are
evaluated by the harness with Excel-like coercion (documented in the file).  formulajs `Error` objects
are error values; JS `Date` results become 1900-system serials (Excel numbering incl. the fictitious
1900-02-29; process runs with TZ=UTC).  A formula the front end cannot parse, or an exception thrown
(not returned) by a formulajs function, is `"err:..."`.

### fast-formula-parser

Cell values come from the case map via `onCell`/`onRange`.  The library throws
`FormulaError('#ERROR!', 'Function X is not implemented.')` for unknown and unimplemented functions;
the harness reports those as `#NAME?`.  Other thrown `FormulaError`s (parse errors) are reported with
their own code (`#ERROR!`).

### SocialCalc

Cells: `set A1 value n <num>`, `set A1 text t <encoded>`, `set A1 constant nl 1 TRUE`; formula via
`set Z100 formula ...`.  Result valuetype `n*` -> number (`nl` -> boolean), `t*` -> text, `e<code>` -> error
code.  A bare `e` (SocialCalc message instead of a code) is `#NAME?` for "Unknown function ..." and
`#ERROR!` otherwise (parse errors such as "Missing operand").  Dates are SocialCalc's own serials
(1899-12-30 epoch, no fictitious 1900-02-29).

### IronCalc

Inputs go through `setUserInput` (typed-input path): numbers as `String(v)`, booleans `TRUE`/`FALSE`,
strings with a leading `'`.  `getCellType` 1/2/4/16 -> n/s/b/e.  `@ironcalc/wasm` (same engine, browser
ESM build) is not used.
