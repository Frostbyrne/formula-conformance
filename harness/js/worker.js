'use strict';
// Worker thread: loads one engine configuration and evaluates cases sent by common.serve().
process.env.TZ = 'UTC';
const { parentPort, workerData } = require('worker_threads');
// Keep the protocol stdout clean: engine chatter goes to stderr.
console.log = console.info = console.warn = console.debug = (...a) => process.stderr.write(a.join(' ') + '\n');
let engine = null, loadError = null;
try { engine = require(workerData.module)(workerData.config); } catch (e) { loadError = e; }

parentPort.on('message', async (m) => {
  let res;
  try {
    if (loadError) throw loadError;
    if (m.op === 'info') res = engine.info();
    else {
      res = await engine.evalCase(m.case);
      if (res === undefined || res === null) res = 'err:no result';
    }
  } catch (e) {
    res = 'err:' + String((e && e.message) || e).replace(/\s+/g, ' ').slice(0, 300);
  }
  parentPort.postMessage({ id: m.id, res });
});
