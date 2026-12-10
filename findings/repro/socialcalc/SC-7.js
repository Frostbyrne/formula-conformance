// npm install socialcalc@3.2.0
const SC = require('socialcalc');
(async () => {
  for (const f of [
  "ROUNDUP(4.0000000001,0)",
  "ROUNDDOWN(1.9999999999,0)"
  ]) {
    const sheet = new SC.Sheet();
    const exec = (c) => SC.ExecuteSheetCommand(sheet, new SC.Parse(c), false);
    
    exec('set A100 formula ' + f);
    await new Promise((res) => { sheet.statuscallback = (_d, st) => { if (st === 'calcfinished') res(); }; SC.RecalcSheet(sheet); });
    const c = sheet.GetAssuredCell('A100');
    console.log(f, '->', c.valuetype, c.datavalue);
  }
})();
