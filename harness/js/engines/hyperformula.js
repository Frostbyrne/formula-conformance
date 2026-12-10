'use strict';
// HyperFormula 3.5.0 (last GPLv3 release; 4.0.0 is proprietary and rejects licenseKey 'gpl-v3' with #LIC!).
const { HyperFormula, DetailedCellError } = require('hyperformula');
const C = require('../common');

// Configurations (argv --config):
//   default  : buildFromArray with only {licenseKey:'gpl-v3'} -- out-of-the-box behaviour
//              (smartRounding=true, precisionRounding=10, precisionEpsilon=1e-13, leapYear1900=false,
//               nullDate=1899-12-30, dateFormats DD/MM/YYYY).
//   fullprec : smartRounding=false (results are not rounded to 10 significant digits), and two
//              syntax normalisations outside string literals, so that functions can be judged:
//              numeric literals 1E5 / 1.5E-3 get a lower-case 'e' (HyperFormula's lexer rejects an
//              upper-case exponent: #ERROR! parse error), and bare TRUE / FALSE become TRUE() / FALSE()
//              (HyperFormula has no boolean literals: bare TRUE is an unknown named expression, #NAME?).
const CONFIGS = {
  default: { opts: {}, lowerE: false, label: 'default config' },
  fullprec: { opts: { smartRounding: false }, lowerE: true, label: 'smartRounding=false; harness rewrites 1E5->1e5 and bare TRUE/FALSE->TRUE()/FALSE()' },
};

// Lower-case the exponent marker of numeric literals outside "..." strings.
function lowerExp(formula) {
  let out = '', inStr = false;
  for (let i = 0; i < formula.length; i++) {
    const ch = formula[i];
    if (ch === '"') { inStr = !inStr; out += ch; continue; }
    if (!inStr && ch === 'E' && /[0-9.]/.test(formula[i - 1] || '') && /[-+0-9]/.test(formula[i + 1] || '')) {
      // make sure the preceding run is a number, not part of a name like A1E... (cell refs never end in E+digit)
      let j = i - 1; while (j >= 0 && /[0-9.]/.test(formula[j])) j--;
      if (j < 0 || !/[A-Za-z_$]/.test(formula[j])) { out += 'e'; continue; }
    }
    out += ch;
  }
  return out;
}

// Bare TRUE / FALSE (not a function call, not part of a longer name) -> TRUE() / FALSE(), outside strings.
function boolCalls(formula) {
  return formula.split(/("(?:[^"]|"")*")/).map((part, i) => (i % 2 ? part
    : part.replace(/(^|[^A-Za-z0-9_.$])(TRUE|FALSE)(?![A-Za-z0-9_.(]|\s*\()/gi, (m, pre, w) => pre + w.toUpperCase() + '()'))).join('');
}

function inputFor(v) {
  if (typeof v === 'string') return "'" + v; // apostrophe: keep "123" / "=x" / dates as text
  return v;
}

module.exports = function make(config) {
  const cfg = CONFIGS[config || 'default'];
  if (!cfg) throw new Error('unknown hyperformula config ' + config);
  const opts = Object.assign({ licenseKey: 'gpl-v3' }, cfg.opts);
  return {
    info() { return { impl: `HyperFormula ${HyperFormula.version} (${cfg.label})`, dialect: 'excel' }; },
    evalCase(c) {
      const F = C.FORMULA_CELL;
      let maxRow = F.row, maxCol = F.col;
      const cells = [];
      for (const [ref, v] of Object.entries(c.cells || {})) {
        if (v === null || v === undefined) continue;
        const p = C.parseA1(ref);
        cells.push([p, v]);
        maxRow = Math.max(maxRow, p.row); maxCol = Math.max(maxCol, p.col);
      }
      const data = [];
      for (let r = 0; r < maxRow; r++) data.push(new Array(maxCol).fill(null));
      for (const [p, v] of cells) data[p.row - 1][p.col - 1] = inputFor(v);
      data[F.row - 1][F.col - 1] = cfg.lowerE ? boolCalls(lowerExp(c.formula)) : c.formula;
      const hf = HyperFormula.buildFromArray(data, opts);
      try {
        const v = hf.getCellValue({ sheet: 0, row: F.row - 1, col: F.col - 1 });
        if (v instanceof DetailedCellError) return C.err(v.value);
        if (typeof v === 'number') return C.num(v);
        if (typeof v === 'string') return { t: 's', v };
        if (typeof v === 'boolean') return { t: 'b', v };
        if (v === null) return C.num(0);
        return 'err:unexpected value ' + JSON.stringify(v);
      } finally {
        hf.destroy();
      }
    },
  };
};
module.exports.lowerExp = lowerExp;
module.exports.boolCalls = boolCalls;
