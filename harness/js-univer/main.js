#!/usr/bin/env node
'use strict';
// Usage: node main.js [--case-timeout <seconds>]   (default 15; per-case engine watchdog)
//                     [--root <dir>]   load the Univer packages from <dir>/node_modules (pre-release re-checks only)
// Serves the JSON-lines protocol of ../README.md for the Univer formula engine (engine.js).
// The protocol loop and worker-thread watchdog are shared with the other JS harnesses (../js/common.js).
process.env.TZ = 'UTC';
const path = require('path');
const C = require('../js/common');

function arg(name, dflt) {
  const i = process.argv.indexOf('--' + name);
  return i >= 0 ? process.argv[i + 1] : dflt;
}
C.serve({ module: path.join(__dirname, 'engine.js'), config: { root: arg('root', null) } }, 1000 * parseFloat(arg('case-timeout', '15')));
