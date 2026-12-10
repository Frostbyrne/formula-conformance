'use strict';
// IronCalc via the official Node.js binding (@ironcalc/nodejs, native N-API build of the Rust engine).
const { Model } = require('@ironcalc/nodejs');
const C = require('../common');
const VERSION = require('@ironcalc/nodejs/package.json').version;

// Cell inputs go through setUserInput (the "typed by a user" path).  Strings are always
// prefixed with an apostrophe so that "123", "TRUE", "2020-01-01" or "=x" stay text.
// Numbers are passed as JS shortest round-trip decimal (String(v)).
function inputFor(v) {
  if (typeof v === 'number') return String(v);
  if (typeof v === 'boolean') return v ? 'TRUE' : 'FALSE';
  if (v === null || v === undefined) return null;
  return "'" + String(v);
}

module.exports = function make(_config) {
  return {
    info() { return { impl: `IronCalc ${VERSION} (@ironcalc/nodejs ${VERSION}, locale en, tz UTC)`, dialect: 'excel' }; },
    evalCase(c) {
      const m = new Model('w', 'en', 'UTC', 'en');
      for (const [ref, v] of Object.entries(c.cells || {})) {
        const s = inputFor(v);
        if (s === null) continue;
        const { row, col } = C.parseA1(ref);
        m.setUserInput(0, row, col, s);
      }
      const F = C.FORMULA_CELL;
      m.setUserInput(0, F.row, F.col, c.formula);
      m.evaluate();
      const t = m.getCellType(0, F.row, F.col);
      const v = m.getCellValue(0, F.row, F.col);
      if (t === 16) return C.err(String(v));
      if (t === 4) return { t: 'b', v: !!v };
      if (t === 2) return { t: 's', v: String(v) };
      if (t === 1) return C.num(Number(v));
      if (v === null) return C.num(0); // empty result (e.g. =A1 with A1 empty) displays as 0
      if (typeof v === 'number') return C.num(v);
      if (typeof v === 'boolean') return { t: 'b', v };
      return 'err:unexpected cell type ' + t + ' value ' + JSON.stringify(v);
    },
  };
};
