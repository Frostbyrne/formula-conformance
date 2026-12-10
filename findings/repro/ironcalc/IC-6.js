// npm install @ironcalc/nodejs@0.9.1
const { Model } = require('@ironcalc/nodejs');
const m = new Model('w', 'en', 'UTC', 'en');
m.setUserInput(0, 1, 1, "=FV(1E-15,360,-100)");
m.setUserInput(0, 2, 1, "=PMT(1E-15,360,100000)");
m.setUserInput(0, 3, 1, "=FV(1E-12,120,-1,0,0)");
m.evaluate();
console.log("=FV(1E-15,360,-100)", '->', m.getCellValue(0, 1, 1));
console.log("=PMT(1E-15,360,100000)", '->', m.getCellValue(0, 2, 1));
console.log("=FV(1E-12,120,-1,0,0)", '->', m.getCellValue(0, 3, 1));
