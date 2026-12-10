# pip install pycel==1.0b30 'openpyxl<3.1'   (Python <= 3.12)
import openpyxl
wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Sheet1'
ws['Z1'] = '=WEEKDAY(DATE(2008,2,14),2)'
wb.save('repro.xlsx')
from pycel import ExcelCompiler
xl = ExcelCompiler(filename='repro.xlsx')
for r in range(1, 2):
    try:
        print(ws['Z%d' % r].value, '->', repr(xl.evaluate('Sheet1!Z%d' % r)))
    except Exception as e:
        print(ws['Z%d' % r].value, 'RAISES', type(e).__name__, str(e).splitlines()[-1])
