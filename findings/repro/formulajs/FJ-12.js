// npm install @formulajs/formulajs@4.6.1   (run with TZ=UTC)
const F = require('@formulajs/formulajs');
try { console.log("F.MIRR([100,200,-50,300,-200],0.05,0.06)", '->', F.MIRR([100,200,-50,300,-200],0.05,0.06)); } catch (e) { console.log("F.MIRR([100,200,-50,300,-200],0.05,0.06)", 'THROWS', e.message); }
