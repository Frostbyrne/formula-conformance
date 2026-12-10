// npm install @formulajs/formulajs@4.6.1   (run with TZ=UTC)
const F = require('@formulajs/formulajs');
try { console.log("F.T.DIST(0.5,1,true)", '->', F.T.DIST(0.5,1,true)); } catch (e) { console.log("F.T.DIST(0.5,1,true)", 'THROWS', e.message); }
try { console.log("F.T.DIST(0.5,1,false)", '->', F.T.DIST(0.5,1,false)); } catch (e) { console.log("F.T.DIST(0.5,1,false)", 'THROWS', e.message); }
