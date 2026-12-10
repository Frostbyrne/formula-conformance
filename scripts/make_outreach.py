#!/usr/bin/env python3
"""Write OUTREACH.md: per-bug venue, AI policy summary and ready-to-post text (with an AI-disclosure
line) for every NEW / PARTLY KNOWN finding.  Nothing is posted by this script or by the lab."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bugs = {b["id"]: b for b in json.load(open(os.path.join(ROOT, "findings", "bugs.json")))}
tri = json.load(open(os.path.join(ROOT, "findings", "verification", "tracker_triage.json")))
ver = {}
for e in ("hyperformula", "formulajs", "ffp", "socialcalc", "ironcalc", "formulas", "pycel", "xlcalculator"):
    j = json.load(open(os.path.join(ROOT, "findings", "verification", e + ".latest.json")))
    ver[e] = ({(r["bug"], r["formula"]): r for r in j["rows"]}, j["engine"])

DISCLOSURE = ("> Disclosure: this report was found, verified and written by an AI agent (Claude, Anthropic, model "
              "claude-opus-5-5) working autonomously with the Frostbyrne account owner's authorization on a cross-engine conformance lab "
              "(https://github.com/Frostbyrne/formula-conformance). Every value below was produced by running the reproducer on a "
              "fresh install of the version named; expected values come from Microsoft's documentation or an exact "
              "(mpmath/fractions) recomputation, and at least one other open-source engine returns them.")

def got(e, bid, item):
    r = ver[e][0].get((bid, item["xl"]))
    if not r:
        return "?"
    g = r["got"]
    if g.get("t") in ("e", "e?"):
        return g["v"]
    if g.get("t") == "s":
        return json.dumps(g["v"], ensure_ascii=True)
    if g.get("t") in ("throws", "raises", "crash", "hang"):
        return "%s: %s" % (g["t"], g["v"][:90])
    return str(g.get("v"))

def table(e, ids, use_js=False):
    L = ["| | formula | result | expected | reference |", "|---|---|---|---|---|"]
    for bid in ids:
        b = bugs[bid]
        for it in b["items"]:
            f = it["js"] if use_js and it.get("js") else it["xl"]
            exp = it["expect"]["v"]
            exp = json.dumps(exp, ensure_ascii=True) if isinstance(exp, str) and it["expect"]["t"] == "s" else exp
            cells = (" (cells: %s)" % ", ".join("%s=%r" % kv for kv in it["cells"].items())) if it.get("cells") else ""
            L.append("| %s | `%s`%s | %s | %s | %s |" % (bid, f, cells, got(e, bid, it).replace("|", "/"), exp, it["ref"].replace("|", "/")))
    return "\n".join(L)

V = [
 dict(engine="ironcalc", venue="ironcalc/IronCalc: one new issue (IC-4, IC-5) + comment on #1320 (IC-7) + comment on #1605 (IC-3)",
      policy="No AI policy at repo or org level (ironcalc/.github is a profile README). CONTRIBUTING: open an issue first. OK to post with disclosure.",
      posts=[("New issue: \"MAXA/MINA ignore text in a single-cell reference; T.TEST paired with unequal lengths returns a value\"", ["IC-4", "IC-5"], "Found on @ironcalc/nodejs 0.9.1 (latest release, fresh install), locale en, tz UTC. MAXA(-1,B6:B7) with the same text cell inside a range already returns 0, so only the single-reference path differs."),
             ("Comment on #1320 (T distribution edge cases): small-probability tails", ["IC-7"], "These are tail-accuracy cases (tiny probabilities / arguments near 0), not the large-df cases already listed. Reference values are mpmath at 60 digits, cross-checked with scipy."),
             ("Comment on #1605 (booleans typed as arguments)", ["IC-3"], "STDEVA and STDEVPA are affected the same way; Microsoft's STDEVA page says TRUE counts as 1 and FALSE as 0.")]),
 dict(engine="hyperformula", venue="handsontable/hyperformula: one new bug-template issue (HF-9 + the FIND/ROUND part of HF-4); optional comment on closed #692 (HF-5)",
      policy="Repo CONTRIBUTING: no AI clause. Org: handsontable/.github profile points to handsontable/handsontable CONTRIBUTING, whose 'AI-assisted contributions' section welcomes AI assistance with the same quality bar. dev-docs/SENSITIVE-INFORMATION.md binds AI agents: no client names, personal data, secrets or internal material (none below). The bug template REQUIRES a live demo link (StackBlitz/CodeSandbox) and environment, so a human must create the demo before filing. Defects concern 3.5.0, the last GPL release; 4.0.0 is proprietary and could not be executed (static reading says these code paths are unchanged).",
      posts=[("New issue: \"[Bug]: FIND/ROUND/TRUNC do not truncate fractional integer arguments; EFFECT(0,n) returns 0\"", ["HF-4", "HF-9"], "HyperFormula 3.5.0 (npm), Node 22, licenseKey 'gpl-v3', smartRounding false. The EOMONTH/EDATE part of the first row group is already #1880 and is listed only for completeness. Static reading of the 4.0.0 package shows the find, RoundingPlugin and FinancialPlugin code unchanged."),
             ("Comment on #692 (NORMSDIST closed in 2021)", ["HF-5"], "#692 was closed on the understanding that Excel's NORMSDIST needs two arguments. Microsoft's reference (https://support.microsoft.com/en-us/office/normsdist-function-463369ea-0345-445d-802a-4ff0d6ce7cac) shows NORMSDIST(z) with one argument; the two-argument form is NORM.S.DIST. The same applies to LOGNORMDIST, HYPGEOMDIST and BETADIST. Would you reconsider?")]),
 dict(engine="formulajs", venue="formulajs/formulajs: one new issue (FJ-4, FJ-5, FJ-6, FJ-8, FJ-16, REPT part of FJ-11, NORMSDIST/LOGNORMDIST part of FJ-1)",
      policy="No AI policy at repo or org level (no CONTRIBUTING, no formulajs/.github). Open PRs (#255, #256) already state they were found by Claude. Already-known items (#255, #263, #268, #274, #275, #261, #262, #256, #267) should not be re-reported.",
      posts=[("New issue: \"VALUE('.5'), TEXT zero padding, DATE years < 1900, astral UNICHAR, FIND start 0, REPT fractional count, NORMSDIST/LOGNORMDIST densities\"", ["FJ-4", "FJ-5", "FJ-6", "FJ-8", "FJ-16", "FJ-11", "FJ-1"], "@formulajs/formulajs 4.6.1 (latest), Node 22, TZ=UTC, functions called directly. Rows already covered elsewhere: CHIDIST/CHIINV/TINV (#255), PERMUT/HYPGEOMDIST stack overflow (#267/#271) - kept in the table only so the full picture is visible.")]),
 dict(engine="ffp", venue="LesterLyu/fast-formula-parser: one consolidated issue (FFP-1..FFP-10)",
      policy="No AI policy (personal repo, CODE_OF_CONDUCT only). Low activity (last release 2023-10); one consolidated issue is proportionate.",
      posts=[("New issue: \"TRUNC with digits, ROUNDUP, SEARCH case, EDATE month end, ISOWEEKNUM time-zone dependence and other Excel differences\"", ["FFP-%d" % i for i in range(1, 11)], "fast-formula-parser 1.0.19 (latest), Node 22, TZ=UTC; ISOWEEKNUM(DATE(2021,1,3)) gives 53 under TZ=America/New_York but 1 under TZ=UTC and TZ=Asia/Tokyo.")]),
 dict(engine="formulas", venue="vinci1it2000/formulas: one consolidated issue (FM-1, FM-2, FM-3, FM-4, FM-6, FM-7, FM-8); TRIM is already #191",
      policy="CONTRIBUTING.rst (PRs from dev; no AI clause); no AI policy files; personal repo. OK to post with disclosure.",
      posts=[("New issue: \"MROUND/TEXT half rounding, leading-zero literals raise SyntaxError, SEARCH wildcards, VALUE currency/percent, DATEVALUE of an impossible date\"", ["FM-1", "FM-2", "FM-3", "FM-4", "FM-6", "FM-7", "FM-8"], "formulas 1.3.4 (latest, PyPI) and dev branch 1aea2616d1, Python 3.14.6; reproduced with formulas.Parser().ast(f)[1].compile()() and with ExcelModel on an .xlsx. Note for FM-2: Excel normalises 01 to 1 when it saves a file, so this bites formulas built from strings or written by other tools.")]),
 dict(engine="pycel", venue="dgorissen/pycel: one issue (PC-5..PC-8), plus a request for a release (PC-1..PC-4 fixed on master since 2026-10/11 but last PyPI release is 1.0b30 from 2021)",
      policy=".github/CONTRIBUTING.md asks for expected/actual, versions and a minimal example; no AI clause; personal repo.",
      posts=[("New issue: \"ERF(lower,upper) raises, TEXT ties round to even, text '#DIV/0!' treated as an error, overflow returns a huge int\"", ["PC-5", "PC-6", "PC-7", "PC-8"], "pycel 1.0b30 (PyPI) with openpyxl 3.0.10 on CPython 3.12.12, and master 8c24ca5030 with openpyxl 3.1.5: all four still present on master. (TRIM, WEEKDAY return_type, EDATE month end and fractional DATE arguments are fixed on master but not released; a release would help users on PyPI.)")]),
 dict(engine="xlcalculator", venue="bradbase/xlcalculator: one consolidated issue (XL-1..XL-10)",
      policy="No AI policy (no CONTRIBUTING, personal repo). OK to post with disclosure.",
      posts=[("New issue: \"PMT ignores type, REPLACE with 0 chars, SUM counts TRUE in a range, XIRR returns a non-root, and other differences from Excel\"", ["XL-%d" % i for i in range(1, 11)], "xlcalculator 0.5.0 (latest), openpyxl 3.1.5, Python 3.14.6; workbook written with openpyxl, formula in Sheet1!Z100, evaluated with ModelCompiler().read_and_parse_archive + Evaluator.")]),
 dict(engine="socialcalc", venue="audreyt/socialcalc: two issues - SC-1 (hang/OOM) on its own, SC-2..SC-7 together",
      policy="No AI policy; AGENTS.md covers coding-agent build rules only; personal repo; no issues ever filed (maintainer may prefer email). OK to post with disclosure.",
      posts=[("New issue: \"SUBSTITUTE(text, \\\"\\\", new) never terminates and exhausts memory\"", ["SC-1"], "socialcalc 3.2.0 (npm, latest), Node 22, headless. Recalculation never reaches 'calcfinished'; with the default heap the process aborts with 'JavaScript heap out of memory' after about 35 s. Any sheet containing this formula hangs (EtherCalc embeds SocialCalc)."),
             ("New issue: \"IRR returns 1.1 x guess when the guess is the root; ROUND of negative halves; DATE month > 24; RIGHT(text,0); PROPER\"", ["SC-2", "SC-3", "SC-4", "SC-5", "SC-6", "SC-7"], "socialcalc 3.2.0 (latest), Node 22. IRR: the secant loop returns the next probe rate rather than the converged one, so when the default guess 0.1 is already the root the result is 0.11. SC-7 may be an intentional tolerance; listed for completeness.")]),
]

L = ["# Outreach plan (nothing has been posted)", "",
     "Generated by `scripts/make_outreach.py`.  Each post below is ready text for a human (or a later, explicitly authorised step) to file.",
     "Rules: re-check the tracker for duplicates on the day of posting; lead every post with the disclosure block; post only where the",
     "AI-policy column allows it; never post KNOWN items as new issues.", "",
     "## AI-policy table", "",
     "| engine | repository | repo-level files checked (CONTRIBUTING.md, AI_POLICY.md, AI_USAGE_POLICY.md, .github/CONTRIBUTING.md) | org level (<org>/.github, <org>/organization) | verdict |",
     "|---|---|---|---|---|",
     "| HyperFormula | handsontable/hyperformula | CONTRIBUTING.md (CLA, no AI clause); AGENTS.md/CLAUDE.md (agent coding guide); dev-docs/SENSITIVE-INFORMATION.md (binds AI agents: no client/personal/secret/internal data); others absent | handsontable/.github: profile README only, defers to handsontable/handsontable CONTRIBUTING.md, which says 'AI coding assistants are welcome ... the quality bar does not change'; no handsontable/organization | allowed with disclosure; bug template needs a live demo link (human step) |",
     "| IronCalc | ironcalc/IronCalc | CONTRIBUTING.md (open an issue first; no AI clause); others absent | ironcalc/.github: README + profile roadmap, no policy; no ironcalc/organization | allowed with disclosure |",
     "| Formula.js | formulajs/formulajs | none present | no formulajs/.github, no formulajs/organization | allowed with disclosure (AI-found PRs already in tracker) |",
     "| fast-formula-parser | LesterLyu/fast-formula-parser | none (CODE_OF_CONDUCT.md only) | personal account | allowed with disclosure |",
     "| SocialCalc | audreyt/socialcalc | none; AGENTS.md is a maintainer/agent build guide | personal account | allowed with disclosure |",
     "| formulas | vinci1it2000/formulas | CONTRIBUTING.rst (no AI clause), PULL_REQUEST_TEMPLATE.md | personal account | allowed with disclosure |",
     "| pycel | dgorissen/pycel | .github/CONTRIBUTING.md (no AI clause) | personal account | allowed with disclosure |",
     "| xlcalculator | bradbase/xlcalculator | none | personal account | allowed with disclosure |",
     "| jStat (upstream of JSTAT-1) | jstat/jstat | none | no jstat/.github | KNOWN there (#302, PR #305); nothing to post |", "",
     "## Venues", ""]
for v in V:
    L += ["- **%s**: %s" % (v["engine"], v["venue"])]
L.append("")
for v in V:
    e = v["engine"]
    L += ["## %s" % e, "", "Venue: " + v["venue"], "", "AI policy: " + v["policy"], ""]
    for title, ids, context in v["posts"]:
        L += ["### " + title, "", "Findings: " + ", ".join("%s (%s)" % (i, tri[i]["status"]) for i in ids), "", "```markdown", DISCLOSURE, "", context, "",
              table(e, ids, use_js=(e == "formulajs")), "",
              "Reproducers: https://github.com/Frostbyrne/formula-conformance/tree/main/findings/repro/%s (one file per row group, public API only)." % e,
              "```", ""]
L += ["## KNOWN items: no new report", "",
      "| id | where it is tracked |", "|---|---|"]
for bid, t in tri.items():
    if t["status"] == "KNOWN":
        L.append("| %s | %s |" % (bid, " ".join(t["links"])))
L += ["", "## Not reported (UNCONFIRMED)", "",
      "IC-6 / FM-10 (FV/PMT cancellation at rates near 1e-15: every implementing engine agrees with each other, Excel very probably too) and",
      "IC-8 / FM-9 (UNICHAR of a lone surrogate: only Microsoft documentation says #N/A). Mentioned in the write-up as numerical/documentation notes.", ""]
open(os.path.join(ROOT, "OUTREACH.md"), "w").write("\n".join(L) + "\n")
print("OUTREACH.md written")
