// npm install @formulajs/formulajs@4.6.1   (run with TZ=UTC)
const F = require('@formulajs/formulajs');
try { console.log("F.WEEKNUM(new Date(Date.UTC(2012,2,9)),11)", '->', F.WEEKNUM(new Date(Date.UTC(2012,2,9)),11)); } catch (e) { console.log("F.WEEKNUM(new Date(Date.UTC(2012,2,9)),11)", 'THROWS', e.message); }
