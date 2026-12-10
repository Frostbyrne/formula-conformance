// npm install @ironcalc/nodejs@0.9.1
const { Model } = require('@ironcalc/nodejs');
const m = new Model('w', 'en', 'UTC', 'en');
m.setUserInput(0, 1, 1, "=T.INV.2T(1E-12,4)");
m.setUserInput(0, 2, 1, "=CHISQ.INV.RT(1E-10,3)");
m.setUserInput(0, 3, 1, "=T.DIST(1E-8,4,TRUE)");
m.evaluate();
console.log("=T.INV.2T(1E-12,4)", '->', m.getCellValue(0, 1, 1));
console.log("=CHISQ.INV.RT(1E-10,3)", '->', m.getCellValue(0, 2, 1));
console.log("=T.DIST(1E-8,4,TRUE)", '->', m.getCellValue(0, 3, 1));
