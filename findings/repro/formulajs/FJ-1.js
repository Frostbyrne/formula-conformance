// npm install @formulajs/formulajs@4.6.1   (run with TZ=UTC)
const F = require('@formulajs/formulajs');
try { console.log("F.NORMSDIST(-0.5)", '->', F.NORMSDIST(-0.5)); } catch (e) { console.log("F.NORMSDIST(-0.5)", 'THROWS', e.message); }
try { console.log("F.CHIDIST(0.5,1)", '->', F.CHIDIST(0.5,1)); } catch (e) { console.log("F.CHIDIST(0.5,1)", 'THROWS', e.message); }
try { console.log("F.CHIINV(0.93,1)", '->', F.CHIINV(0.93,1)); } catch (e) { console.log("F.CHIINV(0.93,1)", 'THROWS', e.message); }
try { console.log("F.TINV(0.546449,60)", '->', F.TINV(0.546449,60)); } catch (e) { console.log("F.TINV(0.546449,60)", 'THROWS', e.message); }
try { console.log("F.LOGNORMDIST(1,1,4)", '->', F.LOGNORMDIST(1,1,4)); } catch (e) { console.log("F.LOGNORMDIST(1,1,4)", 'THROWS', e.message); }
