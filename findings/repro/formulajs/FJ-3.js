// npm install @formulajs/formulajs@4.6.1   (run with TZ=UTC)
const F = require('@formulajs/formulajs');
try { console.log("F.SUBSTITUTE('aaa','a','b',2)", '->', F.SUBSTITUTE('aaa','a','b',2)); } catch (e) { console.log("F.SUBSTITUTE('aaa','a','b',2)", 'THROWS', e.message); }
