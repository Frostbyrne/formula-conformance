// npm install @formulajs/formulajs@4.6.1   (run with TZ=UTC)
const F = require('@formulajs/formulajs');
try { console.log("F.TEXT(42,'000000')", '->', F.TEXT(42,'000000')); } catch (e) { console.log("F.TEXT(42,'000000')", 'THROWS', e.message); }
