// npm install @formulajs/formulajs@4.6.1   (run with TZ=UTC)
const F = require('@formulajs/formulajs');
try { console.log("F.PROPER('HELLO.THERE')", '->', F.PROPER('HELLO.THERE')); } catch (e) { console.log("F.PROPER('HELLO.THERE')", 'THROWS', e.message); }
