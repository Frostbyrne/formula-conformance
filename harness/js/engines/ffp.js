'use strict';
// fast-formula-parser (LesterLyu): its own Chevrotain parser + function library.  The host supplies
// cell values through onCell / onRange callbacks; we serve them from the case's cells map.
const FormulaParser = require('fast-formula-parser');
const { FormulaError } = FormulaParser;
const C = require('../common');
const VERSION = require('fast-formula-parser/package.json').version;

function convertValue(v) {
  if (Array.isArray(v)) { // array result: report the top-left element (spill anchor)
    let x = v;
    while (Array.isArray(x)) x = x[0];
    return convertValue(x);
  }
  if (v instanceof FormulaError) return C.err(v.error);
  if (typeof v === 'number') return C.num(v);
  if (typeof v === 'string') return { t: 's', v };
  if (typeof v === 'boolean') return { t: 'b', v };
  if (v === null || v === undefined) return C.num(0);
  if (v && typeof v === 'object' && 'ref' in v) return 'err:reference result';
  return 'err:unexpected value ' + JSON.stringify(v);
}

module.exports = function make(_config) {
  let cells = {};
  const get = (row, col) => {
    const v = cells[C.numToCol(col) + row];
    return v === undefined ? null : v;
  };
  const parser = new FormulaParser({
    onCell: ({ row, col }) => get(row, col),
    onRange: (ref) => {
      const out = [];
      for (let r = ref.from.row; r <= ref.to.row; r++) {
        const row = [];
        for (let c = ref.from.col; c <= ref.to.col; c++) row.push(get(r, c));
        out.push(row);
      }
      return out;
    },
  });
  return {
    info() { return { impl: `fast-formula-parser ${VERSION}`, dialect: 'excel' }; },
    evalCase(c) {
      cells = {};
      for (const [ref, v] of Object.entries(c.cells || {})) cells[ref.toUpperCase().replace(/\$/g, '')] = v;
      const F = C.FORMULA_CELL;
      const formula = c.formula.replace(/^=/, '');
      let v;
      try {
        v = parser.parse(formula, { sheet: 'Sheet1', row: F.row, col: F.col });
      } catch (e) {
        if (e instanceof FormulaError) {
          // Unimplemented functions are thrown as #ERROR! "Function X is not implemented."
          if (/is not implemented/.test(e.message || '')) return C.err('#NAME?');
          return C.err(e.error || '#ERROR!');
        }
        throw e;
      }
      return convertValue(v);
    },
  };
};
