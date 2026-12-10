// npm install @formulajs/formulajs@4.6.1   (run with TZ=UTC)
const F = require('@formulajs/formulajs');
try { console.log("F.DATE(108,1,2)", '->', F.DATE(108,1,2)); } catch (e) { console.log("F.DATE(108,1,2)", 'THROWS', e.message); }
