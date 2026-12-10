'use strict';
// @formulajs/formulajs is a function library, not a spreadsheet: it has no formula parser, no
// cells and no operators.  This harness supplies a small Excel-syntax front end (minieval below)
// and calls formulajs functions directly by name.  What is being tested is formulajs's function
// implementations; the front end's own semantics are deliberately minimal and documented here:
//
//  * Function lookup: the upper-cased name is split on '.' and walked through the export object
//    (NORM.S.INV -> formulajs.NORM.S.INV).  Not found / not a function -> #NAME?.
//  * Arguments: a single cell reference (A1) is passed as its value (number, string, boolean, or
//    null when the cell is empty).  A range (A1:B3) is passed as a 2-D row-major array
//    [[A1,B1],[A2,B2],[A3,B3]] with null for empty cells.  An array constant {1,2;3,4} is passed
//    the same way.  An omitted argument (ROUND(1,)) is passed as null.  Errors produced by a
//    nested call are passed through as the Error object formulajs itself uses.
//  * Operators (+ - * / ^ & % = <> < > <= >=, unary +/-) are evaluated by the harness with Excel-like
//    coercion: numbers as-is, TRUE/FALSE -> 1/0, empty -> 0, numeric text -> number, other text ->
//    #VALUE!; errors propagate left to right; x/0 -> #DIV/0!; 0^0 and non-finite results -> #NUM!;
//    unary minus binds tighter than ^ (-2^2 = 4); ^ is left-associative.  Number->text in & uses
//    15 significant digits.  Comparisons: number < text < boolean, text compared case-insensitively.
//    A range used as an operand contributes its top-left value (no array arithmetic).
//  * Results: formulajs Error objects -> error value (their message is the Excel code); JS Date
//    objects -> 1900-system serial (Excel numbering, TZ=UTC); arrays -> top-left element;
//    null/undefined -> 0.
const F = require('@formulajs/formulajs');
const C = require('../common');
const VERSION = require('@formulajs/formulajs/package.json').version;

const ERR_LITERALS = ['#NULL!', '#DIV/0!', '#VALUE!', '#REF!', '#NAME?', '#NUM!', '#N/A', '#GETTING_DATA'];
function mkErr(code) { const e = new Error(code); return e; }
function isErr(v) { return v instanceof Error; }

// ---------------------------------------------------------------- tokenizer
function tokenize(s) {
  const toks = [];
  let i = 0;
  const re = {
    num: /^(\d+\.?\d*(?:[eE][-+]?\d+)?|\.\d+(?:[eE][-+]?\d+)?)/,
    ref: /^\$?([A-Za-z]{1,3})\$?(\d+)(?![A-Za-z0-9_.(])/,
    name: /^[A-Za-z_\\][A-Za-z0-9_.]*/,
    ws: /^\s+/,
  };
  while (i < s.length) {
    const rest = s.slice(i);
    let m;
    if ((m = re.ws.exec(rest))) { i += m[0].length; continue; }
    const ch = s[i];
    if (ch === '"') {
      let j = i + 1, str = '';
      for (;;) {
        if (j >= s.length) throw new SyntaxError('unterminated string');
        if (s[j] === '"') { if (s[j + 1] === '"') { str += '"'; j += 2; continue; } break; }
        str += s[j++];
      }
      toks.push({ k: 'str', v: str }); i = j + 1; continue;
    }
    if (ch === '#') {
      const e = ERR_LITERALS.find((x) => rest.toUpperCase().startsWith(x));
      if (!e) throw new SyntaxError('bad error literal');
      toks.push({ k: 'errlit', v: e }); i += e.length; continue;
    }
    if ((m = re.num.exec(rest))) { toks.push({ k: 'num', v: parseFloat(m[0]) }); i += m[0].length; continue; }
    if ((m = re.ref.exec(rest))) { toks.push({ k: 'ref', v: m[1].toUpperCase() + m[2] }); i += m[0].length; continue; }
    if ((m = re.name.exec(rest))) { toks.push({ k: 'name', v: m[0] }); i += m[0].length; continue; }
    const two = rest.slice(0, 2);
    if (two === '<=' || two === '>=' || two === '<>') { toks.push({ k: 'op', v: two }); i += 2; continue; }
    if ('+-*/^&%=<>(),;{}:'.includes(ch)) { toks.push({ k: 'op', v: ch }); i += 1; continue; }
    throw new SyntaxError('unexpected character ' + ch);
  }
  return toks;
}

// ---------------------------------------------------------------- parser
function parse(formula) {
  const toks = tokenize(formula.replace(/^=/, ''));
  let p = 0;
  const peek = () => toks[p];
  const isOp = (v) => toks[p] && toks[p].k === 'op' && toks[p].v === v;
  const expect = (v) => { if (!isOp(v)) throw new SyntaxError('expected ' + v); p++; };

  function comparison() {
    let l = concat();
    while (peek() && peek().k === 'op' && ['=', '<>', '<', '>', '<=', '>='].includes(peek().v)) {
      const op = toks[p++].v; l = { k: 'bin', op, l, r: concat() };
    }
    return l;
  }
  function concat() {
    let l = additive();
    while (isOp('&')) { p++; l = { k: 'bin', op: '&', l, r: additive() }; }
    return l;
  }
  function additive() {
    let l = mult();
    while (isOp('+') || isOp('-')) { const op = toks[p++].v; l = { k: 'bin', op, l, r: mult() }; }
    return l;
  }
  function mult() {
    let l = power();
    while (isOp('*') || isOp('/')) { const op = toks[p++].v; l = { k: 'bin', op, l, r: power() }; }
    return l;
  }
  function power() {
    let l = unary();
    while (isOp('^')) { p++; l = { k: 'bin', op: '^', l, r: unary() }; }
    return l;
  }
  function unary() {
    if (isOp('-')) { p++; return { k: 'neg', e: unary() }; }
    if (isOp('+')) { p++; return unary(); }
    return postfix();
  }
  function postfix() {
    let e = primary();
    while (isOp('%')) { p++; e = { k: 'pct', e }; }
    return e;
  }
  function arrayLit() {
    const rows = [[]];
    for (;;) {
      let sign = 1;
      while (isOp('-') || isOp('+')) { if (toks[p].v === '-') sign = -sign; p++; }
      const t = toks[p++];
      if (!t) throw new SyntaxError('unterminated array');
      let v;
      if (t.k === 'num') v = sign * t.v;
      else if (t.k === 'str') v = t.v;
      else if (t.k === 'errlit') v = mkErr(t.v);
      else if (t.k === 'name' && /^(TRUE|FALSE)$/i.test(t.v)) v = t.v.toUpperCase() === 'TRUE';
      else throw new SyntaxError('bad array element');
      rows[rows.length - 1].push(v);
      if (isOp(',')) { p++; continue; }
      if (isOp(';')) { p++; rows.push([]); continue; }
      expect('}');
      return { k: 'array', v: rows };
    }
  }
  function primary() {
    const t = toks[p];
    if (!t) throw new SyntaxError('unexpected end');
    if (t.k === 'num') { p++; return { k: 'lit', v: t.v }; }
    if (t.k === 'str') { p++; return { k: 'lit', v: t.v }; }
    if (t.k === 'errlit') { p++; return { k: 'errlit', v: t.v }; }
    if (t.k === 'ref') {
      p++;
      if (isOp(':')) {
        p++;
        const t2 = toks[p++];
        if (!t2 || t2.k !== 'ref') throw new SyntaxError('bad range');
        return { k: 'range', a: t.v, b: t2.v };
      }
      return { k: 'ref', v: t.v };
    }
    if (t.k === 'name') {
      p++;
      if (isOp('(')) {
        p++;
        const args = [];
        if (isOp(')')) { p++; return { k: 'call', name: t.v.toUpperCase(), args }; }
        for (;;) {
          if (isOp(',') || isOp(')')) args.push({ k: 'missing' });
          else args.push(comparison());
          if (isOp(',')) { p++; continue; }
          expect(')');
          break;
        }
        return { k: 'call', name: t.v.toUpperCase(), args };
      }
      if (/^(TRUE|FALSE)$/i.test(t.v)) return { k: 'lit', v: t.v.toUpperCase() === 'TRUE' };
      return { k: 'errlit', v: '#NAME?' }; // undefined name
    }
    if (isOp('(')) { p++; const e = comparison(); expect(')'); return e; }
    if (isOp('{')) { p++; return arrayLit(); }
    throw new SyntaxError('unexpected token ' + t.v);
  }
  const ast = comparison();
  if (p !== toks.length) throw new SyntaxError('trailing input');
  return ast;
}

// ---------------------------------------------------------------- evaluator
function scalar(v) {
  while (Array.isArray(v)) v = v[0];
  return v === undefined ? null : v;
}
function toNum(v) {
  v = scalar(v);
  if (isErr(v)) return v;
  if (v === null) return 0;
  if (typeof v === 'number') return v;
  if (typeof v === 'boolean') return v ? 1 : 0;
  if (v instanceof Date) return C.dateToSerial1900(v);
  if (typeof v === 'string') {
    const s = v.trim();
    if (s !== '' && /^[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?$/.test(s)) return parseFloat(s);
    return mkErr('#VALUE!');
  }
  return mkErr('#VALUE!');
}
function toText(v) {
  v = scalar(v);
  if (isErr(v)) return v;
  if (v === null) return '';
  if (typeof v === 'boolean') return v ? 'TRUE' : 'FALSE';
  if (v instanceof Date) v = C.dateToSerial1900(v);
  if (typeof v === 'number') return String(parseFloat(v.toPrecision(15)));
  return String(v);
}
function finite(x) { return Number.isFinite(x) ? x : mkErr('#NUM!'); }
function typeRank(v) { return typeof v === 'number' ? 0 : typeof v === 'string' ? 1 : 2; }
function compare(a, b) {
  a = scalar(a); b = scalar(b);
  if (a instanceof Date) a = C.dateToSerial1900(a);
  if (b instanceof Date) b = C.dateToSerial1900(b);
  if (a === null) a = typeof b === 'string' ? '' : typeof b === 'boolean' ? false : 0;
  if (b === null) b = typeof a === 'string' ? '' : typeof a === 'boolean' ? false : 0;
  const ra = typeRank(a), rb = typeRank(b);
  if (ra !== rb) return ra < rb ? -1 : 1;
  if (ra === 1) { a = a.toUpperCase(); b = b.toUpperCase(); }
  if (ra === 2) { a = a ? 1 : 0; b = b ? 1 : 0; }
  return a < b ? -1 : a > b ? 1 : 0;
}

function lookup(name) {
  let o = F;
  for (const part of name.split('.')) {
    if (o === null || o === undefined || !Object.prototype.hasOwnProperty.call(o, part)) return null;
    o = o[part];
  }
  return typeof o === 'function' ? o : null;
}

function evaluate(node, cells) {
  switch (node.k) {
    case 'lit': return node.v;
    case 'errlit': return mkErr(node.v);
    case 'missing': return null;
    case 'array': return node.v.map((r) => r.slice());
    case 'ref': { const v = cells[node.v]; return v === undefined ? null : v; }
    case 'range': {
      const a = C.parseA1(node.a), b = C.parseA1(node.b);
      const r1 = Math.min(a.row, b.row), r2 = Math.max(a.row, b.row);
      const c1 = Math.min(a.col, b.col), c2 = Math.max(a.col, b.col);
      const out = [];
      for (let r = r1; r <= r2; r++) {
        const row = [];
        for (let c = c1; c <= c2; c++) { const v = cells[C.numToCol(c) + r]; row.push(v === undefined ? null : v); }
        out.push(row);
      }
      return out;
    }
    case 'neg': { const x = toNum(evaluate(node.e, cells)); return isErr(x) ? x : -x; }
    case 'pct': { const x = toNum(evaluate(node.e, cells)); return isErr(x) ? x : x / 100; }
    case 'bin': {
      const L = evaluate(node.l, cells), R = evaluate(node.r, cells);
      const ls = scalar(L), rs = scalar(R);
      if (isErr(ls)) return ls;
      if (isErr(rs)) return rs;
      if (node.op === '&') { const a = toText(ls), b = toText(rs); return isErr(a) ? a : isErr(b) ? b : a + b; }
      if (['=', '<>', '<', '>', '<=', '>='].includes(node.op)) {
        const c = compare(ls, rs);
        return { '=': c === 0, '<>': c !== 0, '<': c < 0, '>': c > 0, '<=': c <= 0, '>=': c >= 0 }[node.op];
      }
      const a = toNum(ls); if (isErr(a)) return a;
      const b = toNum(rs); if (isErr(b)) return b;
      switch (node.op) {
        case '+': return finite(a + b);
        case '-': return finite(a - b);
        case '*': return finite(a * b);
        case '/': return b === 0 ? mkErr('#DIV/0!') : finite(a / b);
        case '^': return a === 0 && b === 0 ? mkErr('#NUM!') : finite(Math.pow(a, b));
      }
      throw new Error('bad op ' + node.op);
    }
    case 'call': {
      const fn = lookup(node.name);
      if (!fn) return mkErr('#NAME?');
      const args = node.args.map((a) => evaluate(a, cells));
      return fn(...args);
    }
  }
  throw new Error('bad node ' + node.k);
}

function convertResult(v) {
  v = scalar(v);
  if (isErr(v)) {
    const code = String(v.message || '');
    return C.KNOWN_ERRORS.includes(code) ? C.err(code) : 'err:JS exception from formulajs: ' + code.slice(0, 200);
  }
  if (v instanceof Date) return C.num(C.dateToSerial1900(v));
  if (typeof v === 'number') return C.num(v);
  if (typeof v === 'string') return { t: 's', v };
  if (typeof v === 'boolean') return { t: 'b', v };
  if (v === null || v === undefined) return C.num(0);
  return 'err:unexpected value ' + String(v).slice(0, 100);
}

module.exports = function make(_config) {
  return {
    info() { return { impl: `@formulajs/formulajs ${VERSION} (functions called directly; harness mini-parser/operators)`, dialect: 'excel' }; },
    evalCase(c) {
      const cells = {};
      for (const [ref, v] of Object.entries(c.cells || {})) cells[ref.toUpperCase().replace(/\$/g, '')] = v;
      let ast;
      try { ast = parse(c.formula); } catch (e) {
        if (e instanceof SyntaxError) return 'err:harness parser: ' + e.message;
        throw e;
      }
      let v;
      try { v = evaluate(ast, cells); } catch (e) {
        // An exception thrown (not returned) by a formulajs function is a library failure.
        return 'err:formulajs threw: ' + String((e && e.message) || e).slice(0, 200);
      }
      return convertResult(v);
    },
  };
};
module.exports._parse = parse;
