# pip install formulas==1.3.4
import formulas
for f in [
    "=FV(1E-15,360,-100)",
    "=PMT(1E-15,360,100000)"
]:
    try:
        print(f, '->', formulas.Parser().ast(f)[1].compile()())
    except Exception as e:
        print(f, 'RAISES', type(e).__name__, e)
