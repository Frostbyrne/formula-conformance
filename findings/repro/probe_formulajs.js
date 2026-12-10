// Direct @formulajs/formulajs calls (public API, no parser). TZ=UTC recommended.
const F = require(require.resolve('@formulajs/formulajs', { paths: [process.env.MODDIR || process.cwd()] }));
const show = (label, fn) => { let v; try { v = fn(); } catch (e) { v = 'THROWS ' + e.constructor.name + ': ' + e.message; }
  console.log(label, '=>', v instanceof Error ? 'ERR ' + v.message : (v instanceof Date ? 'Date ' + v.toISOString() : JSON.stringify(v))); };
const cases = [
  ['NORMSDIST(-0.5)  [Excel 0.3085375387]', () => F.NORMSDIST(-0.5)],
  ['CHIDIST(0.5,1)   [Excel 0.4795001222]', () => F.CHIDIST(0.5, 1)],
  ['CHIINV(0.93,1)   [Excel 0.0077167155]', () => F.CHIINV(0.93, 1)],
  ['TINV(0.546449,60) [Excel 0.6065330758]', () => F.TINV(0.546449, 60)],
  ['LOGNORMDIST(1,1,4) [Excel 0.4012936743]', () => F.LOGNORMDIST(1, 1, 4)],
  ['T.DIST(1.959999998,60,TRUE) [0.9726775350]', () => F.T.DIST(1.959999998, 60, true)],
  ['WEEKNUM(40977,11) (2012-03-09) [11]', () => F.WEEKNUM(40977, 11)],
  ['SUBSTITUTE("aaa","a","b",2) ["aba"]', () => F.SUBSTITUTE('aaa', 'a', 'b', 2)],
  ['VALUE(".5") [0.5]', () => F.VALUE('.5')],
  ['TEXT(42,"000000") ["000042"]', () => F.TEXT(42, '000000')],
  ['DATE(108,1,2) [39449]', () => F.DATE(108, 1, 2)],
  ['MID("abc",1,0) [""]', () => F.MID('abc', 1, 0)],
  ['UNICHAR(128512) ["\\u{1F600}"]', () => F.UNICHAR(128512)],
  ['NETWORKDAYS(45322,45292) (2024-01-31,2024-01-01) [-23]', () => F.NETWORKDAYS(45322, 45292)],
  ['PROPER("HELLO.THERE") ["Hello.There"]', () => F.PROPER('HELLO.THERE')],
  ['HYPGEOMDIST(4,3,3,6) [#NUM!]', () => F.HYPGEOMDIST(4, 3, 3, 6)],
  ['PERMUT(-4,2) [#NUM!]', () => F.PERMUT(-4, 2)],
  ['REPT("X",2.9) ["XX"]', () => F.REPT('X', 2.9)],
  ['MIRR([100,200,-50,300,-200],0.05,0.06) [0.342823388]', () => F.MIRR([100, 200, -50, 300, -200], 0.05, 0.06)],
  ['YEARFRAC(45322,45351,4) (2024-01-31..02-29) [0.0805555556]', () => F.YEARFRAC(45322, 45351, 4)],
  ['TBILLPRICE(35065,35096,0.05) (1996-01-01..02-01) [99.56944444]', () => F.TBILLPRICE(35065, 35096, 0.05)],
  ['NORM.S.INV(1e-20) [-9.262340089798]', () => F.NORM.S.INV(1e-20)],
  ['ERF(1e-300) [1.128379167e-300]', () => F.ERF(1e-300)],
  ['XIRR([-1000,1],[43831,47484]) [-0.498528365]', () => F.XIRR([-1000, 1], [43831, 47484])],
  ['FIND("a","abc",0) [#VALUE!]', () => F.FIND('a', 'abc', 0)],
];
for (const [l, fn] of cases) show(l, fn);
