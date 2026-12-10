// npm install @ironcalc/nodejs@0.9.1
const { Model } = require('@ironcalc/nodejs');
const m = new Model('w', 'en', 'UTC', 'en');
m.setUserInput(0, 1, 1, "=STDEVA(TRUE,FALSE)");
m.setUserInput(0, 2, 1, "=STDEVPA(TRUE,FALSE)");
m.evaluate();
console.log("=STDEVA(TRUE,FALSE)", '->', m.getCellValue(0, 1, 1));
console.log("=STDEVPA(TRUE,FALSE)", '->', m.getCellValue(0, 2, 1));
