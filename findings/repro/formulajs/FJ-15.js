// npm install @formulajs/formulajs@4.6.1   (run with TZ=UTC)
const F = require('@formulajs/formulajs');
try { console.log("F.TBILLPRICE(new Date(Date.UTC(1996,0,1)), new Date(Date.UTC(1996,1,1)),0.05)", '->', F.TBILLPRICE(new Date(Date.UTC(1996,0,1)), new Date(Date.UTC(1996,1,1)),0.05)); } catch (e) { console.log("F.TBILLPRICE(new Date(Date.UTC(1996,0,1)), new Date(Date.UTC(1996,1,1)),0.05)", 'THROWS', e.message); }
