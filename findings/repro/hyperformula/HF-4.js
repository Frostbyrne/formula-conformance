// npm install hyperformula@3.5.0
const { HyperFormula } = require('hyperformula');
const hf = HyperFormula.buildFromArray([
  ['=FIND("b","bbbb",2.9)'],
  ['=ROUND(1/3,2.9)'],
  ['=EOMONTH(DATE(2024,1,15),2.7)']
], { licenseKey: 'gpl-v3' });
for (let r = 0; r < 3; r++) console.log(hf.getCellFormula({ sheet: 0, row: r, col: 0 }), '->', hf.getCellValue({ sheet: 0, row: r, col: 0 }));
