// Minimal SocialCalc (npm socialcalc) headless probe: node probe_socialcalc.js '=FORMULA' ...
const SC = require(require.resolve('socialcalc', { paths: [process.env.MODDIR || process.cwd()] }));
const fs = process.argv.slice(2);
(async () => {
  for (const f of fs) {
    const sheet = new SC.Sheet();
    SC.ExecuteSheetCommand(sheet, new SC.Parse('set A1 formula ' + f.replace(/^=/, '')), false);
    const r = await new Promise((res) => {
      const t = setTimeout(() => res('NO RESULT after 5 s (recalc never finished)'), 5000);
      sheet.statuscallback = (_d, st) => { if (st === 'calcfinished') { clearTimeout(t); const c = sheet.GetAssuredCell('A1'); res(JSON.stringify([c.valuetype, c.datavalue])); } };
      SC.RecalcSheet(sheet);
    });
    console.log(f, '=>', r);
    if (r.startsWith('NO RESULT')) process.exit(0);
  }
})();
