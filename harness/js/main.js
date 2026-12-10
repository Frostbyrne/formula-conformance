#!/usr/bin/env node
'use strict';
// Usage: node main.js --engine <hyperformula|formulajs|ffp|socialcalc|ironcalc> [--config <name>]
//                     [--case-timeout <seconds>]   (default 15; per-case engine watchdog)
process.env.TZ = 'UTC'; // formulajs builds local-time Dates; serials are derived from UTC fields
const path = require('path');
const C = require('./common');

const ENGINES = ['hyperformula', 'formulajs', 'ffp', 'socialcalc', 'ironcalc'];
function arg(name, dflt) {
  const i = process.argv.indexOf('--' + name);
  return i >= 0 ? process.argv[i + 1] : dflt;
}
const which = arg('engine');
if (!ENGINES.includes(which)) {
  process.stderr.write('usage: main.js --engine ' + ENGINES.join('|') + ' [--config name] [--case-timeout s]\n');
  process.exit(2);
}
C.serve({ module: path.join(__dirname, 'engines', which + '.js'), config: arg('config') },
  1000 * parseFloat(arg('case-timeout', '15')));
