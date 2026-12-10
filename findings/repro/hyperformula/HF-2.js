// npm install hyperformula@3.5.0
const { HyperFormula } = require('hyperformula');
const hf = HyperFormula.buildFromArray([
  ['=EDATE(DATE(2024,1,31),1)'],
  ['=EDATE(DATE(2024,3,31),-1)']
], { licenseKey: 'gpl-v3' });
for (let r = 0; r < 2; r++) console.log(hf.getCellFormula({ sheet: 0, row: r, col: 0 }), '->', hf.getCellValue({ sheet: 0, row: r, col: 0 }));
