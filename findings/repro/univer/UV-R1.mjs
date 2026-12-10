// npm install @univerjs/core@1.7.0-alpha.1 @univerjs/engine-formula@1.7.0-alpha.1 @univerjs/sheets@1.7.0-alpha.1 @univerjs/sheets-formula@1.7.0-alpha.1 rxjs@7.8.2
// Run: node UV-R1.mjs   (Node >= 20; headless, no UI plugins)
// UV-R1: Regressions in the 1.7.0-alpha.1 pre-release (1.6.3 is correct): MAX/MIN/MAXA turn an argument's error into #VALUE!; POISSON accepts a negative mean; HYPGEOMDIST/HYPGEOM.DIST accept sample_s > number_sample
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
  ["=MAX(NA())", {}, "#N/A (Microsoft: error values as arguments cause errors; of.stats.0764)"],
  ["=MAX(1,1/0)", {}, "#DIV/0!"],
  ["=MIN(NA(),2)", {}, "#N/A"],
  ["=MAXA(NA())", {}, "#N/A (of.stats.0769)"],
  ["=ISNA(MAX(A1:A2))", {"A1": 1}, "FALSE (no error in range: control)"],
  ["=POISSON(0,-1,TRUE)", {}, "#NUM! (Microsoft: mean < 0 gives #NUM!; of.stats.0835)"],
  ["=HYPGEOMDIST(4,3,3,6)", {}, "#NUM! (Microsoft: sample_s > MIN(number_sample, population_s) gives #NUM!; of.stats.0727)"],
  ["=HYPGEOM.DIST(4,3,3,6,FALSE)", {}, "#NUM!"],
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
