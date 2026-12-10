// npm install hyperformula@3.5.0
const { HyperFormula } = require('hyperformula');
const hf = HyperFormula.buildFromArray([
  ['=NORMSDIST(-0.5)'],
  ['=LOGNORMDIST(1,1,4)'],
  ['=HYPGEOMDIST(2,3,3,6)'],
  ['=BETADIST(0.5,3,4)']
], { licenseKey: 'gpl-v3' });
for (let r = 0; r < 4; r++) console.log(hf.getCellFormula({ sheet: 0, row: r, col: 0 }), '->', hf.getCellValue({ sheet: 0, row: r, col: 0 }));
