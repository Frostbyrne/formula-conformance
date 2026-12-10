// npm install @formulajs/formulajs@4.6.1   (run with TZ=UTC)
const F = require('@formulajs/formulajs');
try { console.log("F.VALUE('.5')", '->', F.VALUE('.5')); } catch (e) { console.log("F.VALUE('.5')", 'THROWS', e.message); }
