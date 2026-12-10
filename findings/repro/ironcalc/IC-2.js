// npm install @ironcalc/nodejs@0.9.1
const { Model } = require('@ironcalc/nodejs');
const m = new Model('w', 'en', 'UTC', 'en');
m.setUserInput(0, 1, 1, "=TEXT(2.5,\"0\")");
m.setUserInput(0, 2, 1, "=TEXT(1234.5,\"#,##0\")");
m.setUserInput(0, 3, 1, "=TEXT(0.125,\"0.00\")");
m.evaluate();
console.log("=TEXT(2.5,\"0\")", '->', m.getCellValue(0, 1, 1));
console.log("=TEXT(1234.5,\"#,##0\")", '->', m.getCellValue(0, 2, 1));
console.log("=TEXT(0.125,\"0.00\")", '->', m.getCellValue(0, 3, 1));
