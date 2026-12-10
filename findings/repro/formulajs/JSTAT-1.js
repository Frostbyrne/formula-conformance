// npm install @formulajs/formulajs@4.6.1   (run with TZ=UTC)
const F = require('@formulajs/formulajs');
try { console.log("F.NORM.S.INV(1e-20)", '->', F.NORM.S.INV(1e-20)); } catch (e) { console.log("F.NORM.S.INV(1e-20)", 'THROWS', e.message); }
try { console.log("F.ERF(1e-300)", '->', F.ERF(1e-300)); } catch (e) { console.log("F.ERF(1e-300)", 'THROWS', e.message); }
try { console.log("F.CHISQ.DIST.RT(100,3)", '->', F.CHISQ.DIST.RT(100,3)); } catch (e) { console.log("F.CHISQ.DIST.RT(100,3)", 'THROWS', e.message); }
