'use strict';
// Shared JSON-lines protocol loop + value helpers for the JS engine harnesses.
// One process serves one engine configuration (selected by argv in main.js).

const readline = require('readline');

// ---- A1 helpers -----------------------------------------------------------
function colToNum(letters) {
  let n = 0;
  for (const ch of letters.toUpperCase()) n = n * 26 + (ch.charCodeAt(0) - 64);
  return n;
}
function numToCol(n) {
  let s = '';
  while (n > 0) { const m = (n - 1) % 26; s = String.fromCharCode(65 + m) + s; n = Math.floor((n - 1) / 26); }
  return s;
}
// "AB12" -> {row: 12, col: 28} (1-based); tolerates $ signs
function parseA1(ref) {
  const m = /^\$?([A-Za-z]{1,3})\$?(\d+)$/.exec(ref);
  if (!m) throw new Error('bad A1 ref ' + ref);
  return { row: parseInt(m[2], 10), col: colToNum(m[1]) };
}

// Formula is placed in this free cell (row/col 1-based).
const FORMULA_CELL = { ref: 'Z100', row: 100, col: 26 };

// ---- result encoding ------------------------------------------------------
const KNOWN_ERRORS = ['#NULL!', '#DIV/0!', '#VALUE!', '#REF!', '#NAME?', '#NUM!', '#N/A', '#GETTING_DATA',
  '#SPILL!', '#CALC!', '#ERROR!', '#CIRC!', '#N/IMPL!', '#LIC!'];

function num(v) {
  if (Number.isFinite(v)) return { t: 'n', v: Object.is(v, -0) ? 0 : v };
  // Not representable in JSON: report as a string the driver can float() (never matches).
  return { t: 'n', v: Number.isNaN(v) ? 'NaN' : (v > 0 ? 'Infinity' : '-Infinity') };
}
function err(code) { return { t: 'e', v: code }; }

// Serial number (1900 date system, Excel numbering incl. the fictitious 1900-02-29)
// for a JS Date, using its UTC calendar fields (harness runs with TZ=UTC).
function dateToSerial1900(d) {
  const ms = d.getTime();
  if (!Number.isFinite(ms)) return NaN;
  const days = ms / 864e5;
  const base30 = Date.UTC(1899, 11, 30) / 864e5;
  const s = days - base30; // days since 1899-12-30
  // Before 1900-03-01 Excel serials are days since 1899-12-31
  return s < 61 ? s - 1 : s;
}

// ---- protocol loop --------------------------------------------------------
// The engine runs in a worker thread so that a synchronous infinite loop inside an engine
// (e.g. SocialCalc SUBSTITUTE with empty old_text) cannot wedge the protocol: if a case gives no
// result within caseTimeoutMs the worker is terminated, the case is answered with
// "err:engine hang ...", and a fresh worker is started for the next case.
// engineSpec: {module: absolute path of engine module, config}
function serve(engineSpec, caseTimeoutMs) {
  const { Worker } = require('worker_threads');
  const out = (obj) => { process.stdout.write(JSON.stringify(obj) + '\n'); };
  let worker = null, pending = null, seq = 0, infoCache = null;

  function startWorker() {
    worker = new Worker(require('path').join(__dirname, 'worker.js'), { workerData: engineSpec });
    worker.on('message', (m) => {
      if (pending && m.id === pending.id) { const p = pending; pending = null; clearTimeout(p.timer); p.resolve(m.res); }
    });
    worker.on('error', (e) => {
      if (pending) { const p = pending; pending = null; clearTimeout(p.timer); p.resolve('err:worker error: ' + String((e && e.message) || e).slice(0, 200)); }
      worker = null;
    });
    worker.on('exit', () => {
      if (pending) { const p = pending; pending = null; clearTimeout(p.timer); p.resolve('err:worker exited'); }
      worker = null;
    });
  }
  function call(msg, timeoutMs) {
    if (!worker) startWorker();
    return new Promise((resolve) => {
      const id = ++seq;
      const timer = setTimeout(() => {
        if (!pending || pending.id !== id) return;
        pending = null;
        const w = worker; worker = null;
        if (w) w.terminate();
        resolve('err:engine hang: no result within ' + timeoutMs / 1000 + ' s (worker terminated)');
      }, timeoutMs);
      pending = { id, resolve, timer };
      worker.postMessage(Object.assign({ id }, msg));
    });
  }

  const rl = readline.createInterface({ input: process.stdin, terminal: false, crlfDelay: Infinity });
  const queue = [];
  let busy = false, closed = false;
  async function pump() {
    if (busy) return;
    busy = true;
    while (queue.length) {
      const line = queue.shift();
      let req;
      try { req = JSON.parse(line); } catch (e) { out({ error: 'bad json: ' + e.message }); continue; }
      try {
        if (req.op === 'info') {
          if (!infoCache) {
            const r = await call({ op: 'info' }, 60000);
            if (typeof r === 'string') { out({ error: r }); continue; }
            infoCache = r;
          }
          out(infoCache);
        } else if (req.op === 'eval') {
          const r = [];
          for (const c of req.cases || []) {
            let res = await call({ op: 'eval', case: c }, caseTimeoutMs);
            if (res === undefined || res === null) res = 'err:no result';
            r.push(res);
          }
          out({ r });
        } else {
          out({ error: 'unknown op ' + req.op });
        }
      } catch (e) {
        out({ error: 'harness: ' + String((e && e.message) || e) });
      }
    }
    busy = false;
    if (closed) finish();
  }
  function finish() { if (worker) worker.terminate(); process.exit(0); }
  rl.on('line', (line) => { if (line.trim()) { queue.push(line); pump(); } });
  rl.on('close', () => { closed = true; if (!busy && !queue.length) finish(); });
}

module.exports = { colToNum, numToCol, parseA1, FORMULA_CELL, KNOWN_ERRORS, num, err, dateToSerial1900, serve };
