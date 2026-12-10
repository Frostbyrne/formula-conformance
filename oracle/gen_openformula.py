#!/usr/bin/env python3
"""Extract formula/expected pairs from the OpenFormula test-case tables.

The published ODF 1.2 Part 2 OS and ODF 1.3 Part 4 OS no longer carry the
test-case tables; the last public text that does is the ODF 1.2 Part 2
editor's draft of 2010-11-18 (OASIS document id 40310, title "OASIS Open
Document Format for Office Applications (OpenDocument) Version 1.2 - Part 2:
Recalculated Formula (OpenFormula) Format").  We parse that ODT (content.xml)
and cite section numbers of the *published* ODF 1.2 Part 2 OS, mapped by
function name from the OS HTML.

The spec text itself is NOT stored in the repo: only formula, expected value,
section number and a short machine-made comment flag.

usage: gen_openformula.py <draft content.xml> <ODF 1.2 OS part2 html>
"""
import datetime as dt
import html as htmlmod
import json
import re
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, __import__("os").path.dirname(__file__))
from common import Writer, num, s, b, e, TOL_INT  # noqa: E402

NS_T = "urn:oasis:names:tc:opendocument:xmlns:text:1.0"
NS_TB = "urn:oasis:names:tc:opendocument:xmlns:table:1.0"
NS_O = "urn:oasis:names:tc:opendocument:xmlns:office:1.0"

DOC = ("OASIS ODF 1.2 Part 2 (OpenFormula) editor draft 2010-11-18, OASIS doc 40310 "
       "(https://www.oasis-open.org/committees/download.php/40310), test-case table")

# Chapter -> family (OS numbering).  6.16 (math) only for the listed functions.
CHAPTER_FAMILY = {"6.10": "date", "6.12": "financial", "6.17": "rounding",
                  "6.18": "stats", "6.20": "text"}
MATH_KEEP = {"ERF": "stats", "ERFC": "stats", "GAMMALN": "stats"}
# test cases in the text chapter that are really "conversion" (VALUE) live in 6.13/6.20
EXTRA = {"VALUE": "text", "N": None}

# Spec test values that are provably wrong and are CORRECTED (not merely contested): the expected value is
# replaced by an exact recomputation; tolerance and citation stay those of the spec row and the note records
# the printed spec value.  Keyed by (function, spec formula); the printed value is asserted so a change in the
# parsed source fails loudly.  Corrected in v1.3.1 (found while triaging Univer, v1.3.0).
def _binom_range_8_02_3_7():
    from fractions import Fraction
    from math import comb
    p = Fraction(1, 5)
    return float(sum(comb(8, k) * p ** k * (1 - p) ** (8 - k) for k in range(3, 8)))   # 79328/390625


def _gamma_pdf_9_4_3():
    import mpmath as mp
    with mp.workdps(50):
        x, a, sc = mp.mpf(9), mp.mpf(4), mp.mpf(3)
        return float(x ** (a - 1) * mp.exp(-x / sc) / (sc ** a * mp.gamma(a)))     # 9^3 e^-3 / (3^4 3!)


ERRATA = {
    ("BINOM.DIST.RANGE", "=BINOM.DIST.RANGE(8;0.2;3;7)"): (
        0.20307698, _binom_range_8_02_3_7,
        "v1.3.1 oracle correction: spec prints 0.20307698 (transposed digits); exact sum_{k=3..7} C(8,k) 0.2^k 0.8^(8-k) "
        "= 79328/390625 = 0.20307968"),
    ("GAMMADIST", "=GAMMADIST(9;4;3;FALSE())"): (
        0.390661, _gamma_pdf_9_4_3,
        "v1.3.1 oracle correction: spec prints 0.390661, which is not the density; with cumulative FALSE the value is "
        "9^3 e^-3 / (3^4 3!) = 0.07468060255179591 (mpmath, 50 digits)"),
}


EPOCH = dt.date(1899, 12, 30)


def walk(el, out, skip):
    tag = el.tag
    if tag in skip:
        return
    if tag == f"{{{NS_T}}}h":
        out.append(("h", int(el.get(f"{{{NS_T}}}outline-level", "0")), text_of(el)))
        return
    if tag == f"{{{NS_T}}}p":
        out.append(("p", text_of(el)))
        # paragraphs may contain frames with tables -- rare; ignore
        return
    if tag == f"{{{NS_TB}}}table":
        rows = []
        for r in el.iter(f"{{{NS_TB}}}table-row"):
            cells = []
            for c in r:
                if c.tag == f"{{{NS_TB}}}table-cell":
                    rep = int(c.get(f"{{{NS_TB}}}number-columns-repeated", "1"))
                    txt = " ".join(text_of(p) for p in c if p.tag in (f"{{{NS_T}}}p", f"{{{NS_T}}}h"))
                    cells.extend([txt] * min(rep, 20))
                elif c.tag == f"{{{NS_TB}}}covered-table-cell":
                    cells.append("")
            rows.append(cells)
        out.append(("table", rows))
        return
    for c in el:
        walk(c, out, skip)


def text_of(el):
    parts = []

    def rec(x):
        t = x.tag
        if t == f"{{{NS_T}}}s":
            parts.append(" " * int(x.get(f"{{{NS_T}}}c", "1")))
        elif t == f"{{{NS_T}}}tab":
            parts.append("\t")
        elif t == f"{{{NS_T}}}line-break":
            parts.append("\n")
        elif t in (f"{{{NS_T}}}note", f"{{{NS_T}}}deletion"):
            pass
        else:
            if x.text:
                parts.append(x.text)
            for c in x:
                rec(c)
                if c.tail:
                    parts.append(c.tail)
            return
        if x.tail is not None and False:
            pass

    if el.text:
        parts.append(el.text)
    for c in el:
        rec(c)
        if c.tail:
            parts.append(c.tail)
    return "".join(parts).strip()


def os_sections(path):
    s_ = open(path, encoding="utf-8").read()
    hs = re.findall(r"<h(\d)[^>]*>(.*?)</h\1>", s_, re.S)
    m = {}
    for lvl, t in hs:
        t = re.sub(r"\s+", " ", htmlmod.unescape(re.sub("<[^>]+>", "", t))).strip()
        mm = re.match(r"^(6\.\d+\.\d+)\s*(.+)$", t)
        if mm:
            m.setdefault(mm.group(2).strip(), mm.group(1))
    return m


# ---------------------------------------------------------------- data set
def parse_datasets(events):
    """Parse the 'Test Case Data Set' grids (header row ' |B|C|..', then rows
    '<rownum>|v|v..').  Returns {A1ref: value|('err',code)|('formula',txt)}."""
    cells = {}
    start = None
    for i, ev in enumerate(events):
        if ev[0] == "h" and ev[2].strip() == "Test Case Data Set":
            start = i
    if start is None:
        raise SystemExit("data set not found")
    for ev in events[start:start + 80]:
        if ev[0] != "table":
            continue
        rows = ev[1]
        hdr = rows[0]
        cols = [h.strip() for h in hdr[1:]]
        for r in rows[1:]:
            if not r or not r[0].strip().isdigit():
                continue
            rn = int(r[0])
            for col, v in zip(cols, r[1:]):
                if col and v.strip() != "":
                    cells[f"{col}{rn}"] = v.strip()
    return cells


def date_serial(d):
    return (d - EPOCH).days


def resolve_cells(raw):
    out = {}
    pending = dict(raw)
    for _ in range(6):
        for ref, v in list(pending.items()):
            val = conv_cell(v, out)
            if val is not None:
                out[ref] = val
                del pending[ref]
    return out, pending


def conv_cell(v, done):
    v = v.replace("“", '"').replace("”", '"')
    if re.fullmatch(r'="(.*)"', v):
        return ("s", re.fullmatch(r'="(.*)"', v).group(1))
    if v == "=1=1":
        return ("b", True)
    if v == "=1=0":
        return ("b", False)
    if v == "=1/0":
        return ("e", "#DIV/0!")
    m = re.fullmatch(r"=\s*(-?\d+(?:\.\d+)?)", v)
    if m:
        return ("n", float(m.group(1)))
    m = re.fullmatch(r"=\s*\[\.([A-Z]+\d+)\]\*2", v)
    if m:
        src = done.get(m.group(1))
        return ("n", src[1] * 2) if src else None
    m = re.fullmatch(r"=\s*([A-Z]+\d+)", v)
    if m:
        return done.get(m.group(1), None)
    if re.fullmatch(r"-?\d+(\.\d+)?", v):
        return ("n", float(v))
    m = re.fullmatch(r"(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d):(\d\d)", v)
    if m:
        y, mo, d, H, M, S = map(int, m.groups())
        return ("n", date_serial(dt.date(y, mo, d)) + (H * 3600 + M * 60 + S) / 86400)
    m = re.fullmatch(r"(\d{4})-(\d\d)-(\d\d)", v)
    if m:
        return ("n", float(date_serial(dt.date(*map(int, m.groups())))))
    m = re.fullmatch(r"(\d\d):(\d\d):(\d\d)", v)
    if m:
        H, M, S = map(int, m.groups())
        return ("n", (H * 3600 + M * 60 + S) / 86400)
    m = re.fullmatch(r"(\d{1,2}) ([A-Z][a-z]{2}) (\d{4})", v)
    if m:
        d = dt.datetime.strptime(v, "%d %b %Y").date()
        return ("n", float(date_serial(d)))
    if v.startswith("="):
        return None
    return ("s", v)


# ---------------------------------------------------------------- formulas
REF_RE = re.compile(r"\[(\$?[A-Za-z0-9_]*)\.(\$?[A-Z]{1,3}\$?\d+)(?::\.?(\$?[A-Z]{1,3}\$?\d+))?\]")


def of_to_excel(f):
    """OpenFormula syntax -> Excel A1 syntax.  Returns (formula, refs) or
    (None, reason)."""
    out = []
    refs = []
    i = 0
    depth_arr = 0
    # OpenFormula never uses ',' as a separator, so digit,digit outside strings is a decimal-comma typo
    # (only when the row also uses ';' -- some rows use ',' as the separator instead, a known erratum)
    f = re.sub(r'(?<=\d),(?=\d)', '.', f) if ('"' not in f and ";" in f) else f
    while i < len(f):
        c = f[i]
        if c == '"':
            j = i + 1
            while j < len(f):
                if f[j] == '"':
                    if j + 1 < len(f) and f[j + 1] == '"':
                        j += 2
                        continue
                    break
                j += 1
            out.append(f[i:j + 1])
            i = j + 1
            continue
        if c == "[":
            m = REF_RE.match(f, i)
            if not m:
                return None, "unparsed reference"
            if m.group(1):
                return None, "sheet-qualified reference"
            a = m.group(2).replace("$", "")
            bb = (m.group(3) or "").replace("$", "")
            refs.append((a, bb))
            out.append(a + (":" + bb if bb else ""))
            i = m.end()
            continue
        if c == "{":
            depth_arr += 1
        elif c == "}":
            depth_arr -= 1
        if c == ";":
            out.append(",")
        elif c == "|" and depth_arr:
            out.append(";")
        elif c == "~":
            return None, "reference concatenation operator"
        elif c == "!" and not depth_arr:
            return None, "reference intersection operator"
        else:
            out.append(c)
        i += 1
    return "".join(out), refs


def expand(a, bb):
    def split(r):
        m = re.fullmatch(r"([A-Z]+)(\d+)", r)
        return m.group(1), int(m.group(2))

    def colnum(c):
        n = 0
        for ch in c:
            n = n * 26 + ord(ch) - 64
        return n

    def colname(n):
        s_ = ""
        while n:
            n, r = divmod(n - 1, 26)
            s_ = chr(65 + r) + s_
        return s_
    ca, ra = split(a)
    if not bb:
        return [a]
    cb, rb = split(bb)
    return [f"{colname(c)}{r}" for c in range(colnum(ca), colnum(cb) + 1) for r in range(ra, rb + 1)]


NUM_RE = re.compile(r"^(-?\d+(?:[.,]\d+)?(?:[Ee][+-]?\d+)?)\s*(%)?\s*(?:(±\s*ε|\+/-\s*ε|±\s*$)|±\s*([0-9.eE+-]+))?$")
ERRMAP = {"#N/A": "#N/A", "#NUM!": "#NUM!", "#VALUE!": "#VALUE!", "#DIV/0!": "#DIV/0!",
          "#NAME?": "#NAME?", "#REF!": "#REF!"}


def parse_result(r):
    """-> (expected, tolinfo, flags, err).  tolinfo: dict(kind, decimals, abs)"""
    r = r.strip().replace("\u2212", "-").replace("\u00a0", " ")
    r = r.replace("\u201c", '"').replace("\u201d", '"')
    r = re.sub(r"\s+", " ", r)
    flags = []
    m = NUM_RE.match(r)
    if m:
        txt = m.group(1)
        if "," in txt:
            flags.append("decimal comma in spec result (typo-level erratum; read as '.')")
            txt = txt.replace(",", ".")
        v = float(txt)
        dec = len(txt.split(".")[1]) if "." in txt else 0
        if m.group(2):
            v /= 100.0
            dec += 2
        info = {"eps": bool(m.group(3)), "decimals": dec, "abs": None}
        if m.group(4):
            info["abs"] = float(m.group(4))
        return num(v), info, flags, None
    if r in ("True", "TRUE", "True()", "TRUE()", "Ture"):
        if r == "Ture":
            flags.append("spec typo 'Ture' read as TRUE")
        return b(True), None, flags, None
    if r in ("False", "FALSE", "False()", "FALSE()"):
        return b(False), None, flags, None
    if re.fullmatch(r'"(.*)"', r, re.S):
        return s(re.fullmatch(r'"(.*)"', r, re.S).group(1).replace('""', '"')), None, flags, None
    if r == "NA":
        return e("#N/A"), None, flags, None
    if r.lower().startswith("error"):
        code = None
        for k in ERRMAP:
            if k in r:
                code = k
        return e(code or "Error"), None, flags, None
    if r in ERRMAP:
        return e(r), None, flags, None
    return None, None, flags, f"unparsed result {r!r}"


# XIRR/XNPV rows whose data is given in prose ("Suppose B1:B4 contains ...").
# Encoded by hand from the same table rows (values only).
SUPPOSE = {
    ("B1:B4", "C1:C4"): ([-20000, 4000, 12000, 8000], [(2000, 1, 1), (2000, 6, 1), (2000, 12, 30), (2001, 3, 1)]),
    ("B1:B2", "C1:C2"): ([-20000, 25000], [(2000, 1, 1), (2001, 1, 1)]),
    ("B1:B3", "C1:C3"): ([-10000, 4000, 12000], [(2000, 1, 1), (2002, 6, 1), (2004, 1, 1)]),
}


def suppose_cells(formula_of):
    for (vr, dr), (vals, dates) in SUPPOSE.items():
        if vr in formula_of and dr in formula_of:
            cells = {}
            for k, v in enumerate(vals):
                cells[f"B{k+1}"] = float(v)
            for k, d in enumerate(dates):
                cells[f"C{k+1}"] = float(date_serial(dt.date(*d)))
            return cells
    return None


_R = r"\$?[A-Z]{1,3}\$?\d{1,5}"
BARE_RANGE = re.compile(r"(?<![A-Za-z0-9_.\]$])(" + _R + r")(?::(" + _R + r"))?(?![A-Za-z0-9_(])")


def merge_duplicates(w):
    """Identical (formula, cells) rows: identical expectations are deduplicated;
    conflicting ones become one contested case with the others as `alt`."""
    groups = {}
    order = []
    for r in w.rows:
        k = r["formula"] + "\0" + json.dumps(r["cells"], sort_keys=True)
        if k not in groups:
            groups[k] = []
            order.append(k)
        groups[k].append(r)
    out = []
    merged = 0
    for k in order:
        rs = groups[k]
        first = rs[0]
        distinct = []
        for r in rs:
            if all(r["expected"] != d["expected"] for d in distinct):
                distinct.append(r)
        if len(rs) > 1:
            merged += 1
        if len(distinct) > 1:
            first["contested"] = ("the spec lists %d different results for this identical formula "
                                  "(locale-dependent alternatives or an erratum); any listed value is accepted as a match" % len(distinct))
            first["alt"] = [{"basis": "openformula-alt", "expected": d["expected"], "why": "another result listed in the spec"}
                            for d in distinct[1:]]
        out.append(first)
    w.rows = out
    for i, r in enumerate(w.rows):
        r["id"] = "of.%s.%04d" % (r["family"], i + 1)
    return merged


def main():
    content, oshtml = sys.argv[1], sys.argv[2]
    root = ET.parse(content).getroot()
    body = root.find(f".//{{{NS_O}}}text")
    events = []
    walk(body, events, {f"{{{NS_T}}}tracked-changes"})
    secmap = os_sections(oshtml)
    data_raw = parse_datasets(events)
    data, unresolved = resolve_cells(data_raw)

    w = Writer("openformula.jsonl", "of")
    skipped = {}
    cur_fn = None
    want_table = False
    seen_tables = 0
    errata_applied = []
    for ev in events:
        if ev[0] == "h":
            if ev[1] == 3:
                cur_fn = ev[2].strip()
            elif ev[1] < 3:
                cur_fn = None
            want_table = False
        elif ev[0] == "p":
            if ev[1].startswith("Test Cases"):
                want_table = True
        elif ev[0] == "table" and want_table:
            want_table = False
            seen_tables += 1
            if not cur_fn:
                continue
            sec = secmap.get(cur_fn)
            fam = None
            if sec:
                fam = CHAPTER_FAMILY.get(".".join(sec.split(".")[:2]))
                if sec.startswith("6.16."):
                    fam = MATH_KEEP.get(cur_fn)
            if fam is None:
                continue
            rows = ev[1]
            for r in rows[1:]:
                if len(r) < 2:
                    continue
                formula_of, res = r[0].strip(), r[1].strip()
                comment = r[2].strip() if len(r) > 2 else ""
                formula_of = formula_of.replace("“", '"').replace("”", '"')
                if not formula_of.startswith("="):
                    skipped["no formula"] = skipped.get("no formula", 0) + 1
                    continue
                exp, tinfo, flags, err = parse_result(res)
                if err:
                    skipped["unparsed result"] = skipped.get("unparsed result", 0) + 1
                    continue
                if "uppose" in comment:
                    fx, refs = of_to_excel(formula_of)
                    sup = suppose_cells(formula_of)
                    if fx is None or sup is None:
                        skipped["prose data"] = skipped.get("prose data", 0) + 1
                        continue
                    refs = []
                    flags.append("cell data given in prose in the spec row; encoded by hand")
                else:
                    sup = None
                    fx, refs = of_to_excel(formula_of)
                    if fx is None:
                        skipped[refs] = skipped.get(refs, 0) + 1
                        continue
                    if '"' not in formula_of and re.search(r"\d,\d", formula_of):
                        flags.append("decimal comma inside the spec formula read as '.'" if ";" in formula_of
                                     else "spec row uses ',' instead of ';' as the argument separator (erratum); read as separator")
                    nostr = re.sub(r'"[^"]*"', '""', fx)
                    for m in BARE_RANGE.finditer(nostr):
                        refs.append((m.group(1).replace("$", ""), (m.group(2) or "").replace("$", "")))
                cells = dict(sup or {})
                bad = None
                for a, bb in refs:
                    for c in expand(a, bb):
                        v = data.get(c)
                        if c in unresolved:
                            bad = "unresolved data cell"
                        elif v is None:
                            continue
                        elif v[0] == "e":
                            bad = "error-valued data cell (not expressible in harness protocol)"
                        else:
                            cells[c] = v[1]
                if bad:
                    skipped[bad] = skipped.get(bad, 0) + 1
                    continue
                if re.search(r"\b(FOUR|TESTDB|ΔΩ)\b", formula_of):
                    skipped["named expression"] = skipped.get("named expression", 0) + 1
                    continue
                tol = {"rel": 0.0, "abs": 0.0}
                notes = list(flags)
                if exp["t"] == "n":
                    tol = {"rel": 1e-12, "abs": 0.0}
                    if tinfo["abs"] is not None:
                        tol = {"rel": 0.0, "abs": tinfo["abs"]}
                        notes.append("explicit tolerance in spec")
                    elif tinfo["eps"] or tinfo["decimals"] >= 4:
                        unit = 10 ** (-tinfo["decimals"]) * 1.000001
                        tol = {"rel": 1e-7 if tinfo["eps"] else 0.0, "abs": unit}
                        notes.append("spec value printed to %d decimals%s; tolerance = one unit in the last printed digit "
                                     "(spec values are sometimes truncated, not rounded)%s"
                                     % (tinfo["decimals"], " with ±ε" if tinfo["eps"] else "",
                                        " or 1e-7 rel" if tinfo["eps"] else ""))
                if exp["t"] == "e" and exp["v"] == "Error":
                    notes.append("spec requires *an* Error; any error type passes")
                fix = ERRATA.get((cur_fn, formula_of))
                if fix:
                    printed, recompute, why = fix
                    assert exp == {"t": "n", "v": printed}, (cur_fn, formula_of, exp)
                    exp = num(recompute())
                    notes.append(why)
                    errata_applied.append(formula_of)
                note = "; ".join(notes) or None
                row = w.add(fam, cur_fn, fx, exp, basis="openformula",
                            citation=f"ODF 1.2 Part 2 §{sec} {cur_fn} (OS numbering); values from {DOC}",
                            tol=tol, cells=cells, note=note)
                row["formula_of"] = formula_of
    assert sorted(errata_applied) == sorted(f for _, f in ERRATA), ("errata not applied", errata_applied)
    merged = merge_duplicates(w)
    n = w.save()
    print(json.dumps({"written": n, "duplicate_groups_merged": merged, "tables_seen": seen_tables, "skipped": skipped,
                      "unresolved_data": sorted(unresolved)}, indent=1))


if __name__ == "__main__":
    main()
