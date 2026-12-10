#!/usr/bin/env python3
"""JSON-lines harness for Python spreadsheet formula engines (see ../README.md).

    harness.py --engine formulas|pycel|xlcalculator|ironcalc

One process serves one engine configuration.  Each case is evaluated in a fresh
sheet/workbook; the formula goes into Sheet1!Z100.  Library imports are lazy so
the same file runs under the main venv and the separate pycel venv.

Mapping notes (documented in README.md):
  * an engine that *raises* because a function is not implemented is reported as
    #NAME? (the engine's own "unknown function" outcome); any other exception is
    "err:<type>: <msg>";
  * array results are reduced to their top-left element (the anchor cell of a spill);
  * a blank result (formula referring to an empty cell) is reported as number 0;
  * NaN / +-inf leaking out of an engine is "err:non-finite ..." (not representable).
"""
import argparse
import datetime
import json
import math
import os
import re
import shutil
import signal
import sys
import tempfile
import traceback

CASE_TIMEOUT = 20  # seconds per case (python-level; Rust code returns first)
FORMULA_ROW, FORMULA_COL, FORMULA_REF = 100, 26, "Z100"
ERROR_CODES = ("#NULL!", "#DIV/0!", "#VALUE!", "#REF!", "#NAME?", "#NUM!", "#N/A",
               "#GETTING_DATA", "#SPILL!", "#CALC!", "#CIRC!", "#ERROR!", "#N/IMPL!")
CELL_RE = re.compile(r"^\$?([A-Za-z]{1,3})\$?(\d+)$")


class Timeout(Exception):
    pass


def _alarm(signum, frame):
    raise Timeout()


def col_num(letters):
    n = 0
    for ch in letters.upper():
        n = n * 26 + ord(ch) - 64
    return n


def col_letters(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def parse_ref(ref):
    m = CELL_RE.match(ref)
    if not m:
        raise ValueError("bad cell ref %r" % ref)
    return int(m.group(2)), col_num(m.group(1))


def num(v):
    try:
        v = float(v)
    except OverflowError:  # e.g. a Python int beyond binary64 range
        return "err:non-finite result (integer %s digits, overflows binary64)" % len(str(abs(int(v))))
    if not math.isfinite(v):
        return "err:non-finite result %r" % v
    if v == 0:
        v = 0.0  # drop the sign of -0
    return {"t": "n", "v": v}


def fn_called(name, formula):
    return re.search(r"(?<![A-Za-z0-9_.])" + re.escape(name) + r"\s*\(", formula, re.I) is not None


# ------------------------------------------------------------------ engines
class Formulas:
    """formulas: Parser().ast(f)[1].compile(); cell refs become function inputs."""

    def __init__(self):
        import formulas
        import numpy as np
        import schedula as sh
        from formulas.tokens.operand import XlError
        from importlib.metadata import version
        import logging
        logging.disable(logging.CRITICAL)
        self.formulas, self.np, self.sh, self.XlError = formulas, np, sh, XlError
        self.impl = "formulas %s (schedula %s, numpy %s, Python %s)" % (
            version("formulas"), version("schedula"), version("numpy"), sys.version.split()[0])

    def _input(self, key, cells):
        k = key.split("!")[-1].replace("$", "").upper()
        if ":" not in k:
            if k in cells:
                return cells[k]
            return self.sh.EMPTY
        a, b = k.split(":")
        rows = [r for (r, c) in cells.values_rc] or [1]
        cols = [c for (r, c) in cells.values_rc] or [1]
        def end(part, first):
            m = re.match(r"^([A-Z]*)(\d*)$", part)
            letters, digits = m.group(1), m.group(2)
            r = int(digits) if digits else (1 if first else max(rows))
            c = col_num(letters) if letters else (1 if first else max(cols))
            return r, c
        r1, c1 = end(a, True)
        r2, c2 = end(b, False)
        r1, r2 = min(r1, r2), max(r1, r2)
        c1, c2 = min(c1, c2), max(c1, c2)
        if (r2 - r1 + 1) * (c2 - c1 + 1) > 1_000_000:
            raise ValueError("range %s too large for compile() input" % key)
        arr = self.np.empty((r2 - r1 + 1, c2 - c1 + 1), dtype=object)
        arr[:] = self.sh.EMPTY
        for ref, (r, c) in cells.rc.items():
            if r1 <= r <= r2 and c1 <= c <= c2:
                arr[r - r1, c - c1] = cells[ref]
        return arr

    def eval(self, case):
        f = case["formula"]
        cells = CellMap(case.get("cells") or {})
        try:
            func = self.formulas.Parser().ast(f)[1].compile()
            args = [self._input(k, cells) for k in func.inputs]
            res = func(*args)
        except Timeout:
            raise
        except Exception as e:
            if "NotImplementedError" in repr(e) or isinstance(e, NotImplementedError):
                return {"t": "e", "v": "#NAME?"}
            return "err:%s: %s" % (type(e).__name__, str(e).strip().splitlines()[-1][:200] if str(e).strip() else "")
        return self.conv(res)

    def conv(self, v):
        np = self.np
        for _ in range(5):
            if hasattr(v, "value") and not isinstance(v, (str, bytes)) and type(v).__name__ == "Ranges":
                v = v.value
            if isinstance(v, np.ndarray):
                v = v.item() if v.ndim == 0 else v.flat[0] if v.size else self.sh.EMPTY
                continue
            break
        if isinstance(v, self.XlError):
            return {"t": "e", "v": str(v)}
        if v is self.sh.EMPTY:
            return {"t": "n", "v": 0.0}
        if isinstance(v, (bool, np.bool_)):
            return {"t": "b", "v": bool(v)}
        if isinstance(v, str):
            return {"t": "s", "v": v}
        if isinstance(v, (int, float, np.integer, np.floating)):
            return num(v)
        if isinstance(v, (datetime.datetime, datetime.date)):
            return "err:unconverted date object %r" % v
        return "err:unknown result type %s: %r" % (type(v).__name__, v)


class CellMap(dict):
    def __init__(self, cells):
        super().__init__()
        self.rc = {}
        for ref, val in cells.items():
            r, c = parse_ref(ref)
            key = col_letters(c) + str(r)
            self[key] = val
            self.rc[key] = (r, c)
        self.values_rc = list(self.rc.values())


def write_xlsx(openpyxl, path, case):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Sheet1"
    for ref, val in (case.get("cells") or {}).items():
        r, c = parse_ref(ref)
        cell = ws.cell(row=r, column=c)
        cell.value = val
        if isinstance(val, str):
            cell.data_type = "s"  # text starting with '=' stays text
    ws.cell(row=FORMULA_ROW, column=FORMULA_COL).value = case["formula"]
    wb.save(path)


class Pycel:
    """pycel ExcelCompiler over a temp xlsx written by openpyxl (one workbook per case)."""

    def __init__(self, tmpdir):
        import openpyxl
        import pycel
        from pycel import ExcelCompiler
        from pycel.excelutil import ERROR_CODES as PE
        from importlib.metadata import version
        self.openpyxl, self.EC, self.errs, self.tmp = openpyxl, ExcelCompiler, set(PE), tmpdir
        self.impl = "pycel %s (openpyxl %s, Python %s)" % (
            version("pycel"), version("openpyxl"), sys.version.split()[0])
        import logging
        logging.disable(logging.CRITICAL)

    def eval(self, case):
        path = os.path.join(self.tmp, "c.xlsx")
        try:
            write_xlsx(self.openpyxl, path, case)
            res = self.EC(filename=path).evaluate("Sheet1!" + FORMULA_REF)
        except Timeout:
            raise
        except Exception as e:
            if type(e).__name__ == "UnknownFunction":
                return {"t": "e", "v": "#NAME?"}
            msg = str(e).strip().splitlines()
            return "err:%s: %s" % (type(e).__name__, msg[-1][:200] if msg else "")
        return self.conv(res)

    def conv(self, v):
        import numpy as np
        for _ in range(5):
            if isinstance(v, tuple):  # pycel range/array results are tuples of tuples
                v = v[0] if v else None
                continue
            if isinstance(v, np.ndarray):
                v = v.flat[0] if v.size else None
                continue
            break
        if v is None:
            return {"t": "n", "v": 0.0}
        if isinstance(v, (bool, np.bool_)):
            return {"t": "b", "v": bool(v)}
        if isinstance(v, str):
            # pycel represents spreadsheet errors as plain strings: text equal to an
            # error code is indistinguishable from the error (documented limitation)
            if v in self.errs:
                return {"t": "e", "v": v}
            return {"t": "s", "v": v}
        if isinstance(v, (int, float, np.integer, np.floating)):
            return num(v)
        return "err:unknown result type %s: %r" % (type(v).__name__, v)


class XlCalculator:
    """xlcalculator ModelCompiler.read_and_parse_archive over a temp xlsx written by openpyxl."""

    def __init__(self, tmpdir):
        import openpyxl
        from xlcalculator import ModelCompiler, Evaluator
        from xlcalculator.xlfunctions import func_xltypes as T, xlerrors
        from importlib.metadata import version
        self.openpyxl, self.MC, self.Ev, self.T, self.E, self.tmp = (
            openpyxl, ModelCompiler, Evaluator, T, xlerrors, tmpdir)
        self.impl = "xlcalculator %s (openpyxl %s, Python %s)" % (
            version("xlcalculator"), version("openpyxl"), sys.version.split()[0])

    def eval(self, case):
        path = os.path.join(self.tmp, "c.xlsx")
        try:
            write_xlsx(self.openpyxl, path, case)
            model = self.MC().read_and_parse_archive(path)
            res = self.Ev(model).evaluate("Sheet1!" + FORMULA_REF)
        except Timeout:
            raise
        except Exception as e:
            m = re.search(r"KeyError\('([A-Za-z0-9_.]+)'\)", str(e))
            if m and fn_called(m.group(1), case["formula"]):
                return {"t": "e", "v": "#NAME?"}  # function not in xlcalculator's registry
            msg = str(e).strip().splitlines()
            return "err:%s: %s" % (type(e).__name__, msg[-1][:200] if msg else "")
        return self.conv(res)

    def conv(self, v):
        T, E = self.T, self.E
        for _ in range(5):
            if isinstance(v, T.Array):
                v = v.iat[0, 0] if v.size else None
                continue
            if isinstance(v, (list, tuple)):
                v = v[0] if v else None
                continue
            break
        if isinstance(v, E.ExcelError):
            return {"t": "e", "v": str(v.value)}
        if v is None or isinstance(v, T.Blank):
            return {"t": "n", "v": 0.0}
        if isinstance(v, T.DateTime):
            return num(float(v))  # engine's own serial conversion
        if isinstance(v, T.Boolean):
            return {"t": "b", "v": bool(v.value)}
        if isinstance(v, T.Text):
            return {"t": "s", "v": str(v.value)}
        if isinstance(v, T.Number):
            return num(v.value)
        if isinstance(v, bool):
            return {"t": "b", "v": v}
        if isinstance(v, str):
            return {"t": "s", "v": v}
        if isinstance(v, (int, float)):
            return num(v)
        try:
            import numpy as np
            if isinstance(v, np.bool_):
                return {"t": "b", "v": bool(v)}
            if isinstance(v, (np.integer, np.floating)):
                return num(v)
        except ImportError:
            pass
        if isinstance(v, datetime.datetime):
            return num(float(T.DateTime(v)))
        return "err:unknown result type %s: %r" % (type(v).__name__, v)


class IronCalc:
    """IronCalc Python binding (raw Model API), locale en, timezone UTC."""

    def __init__(self):
        import ironcalc
        from importlib.metadata import version
        self.ic = ironcalc
        self.impl = "IronCalc %s (python binding, locale en, tz UTC, Python %s)" % (
            version("ironcalc"), sys.version.split()[0])

    def eval(self, case):
        ic = self.ic
        try:
            m = ic.create("case", "en", "UTC")
            for ref, val in (case.get("cells") or {}).items():
                r, c = parse_ref(ref)
                if isinstance(val, bool):
                    m.update_cell_with_bool(0, r, c, val)
                elif isinstance(val, (int, float)):
                    m.update_cell_with_number(0, r, c, float(val))
                elif isinstance(val, str):
                    m.update_cell_with_text(0, r, c, val)
                elif val is None:
                    continue
                else:
                    return "err:unsupported cell value %r" % (val,)
            m.set_user_input(0, FORMULA_ROW, FORMULA_COL, case["formula"])
            m.evaluate()
            t = m.get_cell_type(0, FORMULA_ROW, FORMULA_COL)
            v = m.get_cell_value(0, FORMULA_ROW, FORMULA_COL)
        except Timeout:
            raise
        except BaseException as e:  # pyo3 PanicException derives from BaseException
            if isinstance(e, (KeyboardInterrupt, SystemExit)):
                raise
            msg = str(e).strip().splitlines()
            return "err:%s: %s" % (type(e).__name__, msg[-1][:200] if msg else "")
        CT = ic.CellType
        if t == CT.ErrorValue:
            return {"t": "e", "v": str(v)}
        if isinstance(v, bool) or t == CT.LogicalValue:
            return {"t": "b", "v": bool(v)}
        if isinstance(v, str):
            return {"t": "s", "v": v}
        if v is None:
            return {"t": "n", "v": 0.0}
        if isinstance(v, (int, float)):
            return num(v)
        return "err:unknown result type %s (%s): %r" % (type(v).__name__, t, v)


# ------------------------------------------------------------------ main loop
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine", required=True, choices=["formulas", "pycel", "xlcalculator", "ironcalc"])
    args = ap.parse_args()

    out = sys.stdout
    sys.stdout = sys.stderr  # library chatter must never reach the protocol stream
    tmpdir = tempfile.mkdtemp(prefix="fc-%s-" % args.engine)
    try:
        engine = {"formulas": lambda: Formulas(), "pycel": lambda: Pycel(tmpdir),
                  "xlcalculator": lambda: XlCalculator(tmpdir), "ironcalc": lambda: IronCalc()}[args.engine]()
        init_err = None
    except Exception as e:
        engine, init_err = None, "err:engine import failed: %s: %s" % (type(e).__name__, e)
    signal.signal(signal.SIGALRM, _alarm)

    def reply(obj):
        out.write(json.dumps(obj, ensure_ascii=False, allow_nan=False) + "\n")
        out.flush()

    try:
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            try:
                req = json.loads(line)
            except Exception as e:
                reply({"error": "bad json: %s" % e})
                continue
            op = req.get("op")
            if op == "info":
                reply({"impl": engine.impl if engine else "%s (unavailable)" % args.engine,
                       "dialect": "excel"})
            elif op == "eval":
                res = []
                for case in req.get("cases") or []:
                    if engine is None:
                        res.append(init_err)
                        continue
                    signal.alarm(CASE_TIMEOUT)
                    try:
                        r = engine.eval(case)
                    except Timeout:
                        r = "err:timeout after %ds" % CASE_TIMEOUT
                    except BaseException as e:
                        if isinstance(e, (KeyboardInterrupt, SystemExit)):
                            raise
                        r = "err:harness: %s: %s" % (type(e).__name__, str(e)[:200])
                        traceback.print_exc(file=sys.stderr)
                    finally:
                        signal.alarm(0)
                    try:
                        json.dumps(r, allow_nan=False)
                    except Exception as e:
                        r = "err:unserialisable result: %s" % e
                    res.append(r)
                reply({"r": res})
            else:
                reply({"error": "unknown op %r" % op})
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == "__main__":
    main()
