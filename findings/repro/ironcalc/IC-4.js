// npm install @ironcalc/nodejs@0.9.1
const { Model } = require('@ironcalc/nodejs');
const m = new Model('w', 'en', 'UTC', 'en');
m.setUserInput(0, 7, 2, "'Hello");  // B7
m.setUserInput(0, 7, 2, "'Hello");  // B7
m.setUserInput(0, 1, 1, "=MAXA(-1,B7)");
m.setUserInput(0, 2, 1, "=MINA(1,B7)");
m.evaluate();
console.log("=MAXA(-1,B7)", '->', m.getCellValue(0, 1, 1));
console.log("=MINA(1,B7)", '->', m.getCellValue(0, 2, 1));
