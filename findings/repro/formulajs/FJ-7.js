// npm install @formulajs/formulajs@4.6.1   (run with TZ=UTC)
const F = require('@formulajs/formulajs');
try { console.log("F.MID('abc',1,0)", '->', F.MID('abc',1,0)); } catch (e) { console.log("F.MID('abc',1,0)", 'THROWS', e.message); }
