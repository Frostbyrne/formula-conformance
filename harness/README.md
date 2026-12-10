# Harness protocol (one executable = one engine configuration)

Register each engine directory as `harness/<dir>/impls.json` plus `harness/<dir>/build.sh`
(pinned versions; build outputs must be regenerable and deletable).  The driver
(`driver/run.py`) starts every entry under `nice -n 19` and talks JSON lines over stdin/stdout
(one request per line, one response per line, flush after each).

```
{"op":"info"}  -> {"impl":"<engine + exact version>","dialect":"excel"|"openformula"|"own"}
{"op":"eval","cases":[{"formula":"=ROUND(2.5,0)","cells":{"A1":1.5,"A2":"text"}}, ...]}
               -> {"r":[{"t":"n","v":3}, {"t":"s","v":"x"}, {"t":"b","v":true}, {"t":"e","v":"#DIV/0!"}, "err:<harness failure>", ...]}
```

* Every case: fresh sheet, cells (A1 refs, sheet 1) set to the given number / string / bool, formula
  placed in a free cell (e.g. Z100).  Formulas use Excel syntax (`,` separators, `{1,2;3,4}` arrays).
* Dates come back as serial numbers in the engine's own epoch (default 1900 system).
* Spreadsheet errors are results (`t:"e"`); `"err:..."` strings are reserved for harness/library failures.
* Unsupported function: return whatever the engine returns (usually `#NAME?`).
* Batches up to 2,000 cases.  Never crash; the driver bisects a batch that times out or dies.

`impls.json` (a list, or `{"impls":[...]}`):

```json
[{"name": "myengine-1.2.3", "cmd": ["./run.sh"], "cwd": ".", "timeout": 120, "batch": 500}]
```

`cwd` is relative to the directory holding impls.json.  See `driver/selftest/mock/` for a protocol
example (a mock that answers from the oracle; it is not an engine and is never registered here).
