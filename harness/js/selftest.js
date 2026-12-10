#!/usr/bin/env node
'use strict';
// Smoke test: start every impls.json entry, run the smoke formulas, print one row per engine.
// Exit 1 if an engine fails the protocol or gets =1+1 wrong.
const { spawnSync } = require('child_process');
const path = require('path');
const impls = require('./impls.json');

const SMOKE = [
  ['=1+1', {}],
  ['=ROUND(2.675,2)', {}],
  ['=DATE(1900,2,29)', {}],
  ['=NORM.S.INV(1E-10)', {}],
  ['=IRR({-100,230,-132})', {}],
  ['=IRR(A1:A3)', { A1: -100, A2: 230, A3: -132 }],
  ['=LEN("\u{1F600}")', {}],
  ['=UPPER("ß")', {}],
  ['=XIRR(A1:A3,B1:B3)', { A1: -100, A2: 230, A3: -132, B1: 39448, B2: 39813, B3: 40178 }],
];
const req = [{ op: 'info' }, { op: 'eval', cases: SMOKE.map(([formula, cells]) => ({ formula, cells })) }]
  .map((o) => JSON.stringify(o)).join('\n') + '\n';
const fmt = (r) => (typeof r === 'string' ? r : r.t === 'e' ? r.v : JSON.stringify(r.v));
let bad = 0;
const rows = [];
for (const impl of impls) {
  const res = spawnSync('nice', ['-n', '19', ...impl.cmd], { cwd: path.join(__dirname, impl.cwd || '.'), input: req, encoding: 'utf8', timeout: 120000 });
  const lines = (res.stdout || '').trim().split('\n');
  let info, out;
  try { info = JSON.parse(lines[0]); out = JSON.parse(lines[1]).r; } catch (e) {
    bad++; rows.push(`${impl.name}: PROTOCOL FAILURE ${e.message} ${(res.stderr || '').slice(0, 300)}`); continue;
  }
  if (!out || out.length !== SMOKE.length || out[0].v !== 2) bad++;
  rows.push(`${impl.name} [${info.dialect}] ${info.impl}\n  ` + SMOKE.map(([f], i) => `${f} -> ${fmt(out[i])}`).join('\n  '));
}
console.log(rows.join('\n'));
process.exit(bad ? 1 : 0);
