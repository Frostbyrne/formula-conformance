// npm install @formulajs/formulajs@4.6.1   (run with TZ=UTC)
const F = require('@formulajs/formulajs');
try { console.log("F.YEARFRAC(new Date(Date.UTC(2024,0,31)), new Date(Date.UTC(2024,1,29)),4)", '->', F.YEARFRAC(new Date(Date.UTC(2024,0,31)), new Date(Date.UTC(2024,1,29)),4)); } catch (e) { console.log("F.YEARFRAC(new Date(Date.UTC(2024,0,31)), new Date(Date.UTC(2024,1,29)),4)", 'THROWS', e.message); }
