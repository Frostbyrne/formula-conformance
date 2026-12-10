# pip install formulas==1.3.4
import formulas
for f in [
    "=SEARCH(\"m?r\",\"Profit Margin\")",
    "=SEARCH(\"p*t\",\"Profit Margin\")"
]:
    try:
        print(f, '->', formulas.Parser().ast(f)[1].compile()())
    except Exception as e:
        print(f, 'RAISES', type(e).__name__, e)
