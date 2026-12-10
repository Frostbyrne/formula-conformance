'use strict';
// Univer (dream-num/univer) formula engine, run headlessly in Node: core + engine-formula + sheets +
// sheets-formula plugins, no UI/render plugins.  One Univer instance and one workbook per worker thread;
// cells are cleared between cases so cases are independent.  Values are read with the public facade API
// (FRange.getValue(), the computed cell value; FRange.getCellData() for the cell type).
const fs = require('fs');
const path = require('path');
const { createRequire } = require('module');
const C = require('../js/common');

// Univer's own error set (engine-formula ErrorType): Excel's codes plus #CYCLE!, #ERROR!, #GETTING_DATA.
const ERRORS = new Set(['#DIV/0!', '#NAME?', '#VALUE!', '#NUM!', '#N/A', '#CYCLE!', '#REF!', '#SPILL!', '#CALC!',
  '#ERROR!', '#GETTING_DATA', '#NULL!']);
const SETTLE_MS = 10000; // per-case wait for the calculation result to be applied (the worker watchdog is 15 s)
let CellValueType = null;

function inputCell(v) {
  if (typeof v === 'number') return { v, t: CellValueType.NUMBER };
  if (typeof v === 'boolean') return { v: v ? 1 : 0, t: CellValueType.BOOLEAN };
  if (v === null || v === undefined) return null;
  // Text cells: FORCE_STRING is what Univer stores for apostrophe-prefixed input, so "123", "TRUE" or
  // "2020-01-01" stay text (see README).
  return { v: String(v), t: CellValueType.FORCE_STRING };
}

// config.root: directory whose node_modules holds the Univer packages (default: this directory).  Used only
// to re-check findings on a pre-release (main.js --root); the registered impl always uses ./node_modules.
module.exports = function make(config) {
  const R = config && config.root ? createRequire(path.join(path.resolve(config.root), 'package.json')) : require;
  const core = R('@univerjs/core');
  const { FUniver } = R('@univerjs/core/facade');
  R('@univerjs/engine-formula/facade');
  R('@univerjs/sheets/facade');
  R('@univerjs/sheets-formula/facade');
  const { UniverFormulaEnginePlugin } = R('@univerjs/engine-formula');
  const { UniverSheetsPlugin } = R('@univerjs/sheets');
  const { UniverSheetsFormulaPlugin } = R('@univerjs/sheets-formula');
  // package.json is not in the packages' export maps: read it next to the resolved entry (lib/cjs/index.js)
  const pkgVersion = (name) => JSON.parse(fs.readFileSync(path.join(path.dirname(R.resolve(name)), '..', '..', 'package.json'), 'utf8')).version;
  const VERSION = pkgVersion('@univerjs/engine-formula');
  const CORE_VERSION = pkgVersion('@univerjs/core');
  CellValueType = core.CellValueType;
  const locales = {
    [core.LocaleType.EN_US]: core.mergeLocales(
      R('@univerjs/sheets/locale/en-US'),
      R('@univerjs/sheets-formula/locale/en-US'),
      R('@univerjs/engine-formula/locale/en-US')),
  };
  const univer = new core.Univer({ locale: core.LocaleType.EN_US, locales, logLevel: core.LogLevel.ERROR });
  univer.registerPlugin(UniverFormulaEnginePlugin);
  univer.registerPlugin(UniverSheetsPlugin);
  univer.registerPlugin(UniverSheetsFormulaPlugin);
  univer.createUnit(core.UniverInstanceType.UNIVER_SHEET, {
    id: 'wb', sheetOrder: ['s1'],
    sheets: { s1: { id: 's1', name: 'Sheet1', rowCount: 1000, columnCount: 60 } },
  });
  const api = FUniver.newAPI(univer);
  const ws = api.getActiveWorkbook().getActiveSheet();
  const formula = api.getFormula();
  const F = C.FORMULA_CELL;
  let used = [];

  async function settle() { await formula.onCalculationResultApplied(SETTLE_MS); }

  return {
    info() {
      return { impl: `Univer ${VERSION} (@univerjs/core ${CORE_VERSION}, engine-formula + sheets + sheets-formula, headless Node, locale en-US)`, dialect: 'excel' };
    },
    async evalCase(c) {
      // clear the previous case (inputs and formula cell); wait so the dependency graph is updated
      if (used.length) {
        for (const ref of used) ws.getRange(ref).setValue({ v: null, f: null, si: null, t: null });
        used = [];
        await settle();
      }
      for (const [ref, v] of Object.entries(c.cells || {})) {
        const cell = inputCell(v);
        if (cell === null) continue;
        ws.getRange(ref).setValue(cell);
        used.push(ref);
      }
      const rng = ws.getRange(F.ref);
      used.push(F.ref);
      rng.setValue(c.formula);
      await settle();
      const data = rng.getCellData() || {};
      const v = rng.getValue(); // computed value, full precision (getCellData().v is display-rounded to 12 digits)
      const t = data.t;
      if (v === null || v === undefined || v === '') {
        if (t === CellValueType.STRING || t === CellValueType.FORCE_STRING) return { t: 's', v: '' };
        return C.num(0); // empty result displays as 0
      }
      if (t === CellValueType.BOOLEAN) {
        if (typeof v === 'boolean') return { t: 'b', v };
        if (v === 1 || v === 0) return { t: 'b', v: v === 1 };
        const s = String(v).toUpperCase();
        if (s === 'TRUE' || s === 'FALSE') return { t: 'b', v: s === 'TRUE' };
        return 'err:unexpected boolean cell value ' + JSON.stringify(v);
      }
      if (t === CellValueType.NUMBER || (t === undefined && typeof v === 'number')) {
        const n = typeof v === 'number' ? v : Number(v);
        return C.num(n);
      }
      if (t === CellValueType.STRING && typeof v === 'string' && ERRORS.has(v)) return C.err(v);
      if (t === CellValueType.STRING || t === CellValueType.FORCE_STRING || typeof v === 'string') return { t: 's', v: String(v) };
      return 'err:unexpected cell ' + JSON.stringify(data) + ' value ' + JSON.stringify(v);
    },
  };
};
