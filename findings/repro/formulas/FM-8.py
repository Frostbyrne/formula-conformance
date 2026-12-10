# pip install formulas==1.3.4
import formulas
for f in [
    "=DATEVALUE(\"2023-02-29\")"
]:
    try:
        print(f, '->', formulas.Parser().ast(f)[1].compile()())
    except Exception as e:
        print(f, 'RAISES', type(e).__name__, e)
