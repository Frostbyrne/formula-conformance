// npm install @ironcalc/nodejs@0.9.1
const { Model } = require('@ironcalc/nodejs');
const m = new Model('w', 'en', 'UTC', 'en');
m.setUserInput(0, 1, 1, "=T.TEST({1,2,4,8,16},{32,64,128,256,512,1024},1,1)");
m.evaluate();
console.log("=T.TEST({1,2,4,8,16},{32,64,128,256,512,1024},1,1)", '->', m.getCellValue(0, 1, 1));
