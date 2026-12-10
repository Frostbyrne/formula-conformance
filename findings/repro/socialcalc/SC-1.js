// npm install socialcalc@3.2.0   (run with: node --max-old-space-size=256 repro.js; it does not terminate)
const SC = require('socialcalc');
(async () => {
  for (const f of [
  "SUBSTITUTE(\"abc\",\"\",\"x\")"
  ]) {
    const sheet = new SC.Sheet();
    const exec = (c) => SC.ExecuteSheetCommand(sheet, new SC.Parse(c), false);
    
    exec('set A100 formula ' + f);
    await new Promise((res) => { sheet.statuscallback = (_d, st) => { if (st === 'calcfinished') res(); }; SC.RecalcSheet(sheet); });
    const c = sheet.GetAssuredCell('A100');
    console.log(f, '->', c.valuetype, c.datavalue);
  }
})();
