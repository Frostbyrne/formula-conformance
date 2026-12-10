// npm install @formulajs/formulajs@4.6.1   (run with TZ=UTC)
const F = require('@formulajs/formulajs');
try { console.log("F.FIND('a','abc',0)", '->', F.FIND('a','abc',0)); } catch (e) { console.log("F.FIND('a','abc',0)", 'THROWS', e.message); }
