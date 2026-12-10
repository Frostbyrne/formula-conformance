// npm install @univerjs/core@1.6.3 @univerjs/engine-formula@1.6.3 @univerjs/sheets@1.6.3 @univerjs/sheets-formula@1.6.3 rxjs@7.8.2
// Run: node UV-6.mjs   (Node >= 20; headless, no UI plugins)
// UV-6: Discrete distributions overflow in COMBIN/factorial: BINOM.DIST, BINOMDIST, BINOM.DIST.RANGE, NEGBINOM.DIST return Infinity as a number (ISNUMBER TRUE, not caught by IFERROR); POISSON.DIST(200,180,FALSE) is NaN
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
  ["=BINOM.DIST(500,1030,0.5,FALSE)", {}, "0.016063236982868872 (ex.stats.0329)"],
  ["=BINOM.DIST(500,1030,0.5,TRUE)", {}, "0.1831056088999592 (ex.stats.0331)"],
  ["=BINOMDIST(500,1030,0.5,FALSE)", {}, "0.016063236982868872 (ex.stats.0330)"],
  ["=ISNUMBER(BINOM.DIST(500,1030,0.5,FALSE))", {}, "TRUE (with a finite value)"],
  ["=IFERROR(BINOM.DIST(500,1030,0.5,FALSE),-1)", {}, "0.016063236982868872"],
  ["=BINOM.DIST.RANGE(1030,0.5,500)", {}, "0.016063236982868872"],
  ["=NEGBINOM.DIST(500,600,0.5,FALSE)", {}, "0.00013896665109996532"],
  ["=POISSON.DIST(200,180,FALSE)", {}, "0.0096517405273813987"],
  ["=BINOM.DIST(500,1000,0.5,FALSE)", {}, "0.025225018178360802 (n = 1000: correct)"],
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
