#!/usr/bin/env node
// Re-run the formulas of findings/bugs.json on one JavaScript engine through its public API.
//
//   MODDIR=<dir containing node_modules> node verify_js.js <engine> [--all] [--out file.json]
//
// engine: hyperformula | formulajs | ffp | socialcalc | ironcalc
// Without --all only the bugs filed against <engine> are run; with --all every bug's
// Excel-syntax formula is evaluated too (used as the "second engine" check).
// Each item runs in a child process (20 s limit, 512 MB heap) so a hang, stack
// overflow or OOM in the engine cannot take the runner down.
'use strict';
const fs = require('fs');
const path = require('path');
const { spawnSync } = require('child_process');

const MODDIR = process.env.MODDIR || process.cwd();
const req = (m) => require(require.resolve(m, { paths: [MODDIR] }));
const BUGS = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'bugs.json'), 'utf8'));

function colNum(s) { return s.split('').reduce((a, ch) => a * 26 + ch.charCodeAt(0) - 64, 0); }
function rc(ref) { const m = ref.match(/^([A-Z]+)(\d+)$/); return { row: Number(m[2]), col: colNum(m[1]) }; }
function out(v) {
  if (v === null || v === undefined) return { t: 'empty' };
  if (typeof v === 'number') return { t: 'n', v: Number.isFinite(v) ? v : String(v) };
  if (typeof v === 'string') return { t: 's', v };
  if (typeof v === 'boolean') return { t: 'b', v };
  if (v instanceof Date) return { t: 'date', v: v.toISOString() };
  if (v instanceof Error) return { t: 'e', v: v.message };
  return { t: 'other', v: JSON.stringify(v) };
}

// ---- one item, in this process (child mode)
async function evalOne(engine, item) {
  const cells = item.cells || {};
  if (engine === 'hyperformula') {
    const { HyperFormula } = req('hyperformula');
    const grid = [];
    for (const [ref, v] of Object.entries(cells)) { const { row, col } = rc(ref); grid[row - 1] = grid[row - 1] || []; grid[row - 1][col - 1] = v; }
    for (let r = 0; r < 100; r++) grid[r] = grid[r] || [];
    grid[99][25] = item.xl;
    const hf = HyperFormula.buildFromArray(grid, { licenseKey: 'gpl-v3', smartRounding: false });
    const v = hf.getCellValue({ sheet: 0, row: 99, col: 25 });
    if (v && typeof v === 'object' && 'type' in v && 'value' in v) return { t: 'e', v: v.value, msg: v.message };
    return out(v);
  }
  if (engine === 'ironcalc') {
    const { Model } = req('@ironcalc/nodejs');
    const m = new Model('w', 'en', 'UTC', 'en');
    for (const [ref, v] of Object.entries(cells)) {
      const { row, col } = rc(ref);
      m.setUserInput(0, row, col, typeof v === 'boolean' ? (v ? 'TRUE' : 'FALSE') : typeof v === 'string' ? "'" + v : String(v));
    }
    m.setUserInput(0, 100, 26, item.xl);
    m.evaluate();
    const v = m.getCellValue(0, 100, 26);
    const t = m.getCellType(0, 100, 26);
    if (t === 16) return { t: 'e', v: String(v) };
    return out(v);
  }
  if (engine === 'ffp') {
    const FormulaParser = req('fast-formula-parser');
    const get = (row, col) => { for (const [ref, v] of Object.entries(cells)) { const p = rc(ref); if (p.row === row && p.col === col) return v; } return null; };
    const parser = new FormulaParser({
      onCell: ({ row, col }) => get(row, col),
      onRange: (r) => { const o = []; for (let i = r.from.row; i <= r.to.row; i++) { const row = []; for (let j = r.from.col; j <= r.to.col; j++) row.push(get(i, j)); o.push(row); } return o; },
    });
    try {
      let v = parser.parse(item.xl.replace(/^=/, ''), { sheet: 'Sheet1', row: 100, col: 26 });
      while (Array.isArray(v)) v = v[0];
      if (v && v.error) return { t: 'e', v: v.error };
      return out(v);
    } catch (e) { return { t: 'throws', v: (e.error || '') + ' ' + e.message }; }
  }
  if (engine === 'socialcalc') {
    const SC = req('socialcalc');
    const sheet = new SC.Sheet();
    const exec = (c) => SC.ExecuteSheetCommand(sheet, new SC.Parse(c), false);
    for (const [ref, v] of Object.entries(cells)) {
      if (typeof v === 'number') exec(`set ${ref} value n ${v}`);
      else if (typeof v === 'boolean') exec(`set ${ref} constant nl ${v ? 1 : 0} ${v ? 'TRUE' : 'FALSE'}`);
      else exec(`set ${ref} text t ${v}`);
    }
    exec('set Z100 formula ' + item.xl.replace(/^=/, ''));
    return await new Promise((res) => {
      sheet.statuscallback = (_d, st) => {
        if (st !== 'calcfinished') return;
        const c = sheet.GetAssuredCell('Z100');
        const vt = String(c.valuetype || '');
        if (vt.startsWith('e')) res({ t: 'e', v: vt.length > 1 ? vt.slice(1) : String(c.errors || c.datavalue) });
        else if (vt.startsWith('n')) res({ t: 'n', v: Number(c.datavalue) });
        else res(out(c.datavalue));
      };
      SC.RecalcSheet(sheet);
    });
  }
  if (engine === 'formulajs') {
    if (!item.js) return { t: 'skip', v: 'no direct-call form' };
    const F = req('@formulajs/formulajs');
    try { return out(Function('F', 'return (' + item.js + ')')(F)); }
    catch (e) { return { t: 'throws', v: e.constructor.name + ': ' + e.message }; }
  }
  throw new Error('unknown engine ' + engine);
}

function version(engine) {
  const pkg = { hyperformula: 'hyperformula', formulajs: '@formulajs/formulajs', ffp: 'fast-formula-parser', socialcalc: 'socialcalc', ironcalc: '@ironcalc/nodejs' }[engine];
  const dir = path.dirname(require.resolve(pkg, { paths: [MODDIR] }));
  let d = dir;
  while (!fs.existsSync(path.join(d, 'package.json')) || JSON.parse(fs.readFileSync(path.join(d, 'package.json'))).name !== pkg) d = path.dirname(d);
  return pkg + '@' + JSON.parse(fs.readFileSync(path.join(d, 'package.json'))).version;
}

function matches(exp, got) {
  if (!got || got.t !== exp.t) {
    if (exp.t === 'n' && got && got.t === 'date') { // formulajs DATE returns a JS Date
      const serial = (Date.parse(got.v) - Date.UTC(1899, 11, 30)) / 86400000;
      return Math.abs(serial - exp.v) < 1e-9;
    }
    return false;
  }
  if (exp.t === 'e') return exp.v === 'Error' || exp.v === got.v;
  if (exp.t === 'n') return Math.abs(got.v - exp.v) <= (exp.v === 0 ? 1e-12 : 1e-9 * Math.abs(exp.v));
  return exp.v === got.v;
}

if (process.argv[2] === '--child') {
  const [engine, json] = [process.argv[3], process.argv[4]];
  evalOne(engine, JSON.parse(json)).then((r) => { process.stdout.write(JSON.stringify(r)); process.exit(0); },
    (e) => { process.stdout.write(JSON.stringify({ t: 'throws', v: String(e && e.message) })); process.exit(0); });
} else {
  const engine = process.argv[2];
  const all = process.argv.includes('--all');
  const oi = process.argv.indexOf('--out');
  const rows = [];
  const ver = version(engine);
  for (const bug of BUGS) {
    const own = bug.engine === engine || (bug.shared_with || []).includes(engine);
    if (!own && !all) continue;
    for (const item of bug.items) {
      const r = spawnSync(process.execPath, ['--max-old-space-size=512', __filename, '--child', engine, JSON.stringify(item)],
        { env: { ...process.env, TZ: bug.tz || process.env.TZ || 'UTC' }, timeout: 20000, encoding: 'utf8', maxBuffer: 1 << 20 });
      let got;
      if (r.error && r.error.code === 'ETIMEDOUT') got = { t: 'hang', v: 'no result within 20 s (child killed)' };
      else if (r.status !== 0 || !r.stdout) got = { t: 'crash', v: `exit ${r.status} signal ${r.signal}: ${(r.stderr || '').split('\n').filter(Boolean).slice(-1)[0] || ''}` };
      else got = JSON.parse(r.stdout);
      const row = { bug: bug.id, own, engine: ver, formula: item.xl, js: item.js, cells: item.cells, expected: item.expect, got, matches_expected: matches(item.expect, got) };
      rows.push(row);
      console.log(`${bug.id.padEnd(8)} ${own ? 'OWN ' : '    '}${row.matches_expected ? 'ok  ' : 'FAIL'} ${(engine === 'formulajs' && item.js ? item.js : item.xl).slice(0, 70).padEnd(70)} -> ${JSON.stringify(got).slice(0, 90)}`);
    }
  }
  if (oi > 0) fs.writeFileSync(process.argv[oi + 1], JSON.stringify({ engine: ver, node: process.version, tz_default: 'UTC', rows }, null, 1));
}
