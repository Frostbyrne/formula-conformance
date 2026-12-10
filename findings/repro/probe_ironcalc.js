// Minimal IronCalc (Node binding) probe: node probe_ironcalc.js '=FORMULA' ...
// cells can be given as A1=value arguments before formulas (numbers or 'text).
const { Model } = require(require.resolve('@ironcalc/nodejs', { paths: [process.env.MODDIR || process.cwd()] }));
const args = process.argv.slice(2);
for (const f of args.filter(a => a.startsWith('='))) {
  const m = new Model('w', 'en', 'UTC', 'en');
  let row = 1;
  for (const a of args.filter(a => /^[A-Z]+\d+=/.test(a))) {
    const [ref, v] = a.split(/=(.*)/s);
    const col = ref.match(/[A-Z]+/)[0].split('').reduce((s, ch) => s * 26 + ch.charCodeAt(0) - 64, 0);
    m.setUserInput(0, Number(ref.match(/\d+/)[0]), col, v);
  }
  m.setUserInput(0, 100, 26, f);
  m.evaluate();
  console.log(f, '=>', JSON.stringify(m.getCellValue(0, 100, 26)), '| formatted:', m.getFormattedCellValue(0, 100, 26));
}
