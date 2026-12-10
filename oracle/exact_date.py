"""Exact references for date functions (datetime, proleptic Gregorian).

Serial numbers use the ODF default null date 1899-12-30 (ODF 1.2 Part 2
§4.3.3), which coincides with Excel's 1900 system for every date on or after
1900-03-01.  Dates before 1900-03-01 are the place where the dialects
genuinely differ (Excel's fictitious 1900-02-29); those rows are flagged
contested here (outside the ODF DATE constraint 1904 <= Year) and the Excel
values live in cases/excel_documented.jsonl.
"""
import calendar
import datetime as dt
from fractions import Fraction as Q

from common import num, s, e

EPOCH = dt.date(1899, 12, 30)
ANY_ERR = e("Error")


def ser(d):
    return (d - EPOCH).days


def from_ser(n):
    return EPOCH + dt.timedelta(days=int(n))


def date_of(y, m, d):
    """ODF DATE with roll-over of month and day."""
    y2 = y + (m - 1) // 12
    m2 = (m - 1) % 12 + 1
    return dt.date(y2, m2, 1) + dt.timedelta(days=d - 1)


def D(y, m, d):
    return f"DATE({y},{m},{d})"


def add_months(d, k):
    y = d.year + (d.month - 1 + k) // 12
    m = (d.month - 1 + k) % 12 + 1
    last = calendar.monthrange(y, m)[1]
    return dt.date(y, m, min(d.day, last))


def eomonth(d, k):
    y = d.year + (d.month - 1 + k) // 12
    m = (d.month - 1 + k) % 12 + 1
    return dt.date(y, m, calendar.monthrange(y, m)[1])


def weekday(d, t):
    wd = d.weekday()  # Mon=0
    if t == 1:
        return (wd + 1) % 7 + 1
    if t == 2:
        return wd + 1
    if t == 3:
        return wd
    start = {11: 0, 12: 1, 13: 2, 14: 3, 15: 4, 16: 5, 17: 6}[t]
    return (wd - start) % 7 + 1


def weeknum(d, mode):
    if mode == 21:
        return d.isocalendar()[1]
    start = {1: 6, 2: 0, 11: 0, 12: 1, 13: 2, 14: 3, 15: 4, 16: 5, 17: 6}[mode]
    jan1 = dt.date(d.year, 1, 1)
    off = (jan1.weekday() - start) % 7
    return ((d - jan1).days + off) // 7 + 1


def networkdays(a, b, hol=()):
    sign = 1
    if a > b:
        a, b, sign = b, a, -1
    hol = set(hol)
    n = 0
    x = a
    while x <= b:
        if x.weekday() < 5 and x not in hol:
            n += 1
        x += dt.timedelta(days=1)
    return sign * n


def is_last_feb(d):
    return d.month == 2 and d.day == calendar.monthrange(d.year, 2)[1]


# ODF 1.2 Part 2 §4.11.7 day-count procedures.  Dates as (y, m, d) triples so
# counterfactual dates like Feb 30 are representable.
def proc_A(d1, d2):
    if d1 == d2:
        return 0
    if d1 > d2:
        d1, d2 = d2, d1
    y1, m1, a = d1.year, d1.month, d1.day
    y2, m2, b = d2.year, d2.month, d2.day
    if a == 31:
        a -= 1
    if a == 30 and b == 31:
        b -= 1
    if is_last_feb(d1) and is_last_feb(d2):
        b = 30
    if is_last_feb(d1):
        a = 30
    return (y2 * 360 + m2 * 30 + b) - (y1 * 360 + m1 * 30 + a)


def proc_B(d1, d2):
    if d1 > d2:
        d1, d2 = d2, d1
    return (d2 - d1).days


def proc_C(d1, d2):
    if d1 == d2:
        return 0
    if d1 > d2:
        d1, d2 = d2, d1
    a, b = d1.day, d2.day
    if a == 31:
        a -= 1
    if b == 31:
        b -= 1
    return (d2.year * 360 + d2.month * 30 + b) - (d1.year * 360 + d1.month * 30 + a)


def proc_E(d1, d2):
    if d1 > d2:
        d1, d2 = d2, d1
    A = d1.year != d2.year
    B = d2.year != d1.year + 1
    C = d1.month < d2.month
    Dd = d1.month == d2.month
    E = d1.day < d2.day
    if (A and B) or (A and C) or (A and Dd and E):
        ys = range(d1.year, d2.year + 1)
        return Q(sum(366 if calendar.isleap(y) else 365 for y in ys), len(ys))
    if A and calendar.isleap(d1.year):
        return Q(366)
    x = d1
    # Feb 29 "occurs between date1 and date2" (inclusive of date1)
    for y in range(d1.year, d2.year + 1):
        if calendar.isleap(y):
            f = dt.date(y, 2, 29)
            if d1 <= f <= d2:
                return Q(366)
    if is_last_feb(d2) and d2.day == 29:
        return Q(366)
    return Q(365)


def yearfrac(d1, d2, basis):
    if basis == 0:
        return Q(proc_A(d1, d2), 360)
    if basis == 1:
        return Q(proc_B(d1, d2)) / proc_E(d1, d2)
    if basis == 2:
        return Q(proc_B(d1, d2), 360)
    if basis == 3:
        return Q(proc_B(d1, d2), 365)
    if basis == 4:
        return Q(proc_C(d1, d2), 360)


def days360(d1, d2, method):
    """ODF §6.10.7."""
    sign = 1
    if method == 1 and d1 > d2:
        d1, d2, sign = d2, d1, -1
    a, b = d1.day, d2.day
    if method == 0:
        if a == 31:
            a = 30
        elif is_last_feb(d1):
            a = 30
        if b == 31 and a == 30:
            b = 30
    else:
        if a == 31:
            a = 30
        if b == 31:
            b = 30
    return sign * ((d2.year * 360 + d2.month * 30 + b) - (d1.year * 360 + d1.month * 30 + a))


def gen(w):
    fam = "date"
    CIT = "ODF 1.2 Part 2 §%s; computed with Python datetime (proleptic Gregorian), null date 1899-12-30"

    def add(fn, sec, formula, exp, note=None, contested=None, cells=None, method="datetime"):
        if not isinstance(exp, dict):
            exp = num(exp)
        w.add(fam, fn, formula, exp, basis="exact", citation=CIT % sec, method=method, note=note,
              contested=contested, cells=cells)

    pre1904 = "ODF §6.10.2 DATE constraint is 1904 <= Year <= 9956; value given is the proleptic-Gregorian serial (null date 1899-12-30); Excel's 1900 system differs before 1900-03-01"
    for (y, m, d) in [(2024, 2, 29), (2023, 2, 29), (2024, 14, 1), (2024, 1, 0), (2024, 0, 1), (2024, -1, 1), (2024, 1, -15),
                      (2008, 1, 35), (2008, 14, 2), (2008, -3, 2), (2008, 1, -15), (9999, 12, 31), (1904, 1, 1), (2000, 2, 29),
                      (2100, 2, 29), (2024, 12, 32), (2024, 25, 1), (1900, 3, 1), (1900, 1, 1), (1900, 2, 28), (1900, 2, 29),
                      (1900, 1, 0), (1901, 1, 1), (2024.9, 1.9, 1.9)]:
        yi, mi, di = int(y), int(m), int(d)
        v = ser(date_of(yi, mi, di))
        con = pre1904 if date_of(yi, mi, di).year < 1904 else None
        note = "fractional arguments are truncated (ODF §6.10.2)" if isinstance(y, float) else None
        add("DATE", "6.10.2", f"=DATE({y},{m},{d})", v, contested=con, note=note)
    # DATEVALUE (ISO 8601 text is locale-independent per §6.10.4)
    for t, d in [("2024-03-05", dt.date(2024, 3, 5)), ("1999-12-31", dt.date(1999, 12, 31)), ("2024-02-29", dt.date(2024, 2, 29)),
                 ("2024-03-05 13:45:00", dt.date(2024, 3, 5)), ("1904-01-01", dt.date(1904, 1, 1))]:
        add("DATEVALUE", "6.10.4", f'=DATEVALUE("{t}")', ser(d))
    add("DATEVALUE", "6.10.4", '=DATEVALUE("2023-02-29")', ANY_ERR, note="not a valid date")
    add("DATEVALUE", "6.10.4", '=DATEVALUE("hello")', ANY_ERR)
    # EDATE / EOMONTH
    for (y, m, d, k) in [(2024, 1, 31, 1), (2023, 1, 31, 1), (2024, 3, 31, -1), (2024, 1, 31, -13), (2024, 1, 15, 1.9),
                         (2024, 1, 15, -1.9), (2024, 8, 31, 6), (2000, 2, 29, 12), (2000, 2, 29, 48), (2024, 5, 31, 0)]:
        k_ = int(k)  # truncate toward zero
        add("EDATE", "6.10.8", f"=EDATE({D(y, m, d)},{k})", ser(add_months(dt.date(y, m, d), k_)),
            note="MonthAdd truncated toward zero" if isinstance(k, float) else None)
    for (y, m, d, k) in [(2024, 1, 15, 1), (2024, 1, 15, -2), (2024, 1, 15, 0), (2023, 12, 31, 2), (2024, 3, 1, -1),
                         (2100, 1, 1, 1), (2024, 1, 15, 2.7), (2024, 1, 15, -2.7)]:
        add("EOMONTH", "6.10.9", f"=EOMONTH({D(y, m, d)},{k})", ser(eomonth(dt.date(y, m, d), int(k))))
    # WEEKDAY
    days = [dt.date(2008, 2, 14), dt.date(2024, 3, 3), dt.date(2024, 3, 9), dt.date(1904, 1, 1), dt.date(2000, 1, 1)]
    for d in days:
        for t in [1, 2, 3, 11, 12, 13, 14, 15, 16, 17]:
            f = f"=WEEKDAY({D(d.year, d.month, d.day)})" if t == 1 and d.year == 2024 and d.day == 3 else f"=WEEKDAY({D(d.year, d.month, d.day)},{t})"
            add("WEEKDAY", "6.10.20", f, weekday(d, t),
                note="types 11-17 are defined by Microsoft's WEEKDAY return_type table (ODF defines 1-3)" if t > 3 else None)
    add("WEEKDAY", "6.10.20", "=WEEKDAY(DATE(1900,1,1))", 2,
        contested=pre1904 + "; 1900-01-01 was a Monday (Excel documents its WEEKDAY as incorrect before 1900-03-01)")
    # WEEKNUM / ISOWEEKNUM
    wdays = [dt.date(2012, 3, 9), dt.date(2021, 1, 1), dt.date(2021, 1, 3), dt.date(2021, 1, 4), dt.date(2020, 12, 31),
             dt.date(2024, 12, 30), dt.date(2026, 12, 31), dt.date(2027, 1, 1), dt.date(2022, 1, 1), dt.date(2023, 12, 31),
             dt.date(2008, 12, 29), dt.date(2010, 1, 3)]
    for d in wdays:
        for mode in [1, 2, 11, 12, 13, 14, 15, 16, 17, 21]:
            f = f"=WEEKNUM({D(d.year, d.month, d.day)},{mode})"
            add("WEEKNUM", "6.10.21", f, weeknum(d, mode))
        add("WEEKNUM", "6.10.21", f"=WEEKNUM({D(d.year, d.month, d.day)})", weeknum(d, 1))
        add("ISOWEEKNUM", "6.10.11", f"=ISOWEEKNUM({D(d.year, d.month, d.day)})", d.isocalendar()[1])
    # NETWORKDAYS
    for (a, b_, hol) in [((2024, 1, 1), (2024, 1, 31), []), ((2024, 1, 31), (2024, 1, 1), []), ((2024, 3, 9), (2024, 3, 9), []),
                         ((2024, 3, 8), (2024, 3, 11), []), ((2024, 1, 1), (2024, 12, 31), [(2024, 1, 1), (2024, 12, 25), (2024, 7, 4)]),
                         ((2024, 1, 1), (2024, 1, 31), [(2024, 1, 6), (2024, 1, 15)]), ((2024, 1, 1), (2024, 1, 31), [(2024, 1, 15), (2024, 1, 15)]),
                         ((2000, 1, 1), (2030, 12, 31), [])]:
        A, B = dt.date(*a), dt.date(*b_)
        H = [dt.date(*h) for h in hol]
        if hol:
            cells = {f"H{i+1}": float(ser(h)) for i, h in enumerate(H)}
            f = f"=NETWORKDAYS({D(*a)},{D(*b_)},H1:H{len(H)})"
        else:
            cells = None
            f = f"=NETWORKDAYS({D(*a)},{D(*b_)})"
        note = None
        if hol and any(h.weekday() >= 5 for h in H):
            note = "holiday on a weekend must not be subtracted twice"
        if len(set(H)) < len(H):
            note = "duplicate holiday must be counted once"
        add("NETWORKDAYS", "6.10.14", f, networkdays(A, B, H), cells=cells, note=note)
    # YEARFRAC (all bases) via ODF §4.11.7 procedures
    pairs = [((2012, 1, 1), (2012, 7, 30)), ((2024, 1, 31), (2024, 2, 29)), ((2023, 2, 28), (2024, 2, 29)),
             ((2024, 2, 29), (2025, 2, 28)), ((2023, 1, 30), (2023, 3, 31)), ((2023, 3, 31), (2023, 1, 30)),
             ((2000, 1, 1), (2010, 6, 15)), ((2023, 12, 31), (2024, 1, 1)), ((2024, 2, 28), (2024, 3, 31)),
             ((2023, 2, 28), (2023, 3, 31)), ((2022, 6, 15), (2023, 6, 15)), ((2023, 6, 15), (2024, 6, 16)),
             ((2020, 5, 31), (2020, 5, 31)), ((2019, 2, 28), (2019, 2, 28)), ((2011, 2, 28), (2012, 2, 29))]
    step8 = ("ODF §4.11.7.7 step 8 ('if A and is-leap-year(year(date1)) return 366') gives 366 for spans that start in a "
             "leap year after Feb 29 and end in the next year; the same draft's YEARFRAC test values (and the usual "
             "Excel-compatible actual/actual) use 365 when no Feb 29 lies in the span")
    for (a, b_) in [((2004, 10, 1), (2005, 1, 11)), ((2000, 12, 1), (2001, 1, 16)), ((2024, 3, 1), (2025, 2, 28))]:
        A, B = dt.date(*a), dt.date(*b_)
        v = yearfrac(A, B, 1)
        alt = Q(proc_B(A, B), 365)
        w.add(fam, "YEARFRAC", f"=YEARFRAC({D(*a)},{D(*b_)},1)", num(float(v)), basis="exact",
              citation=CIT % "6.10.24 with §4.11.7.7", method="exact rationals per ODF §4.11.7 procedures",
              contested=step8, alt=[{"basis": "no-feb29-365", "expected": num(float(alt)), "why": "365-day year when no Feb 29 in span"}])
    for (a, b_) in pairs:
        A, B = dt.date(*a), dt.date(*b_)
        for basis in [0, 1, 2, 3, 4]:
            f = f"=YEARFRAC({D(*a)},{D(*b_)},{basis})" if basis else f"=YEARFRAC({D(*a)},{D(*b_)})"
            add("YEARFRAC", "6.10.24 with §4.11.7", f, float(yearfrac(A, B, basis)), method="exact rationals (fractions) per ODF §4.11.7 procedures")
    # DAYS360 US / EU
    pairs360 = [((2011, 1, 30), (2011, 2, 1)), ((2011, 1, 1), (2011, 12, 31)), ((2011, 1, 1), (2011, 2, 1)),
                ((2011, 2, 28), (2011, 3, 31)), ((2012, 2, 29), (2012, 3, 31)), ((2011, 3, 31), (2011, 2, 28)),
                ((2011, 1, 31), (2011, 3, 31)), ((2011, 1, 15), (2011, 1, 31)), ((2011, 2, 28), (2011, 2, 28)),
                ((2024, 12, 31), (2024, 1, 31)), ((2023, 2, 28), (2024, 2, 29))]
    for (a, b_) in pairs360:
        A, B = dt.date(*a), dt.date(*b_)
        add("DAYS360", "6.10.7", f"=DAYS360({D(*a)},{D(*b_)})", days360(A, B, 0))
        add("DAYS360", "6.10.7", f"=DAYS360({D(*a)},{D(*b_)},FALSE)", days360(A, B, 0))
        add("DAYS360", "6.10.7", f"=DAYS360({D(*a)},{D(*b_)},TRUE)", days360(A, B, 1))
