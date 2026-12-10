// npm install @univerjs/core@1.6.3 @univerjs/engine-formula@1.6.3 @univerjs/sheets@1.6.3 @univerjs/sheets-formula@1.6.3 rxjs@7.8.2
// Run: node UV-3.mjs   (Node >= 20; headless, no UI plugins)
// UV-3: NORM.S.DIST/NORMSDIST/NORM.DIST lower tail and ERFC/ERFC.PRECISE upper tail computed as 1 - erf: 0 below z = -8.3, 1.8% off at z = -8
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
  ["=NORM.S.DIST(-10,TRUE)", {}, "7.6198530241605261E-24 (ex.stats.0009)"],
  ["=NORMSDIST(-8)", {}, "6.2209605742717841E-16 (ex.stats.0012)"],
  ["=NORM.DIST(-3,2,0.5,TRUE)", {}, "7.6198530241605261E-24 (ex.stats.0126)"],
  ["=ERFC(5)", {}, "1.5374597944280349E-12 (ex.stats.0405)"],
  ["=ERFC(10)", {}, "2.0884875837625448E-45 (ex.stats.0407)"],
  ["=ERFC.PRECISE(20)", {}, "5.395865611607901E-176 (ex.stats.0410)"],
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
