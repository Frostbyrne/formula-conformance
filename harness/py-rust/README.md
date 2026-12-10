# harness/py-rust -- Python formula engines (+ IronCalc via its Python binding)

`harness.py --engine formulas|pycel|xlcalculator|ironcalc` speaks the JSON-lines protocol of
`../README.md`.  One process serves one engine.  Build: `./build.sh` (about 600 MB, all regenerable;
clean with `rm -rf .venv .venv-pycel .pythons`).

| impls.json name     | engine (pinned)                         | interpreter                         | dialect |
|---------------------|-----------------------------------------|-------------------------------------|---------|
| formulas-1.3.4      | formulas 1.3.4 (schedula 1.6.15, numpy 1.26.4) | system python3 3.14.6 (`.venv`) | excel |
| pycel-1.0b30        | pycel 1.0b30 + openpyxl 3.0.10          | CPython 3.12.12 standalone (`.venv-pycel`) | excel |
| xlcalculator-0.5.0  | xlcalculator 0.5.0 + openpyxl 3.1.5     | system python3 3.14.6 (`.venv`)     | excel |
| ironcalc-0.9.1-py   | IronCalc 0.9.1 (PyPI `ironcalc`, raw `Model` API, locale `en`, tz UTC) | `.venv` | excel |

Full pins: `requirements-main.txt`, `requirements-pycel.txt`.

## How each engine is driven

* **formulas**: `Parser().ast(formula)[1].compile()`; every input the compiled function asks for is
  supplied from `cells` (single refs -> value or `schedula.EMPTY`; ranges -> 2-D object array, blanks
  `EMPTY`; whole-column/row ranges clipped to the bounding box of the supplied cells).
* **pycel**: openpyxl writes a one-sheet xlsx (`Sheet1`, formula in Z100, string cells forced to
  type `s`) into a private temp dir; `ExcelCompiler(filename=...).evaluate("Sheet1!Z100")`.
* **xlcalculator**: same xlsx; `ModelCompiler().read_and_parse_archive()` + `Evaluator.evaluate`.
  Date results (`DateTime`) are converted with xlcalculator's own `float(DateTime)`.
* **ironcalc**: fresh `ironcalc.create("case","en","UTC")` per case; cells via
  `update_cell_with_number/text/bool` (no input parsing), formula via `set_user_input` at Z100.

## Result mapping (harness decisions)

* An engine that *raises* because a function is not implemented is reported as `#NAME?`
  (formulas: `NotImplementedError` from dispatch; pycel: `UnknownFunction`; xlcalculator:
  `KeyError('<NAME>')` where `<NAME>(` occurs in the formula).  Other exceptions -> `"err:..."`.
* Array/range results -> top-left element (the spill anchor).  Blank results -> number 0.
* NaN / inf / Python ints beyond binary64 -> `"err:non-finite ..."`.
* pycel represents error values as plain strings, so a formula returning the *text* `"#DIV/0!"`
  is reported as the error `#DIV/0!` (unavoidable ambiguity).
* Per-case Python-level timeout 20 s (`err:timeout`).

## Not included

* **Gnumeric / ssconvert**: not installed on this machine (no system packages installed) -> skipped.
* **IronCalc Rust crate**: not built; the PyPI binding wraps the same engine core and fits the disk
  budget.  A Rust-crate harness would be a second configuration of the same engine.
* LibreOffice is out of scope for this project.
