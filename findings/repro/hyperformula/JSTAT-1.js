// npm install hyperformula@3.5.0
const { HyperFormula } = require('hyperformula');
const hf = HyperFormula.buildFromArray([
  ['=NORM.S.INV(1e-20)'],
  ['=ERF(1e-300)'],
  ['=CHISQ.DIST.RT(100,3)']
], { licenseKey: 'gpl-v3' });
for (let r = 0; r < 3; r++) console.log(hf.getCellFormula({ sheet: 0, row: r, col: 0 }), '->', hf.getCellValue({ sheet: 0, row: r, col: 0 }));
