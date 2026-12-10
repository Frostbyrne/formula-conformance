// npm install fast-formula-parser@1.0.19   (run with TZ=UTC)
const FormulaParser = require('fast-formula-parser');
const parser = new FormulaParser({ onCell: () => null, onRange: () => [[]] });
for (const f of [
  "ISOWEEKNUM(DATE(2021,1,3))"
]) console.log(f, '->', parser.parse(f, { sheet: 'Sheet1', row: 1, col: 1 }));
