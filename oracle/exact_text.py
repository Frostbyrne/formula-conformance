"""Exact references for text / Unicode functions.

'Character' = Unicode code point (ODF 1.2 Part 2 §6.20: UNICODE returns the
code point of the first character; LEN counts characters, not bytes).
Rows where engines that count UTF-16 code units or grapheme clusters would
legitimately differ are flagged contested, with the alternatives in `alt`.
Case mapping = Unicode default full case mapping (ODF §6.20.27/§6.20.14 cite
Unicode §3.13 Default Case Algorithms), taken from Python's str.upper/lower
(Unicode %s).
"""
import unicodedata

from common import num, s, b, e

ANY_ERR = e("Error")
UV = unicodedata.unidata_version
CP = "unit of 'character' (code point vs UTF-16 code unit vs grapheme cluster) is not pinned down by ODF §6.20; Excel-family engines count UTF-16 code units"


def utf16(t):
    return t.encode("utf-16-le")


def u16len(t):
    return len(utf16(t)) // 2


def u16slice(t, start, n):
    """MID on UTF-16 code units (start 1-based); lone surrogates decoded with surrogatepass."""
    u = utf16(t)[(start - 1) * 2:(start - 1 + n) * 2]
    return u.decode("utf-16-le", errors="surrogatepass")


def q(t):
    """Excel/ODF string literal."""
    return '"' + t.replace('"', '""') + '"'


def gen(w):
    fam = "text"

    def add(fn, sec, formula, exp, note=None, contested=None, alt=None, cells=None, method=None):
        w.add(fam, fn, formula, exp, basis="exact",
              citation="ODF 1.2 Part 2 §%s; Unicode %s character database via Python %s" % (sec, UV, __import__("sys").version.split()[0]),
              note=note, contested=contested, alt=alt, cells=cells, method=method or "Python str (code points)")

    GRIN = "\U0001F600"
    FAMILY = "\U0001F468‍\U0001F469‍\U0001F467"
    EACUTE = "é"
    strings = [("abc", False), ("", False), ("café", False), ("café", True), (GRIN, True), ("a" + GRIN + "b", True),
               (FAMILY, True), ("\U0001D11E", True), ("中文", False), ("\U00020000x", True)]
    for t, cont in strings:
        n = len(t)
        alt = []
        if u16len(t) != n:
            alt.append({"basis": "utf16", "expected": num(u16len(t)), "why": "UTF-16 code units"})
        cont_ = CP if (cont and alt) or (cont and t != unicodedata.normalize("NFC", t)) else None
        if t == "café":
            cont_ = "normalization-sensitive (ODF §6.20.13 says results may be normalization-sensitive); NFC form has 4 characters"
            alt.append({"basis": "nfc", "expected": num(4), "why": "NFC-normalised length"})
        add("LEN", "6.20.13", f"=LEN({q(t)})", num(n), contested=cont_, alt=alt or None)
    # MID / LEFT / RIGHT on astral chars and combining marks
    mids = [("a" + GRIN + "b", 2, 1), ("a" + GRIN + "b", 3, 1), (GRIN + GRIN, 2, 1), ("café!", 4, 2), ("abcdef", 3, 2),
            ("abc", 5, 2), ("abc", 1, 0), ("\U0001D11E\U0001D11F", 1, 1)]
    for t, st_, n in mids:
        v = t[st_ - 1:st_ - 1 + n]
        u = u16slice(t, st_, n)
        alt = [{"basis": "utf16", "expected": s(u), "why": "UTF-16 code units (may split a surrogate pair)"}] if u != v else None
        add("MID", "6.20.15", f"=MID({q(t)},{st_},{n})", s(v), contested=CP if alt else None, alt=alt)
    add("MID", "6.20.15", '=MID("abc",0,1)', ANY_ERR, note="Start < 1 violates the ODF constraint (ODF: Error)")
    for t, n in [(GRIN + "x", 1), ("x" + GRIN, 2), ("abc", 2), ("abc", 10), ("abc", 0), (EACUTE + "x", 1)]:
        v = t[:n]
        u = u16slice(t, 1, n)
        alt = [{"basis": "utf16", "expected": s(u), "why": "UTF-16 code units"}] if u != v else None
        con = CP if alt else None
        if t.startswith(EACUTE):
            con = "LEFT(...,1) splits a grapheme cluster (e + U+0301); code-point semantics return 'e'"
            alt = [{"basis": "grapheme", "expected": s(EACUTE), "why": "grapheme cluster"}]
        add("LEFT", "6.20.12", f"=LEFT({q(t)},{n})", s(v), contested=con, alt=alt)
    for t, n in [("x" + GRIN, 1), ("abc", 2)]:
        v = t[-n:]
        add("RIGHT", "6.20.19", f"=RIGHT({q(t)},{n})", s(v), contested=CP if len(t) != u16len(t) else None,
            alt=[{"basis": "utf16", "expected": s(utf16(t)[-2 * n:].decode("utf-16-le", errors="surrogatepass")), "why": "UTF-16"}] if len(t) != u16len(t) else None)
    # UPPER / LOWER: Unicode default full case mapping
    for t in ["abc", "straße", "ß", "i", "ı", "ﬁ", "ασ", "café", "ǆ", "ẞ",
              "ŉ"]:
        v = t.upper()
        con = None
        alt = None
        simple = "".join(unicodedata.normalize("NFC", c.upper()) if len(c.upper()) == 1 else c for c in t)
        if simple != v:
            con = "full vs simple case mapping: ODF cites Unicode Default Case Algorithms (full mapping); many engines apply simple 1:1 mapping"
            alt = [{"basis": "simple-case-mapping", "expected": s(simple), "why": "Unicode simple (1:1) mapping"}]
        add("UPPER", "6.20.27", f"=UPPER({q(t)})", s(v), contested=con, alt=alt, method="Python str.upper (full mapping)")
    for t in ["ABC", "STRASSE", "İ", "I", "Σ", "ΑΣ", "ΑΣ Β", "CAFÉ", "ẞ", "Ǆ"]:
        v = t.lower()
        con = None
        alt = None
        simple = "".join(c.lower() if len(c.lower()) == 1 else c for c in t)
        if t in ("ΑΣ", "ΑΣ Β"):
            simple = t.replace("Σ", "σ").replace("Α", "α").replace("Β", "β")
        if simple != v:
            con = ("full/contextual case mapping (final sigma, U+0130 -> i + U+0307): ODF cites Unicode Default Case Algorithms; "
                   "engines using simple mapping differ")
            alt = [{"basis": "simple-case-mapping", "expected": s(simple), "why": "Unicode simple mapping, no Final_Sigma context"}]
        if t == "Σ":
            # Unicode Final_Sigma needs a preceding cased letter, so an isolated sigma stays U+03C3
            alt = [{"basis": "excel-reported", "expected": s("ς"),
                    "why": "Excel 365 result reported by a user (github.com/Frostbyrne/formula-conformance/issues/1); not documented by Microsoft"}]
        add("LOWER", "6.20.14", f"=LOWER({q(t)})", s(v), contested=con, alt=alt, method="Python str.lower (full mapping, Final_Sigma)")
    # FIND (case-sensitive, no wildcards) / SEARCH (case-insensitive)
    finds = [("b", "abc", None, 2), ("B", "abc", None, None), ("?", "a?b", None, 2), ("*", "a*b", None, 2), ("b*", "ab*c", None, 2),
             ("c", "abcabc", 4, 6), ("", "abc", None, 1), ("", "abc", 3, 3), (GRIN, "a" + GRIN + "b", None, 2), ("b", "a" + GRIN + "b", None, 3),
             ("x", "abc", None, None), ("a", "abc", 0, None), ("é", "café", None, None)]
    for sub, t, st_, res in finds:
        f = f"=FIND({q(sub)},{q(t)}{',' + str(st_) if st_ is not None else ''})"
        exp = num(res) if res is not None else ANY_ERR
        alt = None
        con = None
        if res is not None and u16len(t) != len(t):
            pos16 = u16len(t[:res - 1]) + 1
            if pos16 != res:
                con = CP
                alt = [{"basis": "utf16", "expected": num(pos16), "why": "UTF-16 code-unit position"}]
        if sub == "é":
            con = "normalization-sensitive: precomposed é is not found in decomposed e+U+0301 without normalization"
            alt = [{"basis": "nfc", "expected": num(4), "why": "after NFC normalization"}]
        add("FIND", "6.20.9", f, exp, contested=con, alt=alt)
    for sub, t, st_, res in [("B", "abc", None, 2), ("e", "Statements", 6, 7), ("margin", "Profit Margin", None, 8),
                             ("ß", "STRASSE", None, None), ("x", "abc", None, None)]:
        f = f"=SEARCH({q(sub)},{q(t)}{',' + str(st_) if st_ is not None else ''})"
        con = None
        if sub == "ß":
            con = "case-insensitive match of ß vs SS depends on full case folding; unspecified"
        add("SEARCH", "6.20.20", f, num(res) if res else ANY_ERR, contested=con)
    wild = "wildcard semantics depend on the host property HOST-USE-WILDCARDS / HOST-USE-REGULAR-EXPRESSIONS (ODF §6.20.20, §3.4); value assumes wildcards on, as Excel documents"
    for sub, t, res in [("m?r", "Profit Margin", 8), ("p*t", "Profit Margin", 1), ("~?", "a?b", 2), ("~*", "a*b", 2), ("?", "abc", 1),
                        ("b?d", "abcd", 2), ("a*d", "xxabcd", 3)]:
        add("SEARCH", "6.20.20", f"=SEARCH({q(sub)},{q(t)})", num(res), contested=wild)
    # SUBSTITUTE
    for t, o, n, which, v in [("aaa", "a", "b", 2, "aba"), ("aaa", "a", "b", None, "bbb"), ("abc", "", "x", None, "abc"),
                              (GRIN + GRIN, GRIN, "x", None, "xx"), ("abab", "ab", "c", 3, "abab"), ("a.b.c", ".", "", None, "abc"),
                              ("Hello", "l", "L", 1, "HeLlo"), ("aaaa", "aa", "b", None, "bb")]:
        f = f"=SUBSTITUTE({q(t)},{q(o)},{q(n)}{',' + str(which) if which else ''})"
        add("SUBSTITUTE", "6.20.21", f, s(v))
    add("SUBSTITUTE", "6.20.21", '=SUBSTITUTE("abc","b","x",0)', ANY_ERR, note="Which < 1 -> Error (ODF §6.20.21)")
    # CODE / CHAR / UNICODE / UNICHAR
    for t, v in [("A", 65), ("abc", 97), (" ", 32), ("~", 126)]:
        add("CODE", "6.20.5", f"=CODE({q(t)})", num(v))
    add("CODE", "6.20.5", '=CODE("")', ANY_ERR)
    for n_, v in [(65, "A"), (32, " "), (126, "~"), (48, "0")]:
        add("CHAR", "6.20.3", f"=CHAR({n_})", s(v))
    add("CHAR", "6.20.3", "=CHAR(256)", ANY_ERR, note="ODF: evaluators should return an Error if N > 255")
    add("CHAR", "6.20.3", "=CHAR(0)", ANY_ERR, contested="N=0 is outside 1..255; ODF only says 'may evaluate' 1..255")
    for n_ in [200, 128, 255]:
        add("CODE", "6.20.5", f"=CODE(CHAR({n_}))", num(n_), note="ODF: evaluators should implement CODE(CHAR(N)) = N for 1 <= N <= 255")
    for t in ["A", GRIN, EACUTE, "é", "\U0010FFFD", "中", "﻿"]:
        add("UNICODE", "6.20.26", f"=UNICODE({q(t)})", num(ord(t[0])), method="ord(first code point)",
            contested=CP if ord(t[0]) > 0xFFFF else None,
            alt=[{"basis": "utf16", "expected": num(ord(utf16(t)[:2].decode('utf-16-le', 'surrogatepass'))), "why": "first UTF-16 code unit (high surrogate)"}] if ord(t[0]) > 0xFFFF else None)
    add("UNICODE", "6.20.26", '=UNICODE("")', ANY_ERR, note="ODF constraint Length(T) > 0")
    for n_ in [65, 66, 233, 0x4e2d, 0x1F600, 0x10FFFD, 0x20000]:
        add("UNICHAR", "6.20.25", f"=UNICHAR({n_})", s(chr(n_)))
    add("UNICHAR", "6.20.25", "=UNICHAR(1114112)", ANY_ERR, note="above U+10FFFF")
    add("UNICHAR", "6.20.25", "=UNICODE(UNICHAR(128512))", num(128512), note="round trip required by ODF §6.20.25 for Graphic code points")
    # TEXT basic formats (en-US); format-code semantics are implementation-defined in ODF -> cite Excel number-format conventions
    tx = [("1234.567", "0.00", "1234.57"), ("1234.567", "#,##0.00", "1,234.57"), ("0.285", "0.0%", "28.5%"), ("-5", "0", "-5"),
          ("0.5", "0%", "50%"), ("1234.5", "#,##0", "1,235"), ("3.14159", "0.000", "3.142"), ("42", "000000", "000042"),
          ("1E+20", "0", "100000000000000000000"), ("2.675", "0.00", "2.67"), ("1.005", "0.00", "1.00")]
    for x, fmt, v in tx:
        con = None
        alt = None
        if x in ("2.675", "1.005"):
            con = "binary-vs-decimal: the double for %s lies below the decimal tie; decimal-display rounding gives the other answer" % x
            alt = [{"basis": "decimal", "expected": s({"2.675": "2.68", "1.005": "1.01"}[x]), "why": "rounding the decimal literal"}]
        if x == "1E+20":
            con = "digits beyond the 15th: Excel displays 100000000000000000000 too, but engines printing 17 significant digits agree; recorded for completeness"
            con = None
        add("TEXT", "6.20.23", f"=TEXT({x},{q(fmt)})", s(v), contested=con, alt=alt,
            note="format-code meaning is implementation-defined in ODF §6.20.23; expectation uses the common (Excel/ODF number-format) meaning, en-US separators",
            method="decimal arithmetic on the binary64 value")
    for d, fmt, v in [((2024, 3, 5), "yyyy-mm-dd", "2024-03-05"), ((2024, 3, 5), "dd/mm/yyyy", "05/03/2024"), ((2024, 12, 25), "mmm d, yyyy", "Dec 25, 2024")]:
        add("TEXT", "6.20.23", f"=TEXT(DATE({d[0]},{d[1]},{d[2]}),{q(fmt)})", s(v), method="datetime.strftime",
            note="format-code meaning is implementation-defined in ODF §6.20.23; English month names assumed")
    # VALUE parsing (ODF §6.13.34 regexes; en-US)
    for t, v, note in [("123", 123, None), ("-1.5", -1.5, None), ("1e3", 1000, None), ("50%", 0.5, None), ("$1,000", 1000, None),
                       ("1,234.5", 1234.5, None), ("+7", 7, None), (".5", 0.5, None), ("1 1/2", 1.5, "fraction form required by ODF §6.13.34"),
                       ("-1 1/4", -1.25, "leading minus applies to the whole fraction"), ("0.1", 0.1, None), ("12345678901234567", 12345678901234568.0, "17-digit text; nearest double"),
                       ("2024-03-05", 45356, "ISO date text converts to a serial number")]:
        add("VALUE", "6.13.34", f"=VALUE({q(t)})", num(v), note=note, method="ODF §6.13.34 grammar; Python float() for the decimal->binary step")
        if t == "12345678901234567":
            w.rows[-1]["tol"] = {"rel": 0.0, "abs": 0.0}
    for t in ["abc", "1,23", "1.2.3", ""]:
        add("VALUE", "6.13.34", f"=VALUE({q(t)})", ANY_ERR,
            contested="empty text: ODF §6.13.34 does not say whether \"\" is an error or 0 (engine behaviour differs; not verified against Microsoft docs)" if t == "" else None)
