// npm install @univerjs/core@1.6.3 @univerjs/engine-formula@1.6.3 @univerjs/sheets@1.6.3 @univerjs/sheets-formula@1.6.3 rxjs@7.8.2
// Run: node UV-4.mjs   (Node >= 20; headless, no UI plugins)
// UV-4: NORM.S.INV/NORMSINV/NORM.INV/NORMINV inaccurate in the tails (crude start + 2 Newton steps on the cancelled erfc): NORM.S.INV(1E-20) = -9.1469
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { Univer, UniverInstanceType, LocaleType, LogLevel, mergeLocales } from '@univerjs/core';
import { FUniver } from '@univerjs/core/facade';
import '@univerjs/engine-formula/facade';
import '@univerjs/sheets/facade';
import '@univerjs/sheets-formula/facade';
import { UniverFormulaEnginePlugin } from '@univerjs/engine-formula';
import { UniverSheetsPlugin } from '@univerjs/sheets';
import { UniverSheetsFormulaPlugin } from '@univerjs/sheets-formula';
import sheetsEnUS from '@univerjs/sheets/locale/en-US';
import sheetsFormulaEnUS from '@univerjs/sheets-formula/locale/en-US';
import engineFormulaEnUS from '@univerjs/engine-formula/locale/en-US';

const version = (p) => JSON.parse(readFileSync(join(dirname(createRequire(import.meta.url).resolve(p)), '..', '..', 'package.json'), 'utf8')).version;
console.log(`Univer @univerjs/engine-formula ${version('@univerjs/engine-formula')}, @univerjs/core ${version('@univerjs/core')}, Node ${process.version}`);

const univer = new Univer({
  locale: LocaleType.EN_US,
  locales: { [LocaleType.EN_US]: mergeLocales(sheetsEnUS, sheetsFormulaEnUS, engineFormulaEnUS) },
  logLevel: LogLevel.ERROR,
});
univer.registerPlugin(UniverFormulaEnginePlugin);
univer.registerPlugin(UniverSheetsPlugin);
univer.registerPlugin(UniverSheetsFormulaPlugin);
univer.createUnit(UniverInstanceType.UNIVER_SHEET, { sheetOrder: ['s1'], sheets: { s1: { id: 's1', name: 'Sheet1', rowCount: 100, columnCount: 26 } } });
const univerAPI = FUniver.newAPI(univer);
const sheet = univerAPI.getActiveWorkbook().getActiveSheet();
const ERRORS = new Set(['#DIV/0!', '#NAME?', '#VALUE!', '#NUM!', '#N/A', '#REF!', '#NULL!', '#SPILL!', '#CALC!', '#CYCLE!', '#ERROR!']);

// [formula, {input cells}, expected]
const cases = [
  ["=NORM.S.INV(1E-20)", {}, "-9.2623400897984076 (ex.stats.0075)"],
  ["=NORMSINV(1E-16)", {}, "-8.2220822161304356 (ex.stats.0078)"],
  ["=NORM.INV(1E-20,0,1)", {}, "-9.2623400897984076 (ex.stats.0143)"],
  ["=NORM.S.INV(1-1E-12)", {}, "7.0344869100478356 (ex.stats.0116)"],
  ["=NORM.S.INV(0.5)", {}, "0 (ex.stats.0097)"],
];

let row = 1;
for (const [formula, cells, expected] of cases) {
  for (const [ref, v] of Object.entries(cells)) sheet.getRange(ref).setValue(v);
  const cell = sheet.getRange(`C${row++}`);
  cell.setValue(formula);
  await univerAPI.getFormula().onCalculationResultApplied(10000);
  const v = cell.getValue();
  const t = cell.getCellData()?.t; // CellValueType: 1 string, 2 number, 3 boolean, 4 forced string
  const shown = t === 2 ? `${v} (number${Number.isFinite(v) ? '' : ', NOT FINITE'})`
    : t === 3 ? `${v ? 'TRUE' : 'FALSE'} (boolean)`
    : (t === 1 && ERRORS.has(v)) ? `${v} (error)` : `${JSON.stringify(v)} (text)`;
  console.log(formula + (Object.keys(cells).length ? '   cells ' + Object.entries(cells).map(([k, x]) => `${k}=${JSON.stringify(x)}`).join(', ') : ''));
  console.log('    Univer:   ' + shown);
  console.log('    expected: ' + expected);
  for (const ref of Object.keys(cells)) sheet.getRange(ref).setValue({ v: null });
}
univer.dispose();
process.exit(0);
