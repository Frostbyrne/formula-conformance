#!/usr/bin/env python3
"""Generate findings/<engine>.md, findings/CLASSIFICATION.md and findings/repro/<engine>/<BUG>.{js,py}
from findings/bugs.json, findings/verification/*.json and results/*.

The generated pages have since been edited by hand (upstream "FIXED" statuses, added engines, corrections), and a
re-run overwrites those edits.  It therefore refuses to run without --overwrite; check `git diff findings` afterwards."""
import collections, glob, json, os, re, sys
if "--overwrite" not in sys.argv:
    sys.exit("make_findings.py would overwrite hand-edited findings/*.md; pass --overwrite and review `git diff findings`")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FD = os.path.join(ROOT, "findings")
bugs = json.load(open(os.path.join(FD, "bugs.json")))
triage = json.load(open(os.path.join(FD, "verification", "tracker_triage.json")))
second = json.load(open(os.path.join(FD, "verification", "second_engine.json")))
resc = json.load(open(os.path.join(ROOT, "results", "rescored.json")))
ver = {}
for f in glob.glob(os.path.join(FD, "verification", "*.latest.json")):
    j = json.load(open(f))
    ver[os.path.basename(f).split(".")[0]] = {(r["bug"], r["formula"]): r for r in j["rows"]}
    ver[os.path.basename(f).split(".")[0] + "@"] = j["engine"]
extra = {}
for name in ("pycel.master", "formulas.dev"):
    p = os.path.join(FD, "verification", name + ".json")
    if os.path.exists(p):
        j = json.load(open(p))
        extra[name] = {(r["bug"], r["formula"]): r for r in j["rows"]}

ENG = {
 "ironcalc": dict(name="IronCalc", runs=["ironcalc-0.9.1", "ironcalc-0.9.1-py"], repo="ironcalc/IronCalc", lang="js",
   latest="@ironcalc/nodejs 0.9.1 (npm, 2026-10-21) and ironcalc 0.9.1 (PyPI) - the latest releases",
   policy="No AI policy in the repository (CONTRIBUTING.md, AI_POLICY.md, AI_USAGE_POLICY.md and .github/CONTRIBUTING.md absent except CONTRIBUTING.md, which has no AI clause). Org level: ironcalc/.github has only a profile README (roadmap); no ironcalc/organization repo. CONTRIBUTING asks to open an issue before implementing. Issues are open; recent issues/PRs in the tracker are themselves AI-assisted.",
   dialect=["No Excel 1900 leap-year bug: DATE(1900,2,29) = 61 (Excel 60); serials before 1900-03-01 are one higher than Excel's (DIALECT_DIFF vs the exact basis, which shares this choice).",
            "LEN/MID/LEFT count Unicode code points, not UTF-16 units (LEN(\"\U0001F600\") = 1; Excel 2) - one side of a CONTESTED point.",
            "XNPV returns #NUM! for rate <= 0 on purpose (source comment: 'It seems Excel returns #NUM! if rate < 0'); the exact basis gives the plain sum at rate 0. Excel-compatibility choice, not a bug.",
            "OpenFormula-only call forms (ROUND(x) with one argument, FLOOR/CEILING with a mode argument, 4-argument LOGNORMDIST, 5-argument HYPGEOMDIST) are parse errors - the Excel signatures are honoured.",
            "FLOOR(-2.5,-2) = -2 as in Microsoft's FLOOR example; the exact basis encodes the ODF rule (-4). Same for DAYS360/YEARFRAC February end-of-month handling."]),
 "hyperformula": dict(name="HyperFormula", runs=["hyperformula-3.5.0", "hyperformula-3.5.0-fullprec"], repo="handsontable/hyperformula", lang="js",
   latest="hyperformula 3.5.0 (npm), the last GPLv3 release. The latest release, 4.0.0 (2026-12-02), is proprietary and returns #LIC! for every function without a commercial key, so it was NOT executed; instead the shipped 4.0.0 JavaScript was read and diffed against 3.5.0 for each function involved (column 'in 4.0.0').",
   policy="Repository CONTRIBUTING.md: no AI clause (CLA required for code). AGENTS.md/CLAUDE.md are instructions for coding agents; dev-docs/SENSITIVE-INFORMATION.md binds 'the AI agents they run' and forbids client names, personal data, secrets and internal material in issues. Org level: handsontable/.github has only profile/README.md, which sends contributors to the handsontable and hyperformula CONTRIBUTING files; handsontable/handsontable CONTRIBUTING.md 'AI-assisted contributions': 'AI coding assistants are welcome ... the quality bar does not change' (CLA, tests, lint). No AI_POLICY.md / AI_USAGE_POLICY.md anywhere; no handsontable/organization repo. Bug template requires a description, a live demo link (StackBlitz/CodeSandbox) and the HyperFormula version. Note: reports against 3.5.0 concern the last GPL release; the maintainers now ship 4.x under a commercial licence.",
   dialect=["Default config rounds every numeric result to 10 significant digits (smartRounding) - a documented configuration choice; the 'fullprec' configuration (smartRounding:false) is the one judged for bugs.",
            "No boolean literals: bare TRUE/FALSE are named expressions (#NAME?); TRUE()/FALSE() are functions. Documented design (see #692 discussion). The harness rewrites them in the fullprec configuration.",
            "DATEVALUE accepts only the configured dateFormats (default DD/MM/YYYY and MM/DD/YYYY), so ISO strings give #VALUE! - configuration.",
            "Excel's 1900 leap-year bug is configurable (leapYear1900); default off, so DATE(1900,2,29) = 61.",
            "LEN counts UTF-16 units (Excel-like side of the CONTESTED Unicode points)."]),
 "formulajs": dict(name="Formula.js", runs=["formulajs-4.6.1"], repo="formulajs/formulajs", lang="js",
   latest="@formulajs/formulajs 4.6.1 (npm, 2026-07-28), the latest release, fresh install. Reproducers call the exported functions directly (Formula.js has no parser).",
   policy="No CONTRIBUTING.md, AI_POLICY.md, AI_USAGE_POLICY.md or .github/CONTRIBUTING.md (.github holds only workflows); no formulajs/.github or formulajs/organization repo. Several open PRs (#255, #256) state 'Found by Claude', so AI-found reports are already in the tracker. Many defects below already have open fix PRs; the useful contribution is a confirming comment, not a duplicate.",
   dialect=["Functions take JS values; dates are JS Date objects (DATE returns a Date). The harness front end converts; the bugs below are reproduced without it.",
            "Engines lacking a parser are judged through the harness front end, so OpenFormula-arity rows are not meaningful for Formula.js."]),
 "ffp": dict(name="fast-formula-parser", runs=["fast-formula-parser-1.0.19"], repo="LesterLyu/fast-formula-parser", lang="js",
   latest="fast-formula-parser 1.0.19 (npm, 2023-10-12), the latest release, fresh install. Results depend on the process time zone (FFP-5); all runs use TZ=UTC unless stated.",
   policy="No CONTRIBUTING.md or AI policy files; CODE_OF_CONDUCT.md only; no org repos (personal account). Last push 2025-09, last release 2023-10; 10 open issues. Low maintainer activity: one consolidated issue is the proportionate venue.",
   dialect=["Serials around the 1900 leap-year quirk: DATE(1900,2,29) = 60 (Excel's value) but DATE(1900,3,1) = 60 too; serials from 1900-03-02 match Excel. Treated as part of the 1900 quirk, not as a bug.",
            "About 855 cases are UNSUPPORTED (functions throw 'not implemented'), including all coupon/bond functions, PMT, FV, PV, XIRR, UPPER, MEDIAN and MAX in some forms."]),
 "formulas": dict(name="formulas (Python)", runs=["formulas-1.3.4"], repo="vinci1it2000/formulas", lang="formulas",
   latest="formulas 1.3.4 (PyPI), the latest release, fresh venv; reproduced through the workbook API (ExcelModel on an .xlsx) and the Parser API. Also re-checked on the dev branch (1aea2616d1, 2026-03-11): all still present.",
   policy="CONTRIBUTING.rst (pull requests from the dev branch; no AI clause), CODE_OF_CONDUCT.md, PULL_REQUEST_TEMPLATE.md; no AI_POLICY / AI_USAGE_POLICY / .github/CONTRIBUTING.md; no org (personal account). Issue template .github/ISSUE_TEMPLATE/bug_report.md.",
   dialect=["Follows the ODF reading of MROUND for negative halves (MROUND(-2.5,-1) = -2; Excel -3) - DIALECT_DIFF.",
            "XNPV rate 0 gives #NUM! (same choice as IronCalc).",
            "Harness artefact, not an engine bug: the py-rust harness passes single-cell references to the compiled-formula API as plain values, so text in a referenced cell behaves like a typed literal (e.g. MIN(B3) with B3=\"7\" gives 7). These rows are excluded from the bug list."]),
 "pycel": dict(name="pycel", runs=["pycel-1.0b30"], repo="dgorissen/pycel", lang="pycel",
   latest="pycel 1.0b30 (PyPI, 2021-10-13), the latest release, fresh venv on CPython 3.12 with openpyxl 3.0.10 (1.0b30 does not import on Python 3.14 or with openpyxl 3.1). Also run on GitHub master 8c24ca5030 (2026-12-09): PC-1..PC-4 are fixed there but unreleased; PC-5..PC-8 remain.",
   policy="dgorissen/pycel/.github/CONTRIBUTING.md: issues should include expected vs actual, versions, a minimal example; no AI clause. No AI_POLICY / AI_USAGE_POLICY; no org (personal account). (stephenrauch/pycel is a fork with issues disabled; dgorissen/pycel is canonical and active.)",
   dialect=["About 1,352 cases UNSUPPORTED (no statistical distributions, most financial functions).",
            "The 5-year gap between the last release and master is itself the main finding for users: four of the eight defects are fixed only on master."]),
 "xlcalculator": dict(name="xlcalculator", runs=["xlcalculator-0.5.0"], repo="bradbase/xlcalculator", lang="xlcalculator",
   latest="xlcalculator 0.5.0 (PyPI), the latest release, fresh venv (openpyxl 3.1.5).",
   policy="No CONTRIBUTING.md or AI policy files (.github holds only workflows); no org (personal account). 37 open issues, last push 2026-04.",
   dialect=["About 1,356 cases UNSUPPORTED.", "Date functions return Python datetimes in places (open issues #25/#26) - known API limitation."]),
 "socialcalc": dict(name="SocialCalc", runs=["socialcalc-3.2.0"], repo="audreyt/socialcalc", lang="socialcalc",
   latest="socialcalc 3.2.0 (npm, 2026-07-26), the latest release, fresh install, headless in Node.",
   policy="No CONTRIBUTING.md, AI_POLICY.md or AI_USAGE_POLICY.md; AGENTS.md is a maintainer guide for coding agents (build/test invariants), with no rule about issues. No org repos (personal account). Issues are enabled but none has ever been filed.",
   dialect=["Declares its own dialect ('own'): judged against the exact basis first.",
            "About 1,048 cases UNSUPPORTED (no NORM.*, ERF, DAYS360, GAMMALN and others).",
            "Matches Excel's documented MROUND/CEILING sign rules where the exact basis follows ODF (DIALECT_DIFF)."]),
}

def esc(s):
    return s.replace("|", "\\|")

def snippet(eng, b):
    items = b["items"]
    if eng == "hyperformula":
        rows = ",\n  ".join("['%s']" % i["xl"].replace("'", "\\'") for i in items)
        return ("js", "// npm install hyperformula@3.5.0\nconst { HyperFormula } = require('hyperformula');\n"
                "const hf = HyperFormula.buildFromArray([\n  %s\n], { licenseKey: 'gpl-v3' });\n"
                "for (let r = 0; r < %d; r++) console.log(hf.getCellFormula({ sheet: 0, row: r, col: 0 }), '->', hf.getCellValue({ sheet: 0, row: r, col: 0 }));\n" % (rows, len(items)))
    if eng == "ironcalc":
        lines = []
        for i in items:
            for ref, v in (i.get("cells") or {}).items():
                m = re.match(r"([A-Z]+)(\d+)", ref)
                col = sum((ord(c) - 64) * 26 ** k for k, c in enumerate(reversed(m.group(1))))
                lines.append("m.setUserInput(0, %s, %d, %s);  // %s" % (m.group(2), col, json.dumps("'" + v if isinstance(v, str) else str(v)), ref))
        lines += ["m.setUserInput(0, %d, 1, %s);" % (k + 1, json.dumps(i["xl"])) for k, i in enumerate(items)]
        outs = "\n".join("console.log(%s, '->', m.getCellValue(0, %d, 1));" % (json.dumps(i["xl"]), k + 1) for k, i in enumerate(items))
        return ("js", "// npm install @ironcalc/nodejs@0.9.1\nconst { Model } = require('@ironcalc/nodejs');\n"
                "const m = new Model('w', 'en', 'UTC', 'en');\n%s\nm.evaluate();\n%s\n" % ("\n".join(lines), outs))
    if eng == "ffp":
        fs = ",\n  ".join(json.dumps(i["xl"][1:]) for i in items)
        return ("js", "// npm install fast-formula-parser@1.0.19   (run with TZ=UTC)\nconst FormulaParser = require('fast-formula-parser');\n"
                "const parser = new FormulaParser({ onCell: () => null, onRange: () => [[]] });\n"
                "for (const f of [\n  %s\n]) console.log(f, '->', parser.parse(f, { sheet: 'Sheet1', row: 1, col: 1 }));\n" % fs)
    if eng == "formulajs":
        calls = "\n".join("try { console.log(%s, '->', %s); } catch (e) { console.log(%s, 'THROWS', e.message); }" % (json.dumps(i["js"]), i["js"], json.dumps(i["js"])) for i in items if i.get("js"))
        return ("js", "// npm install @formulajs/formulajs@4.6.1   (run with TZ=UTC)\nconst F = require('@formulajs/formulajs');\n" + calls + "\n")
    if eng == "socialcalc":
        cells = []
        for i in items:
            for ref, v in (i.get("cells") or {}).items():
                cells.append("exec('set %s value n %s');" % (ref, v))
        fs = ",\n  ".join(json.dumps(i["xl"][1:]) for i in items)
        hdr = "// npm install socialcalc@3.2.0" + ("   (run with: node --max-old-space-size=256 repro.js; it does not terminate)" if b["id"] == "SC-1" else "")
        return ("js", hdr + "\nconst SC = require('socialcalc');\n(async () => {\n  for (const f of [\n  %s\n  ]) {\n"
                "    const sheet = new SC.Sheet();\n    const exec = (c) => SC.ExecuteSheetCommand(sheet, new SC.Parse(c), false);\n    %s\n"
                "    exec('set A100 formula ' + f);\n"
                "    await new Promise((res) => { sheet.statuscallback = (_d, st) => { if (st === 'calcfinished') res(); }; SC.RecalcSheet(sheet); });\n"
                "    const c = sheet.GetAssuredCell('A100');\n    console.log(f, '->', c.valuetype, c.datavalue);\n  }\n})();\n" % (fs, "\n    ".join(cells)))
    if eng == "formulas":
        fs = ",\n    ".join(json.dumps(i["xl"]) for i in items)
        return ("py", "# pip install formulas==1.3.4\nimport formulas\nfor f in [\n    %s\n]:\n    try:\n        print(f, '->', formulas.Parser().ast(f)[1].compile()())\n"
                "    except Exception as e:\n        print(f, 'RAISES', type(e).__name__, e)\n" % fs)
    if eng in ("pycel", "xlcalculator"):
        cells = {}
        for i in items:
            cells.update(i.get("cells") or {})
        set_cells = "".join("ws[%r] = %r\n" % (k, v) for k, v in cells.items())
        put = "".join("ws['Z%d'] = %r\n" % (k + 1, i["xl"]) for k, i in enumerate(items))
        if eng == "pycel":
            ev = "from pycel import ExcelCompiler\nxl = ExcelCompiler(filename='repro.xlsx')\nfor r in range(1, %d):\n    try:\n        print(ws['Z%%d' %% r].value, '->', repr(xl.evaluate('Sheet1!Z%%d' %% r)))\n    except Exception as e:\n        print(ws['Z%%d' %% r].value, 'RAISES', type(e).__name__, str(e).splitlines()[-1])\n" % (len(items) + 1)
            hdr = "# pip install pycel==1.0b30 'openpyxl<3.1'   (Python <= 3.12)\n"
        else:
            ev = "from xlcalculator import ModelCompiler, Evaluator\nev = Evaluator(ModelCompiler().read_and_parse_archive('repro.xlsx'))\nfor r in range(1, %d):\n    try:\n        print(ws['Z%%d' %% r].value, '->', repr(ev.evaluate('Sheet1!Z%%d' %% r)))\n    except Exception as e:\n        print(ws['Z%%d' %% r].value, 'RAISES', type(e).__name__, str(e).splitlines()[-1])\n" % (len(items) + 1)
            hdr = "# pip install xlcalculator==0.5.0\n"
        return ("py", hdr + "import openpyxl\nwb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Sheet1'\n" + set_cells + put + "wb.save('repro.xlsx')\n" + ev)
    raise ValueError(eng)

def owned(eng):
    return [b for b in bugs if b["engine"] == eng or eng in b.get("shared_with", [])]

def latest_line(eng, b):
    rows = [ver.get(eng, {}).get((b["id"], i["xl"])) for i in b["items"]]
    rows = [r for r in rows if r]
    got = "; ".join("`%s` -> %s" % (r["js"] if eng == "formulajs" and r.get("js") else r["formula"], esc(json.dumps(r["got"], ensure_ascii=True))[:120]) for r in rows)
    ok = rows and all(not r["matches_expected"] for r in rows)
    return ("reproduces" if ok else "CHECK") + " on " + ver.get(eng + "@", "?") + ": " + got

def bug_section(eng, b):
    t = triage[b["id"]]
    L = ["### %s: %s" % (b["id"], b["title"]), "",
         "* **Status:** %s%s%s" % (t["status"], (" - " + ", ".join(t["links"])) if t["links"] else "", (". " + t["note"]) if t["note"] else ""),
         "* **Severity:** %s" % b["severity"],
         "* **Expected:** " + "; ".join("`%s` = %s (%s)" % (i["xl"], esc(json.dumps(i["expect"]["v"], ensure_ascii=True)), i["ref"]) for i in b["items"]),
         "* **Latest release:** " + latest_line(eng, b)]
    if b.get("hf_4_0_0_static") and eng == "hyperformula":
        L.append("* **In 4.0.0 (static reading, not executed):** " + b["hf_4_0_0_static"])
    for name, rr in extra.items():
        if name.startswith(eng):
            rows = [rr.get((b["id"], i["xl"])) for i in b["items"]]
            rows = [r for r in rows if r]
            if rows:
                L.append("* **On %s:** %s" % (name.split(".")[1], "still present" if all(not r["matches_expected"] for r in rows) else "fixed"))
    s2 = second.get(b["id"], [])
    others = sorted({e for x in s2 for e in x["others"]})
    L.append("* **Second engine returning the expected value:** " + (", ".join(others) if others else "none (see status)"))
    if b.get("shared_with"):
        L.append("* **Shared defect:** also in " + ", ".join(b["shared_with"]) + "; upstream " + b.get("upstream", ""))
    lang, code = snippet(eng, b)
    L += ["", "Reproducer (`findings/repro/%s/%s.%s`):" % (eng, b["id"], lang), "", "```" + ("javascript" if lang == "js" else "python"), code.rstrip(), "```", ""]
    os.makedirs(os.path.join(FD, "repro", eng), exist_ok=True)
    open(os.path.join(FD, "repro", eng, "%s.%s" % (b["id"], lang)), "w").write(code)
    return L

def pr(c):
    n = sum(c.values())
    return "%d/%d (%.0f%%)" % (c.get("PASS", 0), n, 100 * c.get("PASS", 0) / n) if n else "-"

FAM = ["stats", "financial", "rounding", "date", "text", "numeric", "all"]
for eng, E in ENG.items():
    L = ["# %s: findings" % E["name"], "", "Repository: https://github.com/%s" % E["repo"], "",
         "Generated by `scripts/make_findings.py` from `findings/bugs.json`, `findings/verification/` and `results/`.", "",
         "## Pass rates", "", "Each cell is PASS / judged.  'claimed' = judged with the basis order of the engine's declared dialect (driver default); 'exact-first' = the same answers judged exact > openformula > excel-documented.", "",
         "| run | order | " + " | ".join(FAM) + " |", "|---|---|" + "---|" * len(FAM)]
    for run in E["runs"]:
        r = resc[run]
        claimed = r["dialect"] if r["dialect"] in ("excel", "openformula") else "own"
        L.append("| %s | claimed (%s) | " % (run, r["dialect"]) + " | ".join(pr(r["order_" + claimed].get(f, {})) for f in FAM) + " |")
        alt = "own" if claimed != "own" else "excel"
        L.append("| %s | %s | " % (run, "exact-first" if alt == "own" else "excel-first") + " | ".join(pr(r["order_" + alt].get(f, {})) for f in FAM) + " |")
    unsup = resc[E["runs"][-1]]["unsupported_functions"]
    ofonly = {"CHISQDIST", "CHISQINV", "LEGACY.CHIDIST", "LEGACY.CHIINV", "LEGACY.CHITEST", "LEGACY.FINV"}
    L += ["", "## (a) Unsupported functions", "",
          "Functions for which every judged case returned #NAME? (%d, excluding the OpenFormula-only names %s): %s" % (
              len([u for u in unsup if u not in ofonly]), ", ".join(sorted(ofonly & set(unsup))) or "none", ", ".join(u for u in unsup if u not in ofonly) or "none"), "",
          "## (b) Dialect and Excel-compatibility choices, contested points (not bugs)", ""]
    L += ["* " + d for d in E["dialect"]]
    s = json.load(open(os.path.join(ROOT, "results", E["runs"][-1] + ".summary.json")))
    L += ["* CONTESTED cases answered: %d; which candidate they matched: %s." % (s["counts"].get("CONTESTED", 0), ", ".join("%s %d" % kv for kv in sorted(s["contested_matched"].items()))),
          "* DIALECT_DIFF cases: %d." % s["counts"].get("DIALECT_DIFF", 0), "",
          "## (c) Candidate bugs", "",
          "Latest-release verification: " + E["latest"], "",
          "| id | status | severity | summary |", "|---|---|---|---|"]
    for b in owned(eng):
        L.append("| %s | %s | %s | %s |" % (b["id"], triage[b["id"]]["status"], b["severity"], esc(b["title"])))
    L.append("")
    for b in owned(eng):
        L += bug_section(eng, b)
    L += ["## Upstream AI policy", "", E["policy"], ""]
    open(os.path.join(FD, "%s.md" % eng), "w").write("\n".join(L) + "\n")

# ------------------------------------------------------------------ CLASSIFICATION.md
# Engines added in v1.1.0 (POI, excelize, ClosedXML), v1.2.0 (NPOI), v1.3.0 (Univer) and v1.4.0 (EPPlus) were triaged by hand: their findings/<engine>.md files are hand-written
# and their (c) rows come from findings/verification/added_engines.json (id, engine, status, severity, title, second, links).
added = json.load(open(os.path.join(FD, "verification", "added_engines.json")))
cnt = collections.Counter(t["status"] for t in triage.values()) + collections.Counter(b["status"] for b in added)
L = ["# Classification of non-PASS results", "",
     "Sixteen configurations of fourteen engines were run on all 2,233 cases (`results/SUMMARY.md`).  Every non-PASS result falls in one",
     "of three classes.  Only class (c) items that survived verification are called bugs.", "",
     "* **(a) Unsupported** - the engine returns #NAME? (function missing).  Listed per engine in `findings/<engine>.md`.",
     "  CHISQDIST, CHISQINV and LEGACY.* are OpenFormula-only names and are expected to be missing in Excel-dialect engines.",
     "* **(b) Dialect / Excel-compatibility choices and CONTESTED spec points** - never called bugs: DIALECT_DIFF rows, CONTESTED rows,",
     "  OpenFormula-only call forms (one-argument ROUND, FLOOR/CEILING with mode, 4-argument LOGNORMDIST ...), configuration choices,",
     "  and rows where the exact basis encodes an ODF reading that Excel does not share (listed below).",
     "* **(c) Candidate bugs** - a wrong value beyond tolerance, wrong error, exception, hang or crash for a supported function under the",
     "  engine's own claimed dialect, where (1) the expected value is the exact reference or Microsoft-documented behaviour, (2) at least",
     "  one other engine returns the expected value, (3) it reproduces through the engine's public API on a fresh install of the latest",
     "  release, and (4) the tracker was searched (read-only) for duplicates.", "",
     "## (c) Verified candidate bugs", "",
     "Status counts: " + ", ".join("%s %d" % kv for kv in sorted(cnt.items())) + ".  UNCONFIRMED items failed the second-engine test and are not reported upstream.", "",
     "| id | engine | status | severity | summary | second engine(s) with expected value |", "|---|---|---|---|---|---|"]
for b in bugs:
    others = sorted({e for x in second.get(b["id"], []) for e in x["others"]})
    t = triage[b["id"]]
    st = t["status"] + ((" " + " ".join("[%s](%s)" % (l.rstrip("/").split("/")[-1], l) for l in t["links"])) if t["links"] and t["status"] != "NEW" else "")
    L.append("| %s | %s | %s | %s | %s | %s |" % (b["id"], b["engine"], st, b["severity"], esc(b["title"]), ", ".join(others) or "-"))
for b in added:
    st = b["status"] + ((" " + " ".join("[%s](%s)" % (l.rstrip("/").split("/")[-1], l) for l in b["links"])) if b["links"] and b["status"] != "NEW" else "")
    L.append("| %s | %s | %s | %s | %s | %s |" % (b["id"], b["engine"], st, b["severity"], b["title"], b["second"] or "-"))
L += ["", "## (b) Rows where the exact basis and Excel legitimately differ (judged DIALECT or excluded, not bugs)", "",
      "| formula | exact basis (ODF reading) | Excel / engines | note |", "|---|---|---|---|",
      "| `FLOOR(-2.5,-2)` | -4 | -2 (Microsoft FLOOR example) | no excel-documented row exists for it yet: oracle gap, reported below |",
      "| `XNPV(0,...)` | plain sum | #NUM! (IronCalc source comment; formulas agrees) | Excel-compatibility choice |",
      "| `DAYS360(DATE(2011,2,28),DATE(2011,3,31))`, YEARFRAC basis 0 with Feb 28/29 | NASD February rule | 31 / 33 / 0.997 across engines | Excel's February handling is undocumented; not judged |",
      "| `DB(0,500,4,2)`, `CUMIPMT(...,61,...)` with end > nper, `CEILING(7,0)` | error / 0 | engines differ | Microsoft does not document these edges |",
      "| `TBILLEQ` for maturities > 182 days | Excel's long-bill formula | IronCalc and formulas use the short-bill formula | Microsoft documents only the short formula |",
      "| `SECOND(1/(24*60*60*2))` | 1 (round) | 0 in five engines | Excel's rounding of half seconds is undocumented |",
      "| `ROUND(0.49999999999999994,0)` | 0 | 1 in all engines | Excel works on 15 significant digits; treated as binary/decimal CONTESTED |", "",
      "## Remaining non-PASS rows not triaged as bugs", "",
      "* WRONG_VALUE rows with relative error below about 1e-9 (ERF/NORM/T-distribution approximations accurate to 1e-11 .. 1e-9): reported as",
      "  accuracy notes in the per-engine files only when large (IC-7, JSTAT-1).",
      "* OpenFormula-basis rows whose formulas carry spec typos (of.date.0028/0081/0083, of.financial.0438/0479/0481, of.stats.0773/0788/0845)",
      "  or whose data cells lose their date type: oracle issues, not engine issues.",
      "* Harness artefacts: formulas' compiled-function API receives single-cell references as values (text-in-reference rows);",
      "  UNICHAR(55296) crashes the py-rust harness when writing a lone surrogate (engine returns it; see FM-9); SocialCalc SUBSTITUTE hang",
      "  is caught by the worker watchdog and reported as ERROR.",
      "* Rows in families an engine barely implements (pycel, xlcalculator, SocialCalc): many WRONG_ERROR rows are argument-validation",
      "  differences on unsupported argument forms; only clear-cut ones were promoted to (c).", "",
      "## Oracle issues found while triaging (for the oracle owner)", "",
      "* Nine OpenFormula rows are malformed (spec typos: unclosed parentheses, a space before '(' that Excel rejects, '.' as array separator).",
      "* `FLOOR(-2.5,-2)`: add the Microsoft example (-2) as an excel-documented row so Excel-dialect engines are not judged against -4.",
      "* `MROUND(-2.5,-1)` is already contested between bases; `MROUND(2.5,1)` = 3 in both and was kept as a bug (FM-1).",
      "* Found while triaging POI, excelize and ClosedXML (v1.1.0): the OpenFormula VARA/VARPA expected values match no engine;",
      "  PERMUT(2,2) = 4, NOMINAL(1%,2) and a GAMMADIST density (0.000296) look wrong; the ASC(\"\u30a2\u30a4\u30a6\") spec example disagrees with",
      "  every engine that implements ASC; 23 OpenFormula rows that give #NAME? use a space before '(' or '.' as the array separator.",
      "* Found while triaging Univer (v1.3.0), corrected in the oracle in v1.3.1: the spec printed `BINOM.DIST.RANGE(8,0.2,3,7)` = 0.20307698",
      "  (exact sum 79328/390625 = 0.20307968, transposed digits) and `GAMMADIST(9,4,3,FALSE())` = 0.390661 (the density is 0.0746806026).",
      "  Both rows (of.stats.0593, of.stats.0697) now carry the exact values (`ERRATA` in `oracle/gen_openformula.py`, spec tolerance and",
      "  citation kept, spec value recorded in the row note); every engine that implements them returns the exact values and now passes.", ""]
open(os.path.join(FD, "CLASSIFICATION.md"), "w").write("\n".join(L) + "\n")
print("wrote", len(ENG), "engine files and CLASSIFICATION.md;", cnt)
