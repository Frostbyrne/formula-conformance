# pip install xlcalculator==0.5.0
import openpyxl
wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Sheet1'
ws['C1'] = 1.5
ws['C3'] = True
ws['Z1'] = '=SUM(C1:C3)'
wb.save('repro.xlsx')
from xlcalculator import ModelCompiler, Evaluator
ev = Evaluator(ModelCompiler().read_and_parse_archive('repro.xlsx'))
for r in range(1, 2):
    try:
        print(ws['Z%d' % r].value, '->', repr(ev.evaluate('Sheet1!Z%d' % r)))
    except Exception as e:
        print(ws['Z%d' % r].value, 'RAISES', type(e).__name__, str(e).splitlines()[-1])
