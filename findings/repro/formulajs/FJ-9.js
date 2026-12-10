// npm install @formulajs/formulajs@4.6.1   (run with TZ=UTC)
const F = require('@formulajs/formulajs');
try { console.log("F.NETWORKDAYS(new Date(Date.UTC(2024,0,31)), new Date(Date.UTC(2024,0,1)))", '->', F.NETWORKDAYS(new Date(Date.UTC(2024,0,31)), new Date(Date.UTC(2024,0,1)))); } catch (e) { console.log("F.NETWORKDAYS(new Date(Date.UTC(2024,0,31)), new Date(Date.UTC(2024,0,1)))", 'THROWS', e.message); }
