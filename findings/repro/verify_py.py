#!/usr/bin/env python3
"""Re-run the formulas of findings/bugs.json on one Python engine through its public API.

    python verify_py.py <engine> [--all] [--out file.json]

engine: formulas | pycel | xlcalculator
  formulas     : formulas.ExcelModel over an .xlsx written by openpyxl (the workbook API)
  pycel        : pycel.ExcelCompiler(filename=...).evaluate()
  xlcalculator : xlcalculator.ModelCompiler().read_and_parse_archive() + Evaluator
Each item runs in a child process with a 60 s limit; the formula goes in Sheet1!Z100.
"""
import json, math, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BUGS = json.load(open(os.path.join(HERE, "..", "bugs.json"), encoding="utf-8"))
PKG = {"formulas": "formulas", "pycel": "pycel", "xlcalculator": "xlcalculator"}


def out(v):
    import datetime
    if v is None:
        return {"t": "empty"}
    if isinstance(v, bool):
        return {"t": "b", "v": v}
    if isinstance(v, int) and abs(v) > 2 ** 1023:
        return {"t": "n", "v": "int with %d digits" % len(str(abs(v)))}
    if isinstance(v, (int, float)):
        return {"t": "n", "v": float(v) if math.isfinite(v) else str(v)}
    if isinstance(v, str):
        if v in ("#NULL!", "#DIV/0!", "#VALUE!", "#REF!", "#NAME?", "#NUM!", "#N/A"):
            return {"t": "e?", "v": v}  # engine gave a str that looks like an error code
        return {"t": "s", "v": v}
    if isinstance(v, (datetime.date, datetime.datetime)):
        return {"t": "date", "v": v.isoformat()}
    return {"t": "other", "v": repr(v)[:200]}


def write_xlsx(path, item):
    import openpyxl
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Sheet1"
    for ref, v in (item.get("cells") or {}).items():
        ws[ref] = v
        if isinstance(v, str):
            ws[ref].data_type = "s"
    ws["Z100"] = item["xl"]
    wb.save(path)


def eval_one(engine, item):
    tmp = tempfile.mkdtemp(prefix="vpy_", dir=os.environ.get("VERIFY_TMP"))
    path = os.path.join(tmp, "case.xlsx")
    try:
        write_xlsx(path, item)
        if engine == "formulas":
            import formulas
            xl = formulas.ExcelModel().loads(path).finish()
            sol = xl.calculate()
            key = next(k for k in sol if k.upper().endswith("SHEET1'!Z100"))
            v = sol[key].value
            v = v.tolist() if hasattr(v, "tolist") else v
            while isinstance(v, list):
                v = v[0]
            if type(v).__name__ == "XlError":
                return {"t": "e", "v": str(v)}
            return out(v)
        if engine == "pycel":
            from pycel import ExcelCompiler
            return out(ExcelCompiler(filename=path).evaluate("Sheet1!Z100"))
        if engine == "xlcalculator":
            from xlcalculator import ModelCompiler, Evaluator
            v = Evaluator(ModelCompiler().read_and_parse_archive(path)).evaluate("Sheet1!Z100")
            name = type(v).__name__
            if name.endswith("ExcelError") or name.endswith("Error") and hasattr(v, "value"):
                return {"t": "e", "v": getattr(v, "value", str(v)), "class": name}
            if name in ("Number", "Text", "Boolean"):
                v = v.value if hasattr(v, "value") else v
            return out(v)
    except Exception as e:  # noqa: BLE001 - the point is to record what escapes
        return {"t": "raises", "v": "%s: %s" % (type(e).__name__, (str(e).strip().splitlines() or [""])[-1][:200])}
    finally:
        if os.path.exists(path):
            os.remove(path)
        os.rmdir(tmp)


def matches(exp, got):
    t = got.get("t")
    if t == "e?":
        t = "e"
    if t != exp["t"]:
        return False
    if t == "e":
        return exp["v"] == "Error" or exp["v"] == got["v"]
    if t == "n":
        if isinstance(got["v"], str):
            return False
        return abs(got["v"] - exp["v"]) <= (1e-12 if exp["v"] == 0 else 1e-9 * abs(exp["v"]))
    return exp["v"] == got["v"]


def main():
    if sys.argv[1] == "--child":
        print(json.dumps(eval_one(sys.argv[2], json.loads(sys.argv[3]))))
        return
    engine = sys.argv[1]
    allm = "--all" in sys.argv
    from importlib.metadata import version
    ver = "%s %s (Python %s)" % (PKG[engine], version(PKG[engine]), sys.version.split()[0])
    rows = []
    for bug in BUGS:
        own = bug["engine"] == engine or engine in bug.get("shared_with", [])
        if not (own or allm):
            continue
        for item in bug["items"]:
            try:
                r = subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "--child", engine, json.dumps(item)],
                                   capture_output=True, text=True, timeout=60, env={**os.environ, "TZ": "UTC"})
                lines = [l for l in r.stdout.splitlines() if l.startswith("{")]
                got = json.loads(lines[-1]) if lines else {"t": "crash", "v": "exit %s: %s" % (r.returncode, (r.stderr.strip().splitlines() or [""])[-1][:200])}
            except subprocess.TimeoutExpired:
                got = {"t": "hang", "v": "no result within 60 s"}
            row = {"bug": bug["id"], "own": own, "engine": ver, "formula": item["xl"], "cells": item.get("cells"),
                   "expected": item["expect"], "got": got, "matches_expected": matches(item["expect"], got)}
            rows.append(row)
            print("%-8s %s%s %-70s -> %s" % (bug["id"], "OWN " if own else "    ", "ok  " if row["matches_expected"] else "FAIL",
                                              item["xl"][:70], json.dumps(got, ensure_ascii=True)[:90]), flush=True)
    if "--out" in sys.argv:
        json.dump({"engine": ver, "rows": rows}, open(sys.argv[sys.argv.index("--out") + 1], "w"), indent=1)


if __name__ == "__main__":
    main()
