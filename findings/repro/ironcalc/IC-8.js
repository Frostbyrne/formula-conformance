// npm install @ironcalc/nodejs@0.9.1
const { Model } = require('@ironcalc/nodejs');
const m = new Model('w', 'en', 'UTC', 'en');
m.setUserInput(0, 1, 1, "=UNICHAR(55296)");
m.evaluate();
console.log("=UNICHAR(55296)", '->', m.getCellValue(0, 1, 1));
