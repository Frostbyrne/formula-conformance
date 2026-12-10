// Minimal fast-formula-parser probe: node probe_ffp.js '=FORMULA' ...
const FormulaParser = require(require.resolve('fast-formula-parser', { paths: [process.env.MODDIR || process.cwd()] }));
const parser = new FormulaParser({ onCell: () => null, onRange: () => [[]] });
for (const f of process.argv.slice(2)) {
  let v;
  try { v = parser.parse(f.replace(/^=/, ''), { sheet: 'Sheet1', row: 1, col: 1 }); }
  catch (e) { v = 'THROWS ' + (e.error || '') + ' ' + e.message; }
  console.log(f, '=>', v && v.error ? 'ERR ' + v.error : JSON.stringify(v));
}
