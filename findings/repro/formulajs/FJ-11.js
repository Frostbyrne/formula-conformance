// npm install @formulajs/formulajs@4.6.1   (run with TZ=UTC)
const F = require('@formulajs/formulajs');
try { console.log("F.HYPGEOMDIST(4,3,3,6)", '->', F.HYPGEOMDIST(4,3,3,6)); } catch (e) { console.log("F.HYPGEOMDIST(4,3,3,6)", 'THROWS', e.message); }
try { console.log("F.PERMUT(-4,2)", '->', F.PERMUT(-4,2)); } catch (e) { console.log("F.PERMUT(-4,2)", 'THROWS', e.message); }
try { console.log("F.REPT('X',2.9)", '->', F.REPT('X',2.9)); } catch (e) { console.log("F.REPT('X',2.9)", 'THROWS', e.message); }
