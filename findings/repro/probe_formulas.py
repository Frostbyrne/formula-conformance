"""Minimal `formulas` probe via its public API: formulas.Parser().ast(f)[1].compile()().
Usage: python probe_formulas.py '=FORMULA' ..."""
import sys, formulas
for f in sys.argv[1:]:
    try:
        v = formulas.Parser().ast(f)[1].compile()()
        v = v.tolist() if hasattr(v, "tolist") else v
    except Exception as e:
        v = "RAISES %s: %s" % (type(e).__name__, str(e).strip().splitlines()[-1][:150] if str(e).strip() else "")
    print(f, "=>", repr(v))
