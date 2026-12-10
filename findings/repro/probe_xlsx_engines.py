"""Probe pycel or xlcalculator through their public workbook APIs.
Writes one small .xlsx per formula (openpyxl) into a temp dir, formula in Z100,
optional cells given as REF=value (value parsed as float if possible).
Usage: python probe_xlsx_engines.py pycel|xlcalculator [B1=3 ...] '=FORMULA' ..."""
import os, sys, tempfile, openpyxl
eng = sys.argv[1]
cells = [a.split("=", 1) for a in sys.argv[2:] if not a.startswith("=")]
tmp = tempfile.mkdtemp(prefix="probe_", dir=os.environ.get("PROBE_TMP"))
for i, f in enumerate(a for a in sys.argv[2:] if a.startswith("=")):
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = "Sheet1"
    for ref, v in cells:
        try: ws[ref] = float(v)
        except ValueError: ws[ref] = v
    ws["Z100"] = f
    p = os.path.join(tmp, "p%d.xlsx" % i); wb.save(p)
    try:
        if eng == "pycel":
            from pycel import ExcelCompiler
            v = ExcelCompiler(filename=p).evaluate("Sheet1!Z100")
        else:
            from xlcalculator import ModelCompiler, Evaluator
            v = Evaluator(ModelCompiler().read_and_parse_archive(p)).evaluate("Sheet1!Z100")
    except Exception as e:
        v = "RAISES %s: %s" % (type(e).__name__, str(e).strip().splitlines()[-1][:160] if str(e).strip() else "")
    print(f, "=>", repr(v))
    os.remove(p)
os.rmdir(tmp)
