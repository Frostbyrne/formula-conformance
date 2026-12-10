"""Excel-compatibility expectations documented by Microsoft (basis 'excel-documented').

Each row cites the Microsoft page it comes from (fetched 2026-12-10).  Rows
marked derived=True apply a documented *rule* to an input that is not itself
a worked example on the page; the rule is quoted by reference in `note`.
Engines claiming dialect 'excel' are judged against these rows; others see
them only as the alternative for DIALECT_DIFF.
"""
import datetime as dt

from common import num, s, b, e

U = {
    "date": "https://support.microsoft.com/en-us/office/date-function-e36c0c8c-4104-49da-ab83-82328b832349",
    "leap": "https://learn.microsoft.com/en-us/troubleshoot/microsoft-365-apps/excel/wrongly-assumes-1900-is-leap-year",
    "round": "https://support.microsoft.com/en-us/office/round-function-c018c5d8-40fb-4053-90b1-b3e7f61a213c",
    "float": "https://learn.microsoft.com/en-us/troubleshoot/microsoft-365-apps/excel/floating-point-arithmetic-inaccurate-result",
    "digits": "https://support.microsoft.com/topic/1bf7b935-36e1-4985-842f-5dfa51f85fe7",
    "xirr": "https://support.microsoft.com/en-us/office/xirr-function-de1242ec-6477-445b-b11b-a303ad9adc9d",
    "mround": "https://support.microsoft.com/en-us/office/mround-function-c299c3b0-15a5-426d-aa4b-d2d5b3baf427",
    "ceiling": "https://support.microsoft.com/en-us/office/ceiling-function-0a5cd7c8-0720-4f0a-bd2c-c943e510899f",
    "days360": "https://support.microsoft.com/en-us/office/days360-function-b9a509fd-49ef-407e-94df-0cbda5718c2a",
    "weeknum": "https://support.microsoft.com/en-us/office/weeknum-function-e5c43a03-b4ab-426c-b411-b18c13c75340",
    "weekday": "https://support.microsoft.com/en-us/office/weekday-function-60e44483-2ed1-439f-8bd0-e404c190949a",
    "yearfrac": "https://support.microsoft.com/en-us/office/yearfrac-function-3844141e-c76d-4143-82b6-208454ddc6a8",
    "search": "https://support.microsoft.com/en-us/office/search-function-9ab04538-0e55-4719-a72e-b6f54513b495",
    "unichar": "https://support.microsoft.com/en-us/office/unichar-function-ffeb64f5-f131-44c6-b332-5cd72f0659b8",
}
REAL_EPOCH = dt.date(1899, 12, 30)


def excel_date(y, m, d):
    """Excel 1900 system DATE(y,m,d) per the DATE page rules + the 1900 leap-year article."""
    if 0 <= y <= 1899:
        y += 1900
    if y < 0 or y >= 10000:
        return None
    y2 = y + (m - 1) // 12
    m2 = (m - 1) % 12 + 1
    first = dt.date(y2, m2, 1)
    sf = (first - REAL_EPOCH).days - (1 if first < dt.date(1900, 3, 1) else 0)
    v = sf + d - 1
    return v if v >= 0 else None


def D(y, m, d):
    return f"DATE({y},{m},{d})"


def gen(w):
    def add(fam, fn, formula, exp, key, note=None, derived=False, tol=None, cells=None, contested=None):
        if not isinstance(exp, dict):
            exp = num(exp)
        row = w.add(fam, fn, formula, exp, basis="excel-documented", citation="Microsoft: " + U[key], note=note, tol=tol,
                    cells=cells, contested=contested)
        if derived:
            row["derived"] = True

    # ---- 1900 date system
    for (y, m, d) in [(108, 1, 2), (2008, 1, 2), (2008, 14, 2), (2008, -3, 2), (2008, 1, 35), (2008, 1, -15), (2008, 1, 1)]:
        add("date", "DATE", f"=DATE({y},{m},{d})", excel_date(y, m, d), "date", note="worked example on the DATE page")
    for (y, m, d, why) in [(1900, 1, 1, "January 1, 1900 is serial number 1"),
                           (1900, 2, 28, "serial 59 (1900 system)"),
                           (1900, 2, 29, "fictitious 1900-02-29 = serial 60 (1900 treated as leap year)"),
                           (1900, 3, 1, "first date after the fictitious leap day: serial 61"),
                           (1900, 1, 0, "day < 1 subtracts from the first day of the month: Jan 1 (serial 1) - 1 = 0"),
                           (1900, 3, 0, "day 0 of March 1900 = the fictitious Feb 29 = 60"),
                           (1899, 12, 31, "year 0..1899 has 1900 added: 1899 -> 3799"),
                           (1900, 2, 30, "roll-over through the fictitious Feb 29: Feb 30 = Mar 1 = 61"),
                           (2024, 2, 29, "ordinary leap day")]:
        add("date", "DATE", f"=DATE({y},{m},{d})", excel_date(y, m, d), "leap" if 1900 <= y <= 1900 else "date", note=why, derived=True)
    add("date", "DATE", "=DATE(-1,1,1)", e("#NUM!"), "date", note="year < 0 -> #NUM!", derived=True)
    add("date", "DATE", "=DATE(10000,1,1)", e("#NUM!"), "date", note="year >= 10000 -> #NUM!", derived=True)
    add("date", "WEEKDAY", "=WEEKDAY(DATE(1900,1,1))", 1, "leap",
        note="Excel documents WEEKDAY as incorrect before 1900-03-01; serial 1 continues the 7-day cycle backward from serial 61 (Thursday) -> Sunday=1",
        derived=True)
    add("date", "DATEVALUE", '=DATEVALUE("1900-02-29")', 60, "leap", derived=True,
        note="the fictitious day exists in the 1900 system; ISO text accepted by Excel's DATEVALUE in any locale (assumption)",
        contested="Microsoft does not document ISO-format parsing for DATEVALUE")
    # ---- WEEKDAY / WEEKNUM / DAYS360 / YEARFRAC worked examples
    for t, v in [(None, 5), (2, 4), (3, 3)]:
        f = "=WEEKDAY(DATE(2008,2,14))" if t is None else f"=WEEKDAY(DATE(2008,2,14),{t})"
        add("date", "WEEKDAY", f, v, "weekday")
    add("date", "WEEKNUM", "=WEEKNUM(DATE(2012,3,9))", 10, "weeknum")
    add("date", "WEEKNUM", "=WEEKNUM(DATE(2012,3,9),2)", 11, "weeknum")
    add("date", "WEEKNUM", "=WEEKNUM(DATE(2012,3,9),3)", e("#NUM!"), "weeknum", note="return_type out of table -> #NUM!", derived=True)
    add("date", "DAYS360", "=DAYS360(DATE(2011,1,30),DATE(2011,2,1))", 1, "days360")
    add("date", "DAYS360", "=DAYS360(DATE(2011,1,1),DATE(2011,12,31))", 360, "days360")
    add("date", "DAYS360", "=DAYS360(DATE(2011,1,1),DATE(2011,2,1))", 30, "days360")
    half8 = {"rel": 0.0, "abs": 5.000001e-9}
    add("date", "YEARFRAC", "=YEARFRAC(DATE(2012,1,1),DATE(2012,7,30))", 0.58055556, "yearfrac", tol=half8, note="printed to 8 decimals")
    add("date", "YEARFRAC", "=YEARFRAC(DATE(2012,1,1),DATE(2012,7,30),1)", 0.57650273, "yearfrac", tol=half8, note="printed to 8 decimals")
    add("date", "YEARFRAC", "=YEARFRAC(DATE(2012,1,1),DATE(2012,7,30),3)", 0.57808219, "yearfrac", tol=half8, note="printed to 8 decimals")
    add("date", "YEARFRAC", "=YEARFRAC(DATE(2012,1,1),DATE(2012,7,30),5)", e("#NUM!"), "yearfrac", note="basis > 4 -> #NUM!", derived=True)
    # ---- ROUND / MROUND / CEILING worked examples
    for f, v in [("=ROUND(2.15,1)", 2.2), ("=ROUND(2.149,1)", 2.1), ("=ROUND(-1.475,2)", -1.48), ("=ROUND(21.5,-1)", 20),
                 ("=ROUND(626.3,-3)", 1000), ("=ROUND(1.98,-1)", 0), ("=ROUND(-50.55,-2)", -100)]:
        add("rounding", "ROUND", f, v, "round")
    for f, v in [("=ROUND(2.675,2)", 2.68), ("=ROUND(1.005,2)", 1.01), ("=ROUND(0.285,2)", 0.29), ("=ROUND(4.35,1)", 4.4)]:
        add("rounding", "ROUND", f, v, "round", derived=True,
            note="by analogy with the documented =ROUND(2.15,1) -> 2.2 (decimal tie whose binary64 is below the tie): Excel rounds the decimal value")
    for f, v in [("=MROUND(10,3)", 9), ("=MROUND(-10,-3)", -9), ("=MROUND(1.3,0.2)", 1.4), ("=MROUND(5,-2)", e("#NUM!"))]:
        add("rounding", "MROUND", f, v, "mround")
    add("rounding", "MROUND", "=MROUND(-10,3)", e("#NUM!"), "mround", derived=True, note="Number and Multiple must have the same sign")
    add("rounding", "MROUND", "=MROUND(-2.5,-1)", -3, "mround", derived=True, note="remainder >= half the multiple rounds away from zero")
    add("rounding", "MROUND", "=MROUND(2.5,1)", 3, "mround", derived=True, note="remainder >= half the multiple rounds away from zero")
    for f, v in [("=CEILING(2.5,1)", 3), ("=CEILING(-2.5,-2)", -4), ("=CEILING(-2.5,2)", -2), ("=CEILING(1.5,0.1)", 1.5), ("=CEILING(0.234,0.01)", 0.24)]:
        add("rounding", "CEILING", f, v, "ceiling")
    # ---- floating point / 15 digits
    add("numeric", "+", "=1.333+1.225-1.333-1.225", 0, "float",
        note="Excel 97+ compensates near-zero add/subtract results (documented); plain IEEE gives -2.220446049250313e-16")
    add("numeric", "+", "=A1+B1=A1", b(True), "float", cells={"A1": 1.2e200, "B1": 1e100},
        note="documented example: 1.2E+200 + 1E+100 compares equal to 1.2E+200")
    add("numeric", "*", "=1E+308*10", e("#NUM!"), "float", derived=True, note="overflow -> #NUM! (documented rule)")
    add("numeric", "/", "=2.2250738585072E-308/4", 0, "float", derived=True,
        note="Excel does not implement denormals; underflow -> 0 (documented rule)")
    EXACT0 = {"rel": 0.0, "abs": 0.0}  # integer-valued, exactly representable: a 1e-12 relative band would hide the effect
    add("numeric", "literal", "=1234567890876543", 1234567890876540, "digits", derived=True, tol=EXACT0,
        note="documented for typed entry: digits after the 15th become 0; applied to a formula literal (assumption)",
        contested="Microsoft documents the 15-digit truncation for cell entry, not explicitly for formula literals")
    add("text", "VALUE", '=VALUE("1234567890876543")', 1234567890876540, "digits", derived=True, tol=EXACT0,
        note="documented 15-digit entry rule applied to VALUE (assumption)",
        contested="Microsoft documents the 15-digit truncation for cell entry, not explicitly for VALUE()")
    add("text", "VALUE", '=VALUE("12345678901234567")', 12345678901234500, "digits", derived=True, tol=EXACT0,
        note="documented 15-digit entry rule applied to VALUE (assumption)",
        contested="Microsoft documents the 15-digit truncation for cell entry, not explicitly for VALUE()")
    # ---- XIRR worked example (365-day year)
    cells = {"A1": -10000.0, "A2": 2750.0, "A3": 4250.0, "A4": 3250.0, "A5": 2750.0}
    for i, d in enumerate([(2008, 1, 1), (2008, 3, 1), (2008, 10, 30), (2009, 2, 15), (2009, 4, 1)]):
        cells[f"B{i+1}"] = float(excel_date(*d))
    add("financial", "XIRR", "=XIRR(A1:A5,B1:B5)", 0.373362535, "xirr", cells=cells,
        tol={"rel": 1e-8, "abs": 5.000001e-10}, note="page result 0.373362535; documented iteration accuracy 0.000001 percent")
    add("financial", "XIRR", "=XIRR(A1:A2,B1:B2)", e("#NUM!"), "xirr", derived=True,
        cells={"A1": 100.0, "A2": 100.0, "B1": 43831.0, "B2": 44197.0}, note="needs one positive and one negative cash flow")
    # ---- SEARCH / UNICHAR
    add("text", "SEARCH", '=SEARCH("e","Statements",6)', 7, "search")
    add("text", "SEARCH", '=SEARCH("margin","Profit Margin")', 8, "search")
    add("text", "MID", '=MID("Profit Margin",SEARCH(" ","Profit Margin")+1,4)', s("Marg"), "search")
    for sub, t, v in [("m?r", "Profit Margin", 8), ("p*t", "Profit Margin", 1), ("~?", "a?b", 2), ("~*", "a*b", 2), ("b?d", "abcd", 2), ("a*d", "xxabcd", 3), ("?", "abc", 1)]:
        add("text", "SEARCH", f'=SEARCH("{sub}","{t}")', v, "search", derived=True, note="documented wildcard rules (? one char, * any sequence, ~ escape)")
    add("text", "SEARCH", '=SEARCH("a","abc",0)', e("#VALUE!"), "search", derived=True, note="start_num not > 0 -> #VALUE!")
    add("text", "SEARCH", '=SEARCH("a","abc",4)', e("#VALUE!"), "search", derived=True, note="start_num > length -> #VALUE!")
    add("text", "UNICHAR", "=UNICHAR(66)", s("B"), "unichar")
    add("text", "UNICHAR", "=UNICHAR(32)", s(" "), "unichar")
    add("text", "UNICHAR", "=UNICHAR(0)", e("#VALUE!"), "unichar")
    add("text", "UNICHAR", "=UNICHAR(55296)", e("#N/A"), "unichar", derived=True, note="partial surrogate -> #N/A")
    add("text", "UNICHAR", "=UNICHAR(1114112)", e("#VALUE!"), "unichar", derived=True, note="outside allowable range -> #VALUE!")
