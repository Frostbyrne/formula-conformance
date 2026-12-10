'use strict';
// SocialCalc (EtherCalc's engine), npm "socialcalc", run headless in Node: cells are set with sheet
// commands ("set A1 value n 1.5", "set A2 text t ...", "set A3 constant nl 1 TRUE",
// "set Z100 formula ..."), then SocialCalc.RecalcSheet() runs (timer-sliced, so we await the
// 'calcfinished' status callback).
const SC = require('socialcalc');
const C = require('../common');
const VERSION = require('socialcalc/package.json').version;
const RECALC_TIMEOUT_MS = 10000;

function cmdFor(ref, v) {
  if (typeof v === 'number') return `set ${ref} value n ${String(v)}`;
  if (typeof v === 'boolean') return `set ${ref} constant nl ${v ? 1 : 0} ${v ? 'TRUE' : 'FALSE'}`;
  if (v === null || v === undefined) return null;
  return `set ${ref} text t ${SC.encodeForSave(String(v))}`;
}

function exec(sheet, cmd) {
  const p = new SC.Parse(cmd);
  SC.ExecuteSheetCommand(sheet, p, false);
}

function convert(cell) {
  const vt = String(cell.valuetype || '');
  const dv = cell.datavalue;
  const k = vt.charAt(0);
  if (k === 'n') {
    if (vt === 'nl') return { t: 'b', v: Number(dv) !== 0 };
    return C.num(Number(dv));
  }
  if (k === 't') return { t: 's', v: String(dv) };
  if (k === 'b' || vt === '') return C.num(0); // blank
  if (k === 'e') {
    if (vt.length > 1) return C.err(vt.slice(1));
    // Bare 'e': SocialCalc's parse/evaluation message (not an Excel error code).
    const msg = String(cell.errors || dv || '');
    if (/^Unknown function/i.test(msg)) return C.err('#NAME?');
    return C.err('#ERROR!');
  }
  return 'err:unexpected valuetype ' + vt;
}

module.exports = function make(_config) {
  return {
    info() { return { impl: `SocialCalc ${VERSION} (npm socialcalc, headless)`, dialect: 'own' }; },
    evalCase(c) {
      return new Promise((resolve) => {
        const sheet = new SC.Sheet();
        for (const [ref, v] of Object.entries(c.cells || {})) {
          const cmd = cmdFor(ref.toUpperCase(), v);
          if (cmd) exec(sheet, cmd);
        }
        const F = C.FORMULA_CELL;
        exec(sheet, `set ${F.ref} formula ${c.formula.replace(/^=/, '')}`);
        let done = false;
        const timer = setTimeout(() => {
          if (done) return;
          done = true;
          // reset the global recalc state so the next case can run
          SC.RecalcClearTimeout();
          SC.RecalcInfo.currentState = SC.RecalcInfo.state.idle;
          SC.RecalcInfo.queue = [];
          SC.RecalcInfo.sheet = null;
          resolve('err:recalc did not finish in ' + RECALC_TIMEOUT_MS + ' ms');
        }, RECALC_TIMEOUT_MS);
        sheet.statuscallback = (_d, status) => {
          if (status !== 'calcfinished' || done) return;
          done = true;
          clearTimeout(timer);
          try { resolve(convert(sheet.GetAssuredCell(F.ref))); } catch (e) { resolve('err:' + e.message); }
        };
        SC.RecalcSheet(sheet);
      });
    },
  };
};
