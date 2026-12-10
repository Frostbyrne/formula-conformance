// npm install socialcalc@3.2.0
const SC = require('socialcalc');
(async () => {
  for (const f of [
  "IRR(A1:A5)"
  ]) {
    const sheet = new SC.Sheet();
    const exec = (c) => SC.ExecuteSheetCommand(sheet, new SC.Parse(c), false);
    exec('set A1 value n -1000');
    exec('set A2 value n 100');
    exec('set A3 value n 100');
    exec('set A4 value n 100');
    exec('set A5 value n 1100');
    exec('set A100 formula ' + f);
    await new Promise((res) => { sheet.statuscallback = (_d, st) => { if (st === 'calcfinished') res(); }; SC.RecalcSheet(sheet); });
    const c = sheet.GetAssuredCell('A100');
    console.log(f, '->', c.valuetype, c.datavalue);
  }
})();
