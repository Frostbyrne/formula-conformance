// npm install @formulajs/formulajs@4.6.1   (run with TZ=UTC)
const F = require('@formulajs/formulajs');
try { console.log("F.UNICHAR(128512)", '->', F.UNICHAR(128512)); } catch (e) { console.log("F.UNICHAR(128512)", 'THROWS', e.message); }
