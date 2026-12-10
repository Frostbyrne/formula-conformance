#!/usr/bin/env python3
"""Read-only duplicate search: for each bug in findings/bugs.json run `gh search issues`
(issues and PRs, open and closed) on the engine's repository for each keyword, and store
the hits in findings/verification/tracker_search.json.  Throttled to stay under the
GitHub search rate limit.  Nothing is posted."""
import json, os, subprocess, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bugs = json.load(open(os.path.join(ROOT, "findings", "bugs.json")))
outp = os.path.join(ROOT, "findings", "verification", "tracker_search.json")
cache = json.load(open(outp)) if os.path.exists(outp) else {}
def search(repo, q, kind):
    key = f"{kind}|{repo}|{q}"
    if key in cache:
        return cache[key]
    for attempt in range(3):
        r = subprocess.run(["gh", "search", kind, "--repo", repo, q, "--limit", "30",
                            "--json", "number,title,state,url,createdAt"], capture_output=True, text=True)
        if r.returncode == 0:
            cache[key] = json.loads(r.stdout or "[]")
            break
        time.sleep(30)
    else:
        cache[key] = {"error": r.stderr.strip()[:200]}
    json.dump(cache, open(outp, "w"), indent=0)
    time.sleep(2.2)
    return cache[key]
extra = [("jstat/jstat", q) for q in ["inv", "normal inv", "erf", "precision", "accuracy", "tail"]]
pairs = []
for b in bugs:
    for q in b["search"]:
        pairs.append((b["repo"], q))
        if b.get("upstream"):
            pairs.append((b["upstream"], q))
pairs += extra
seen = set()
for repo, q in pairs:
    if (repo, q) in seen:
        continue
    seen.add((repo, q))
    for kind in ("issues", "prs"):
        search(repo, q, kind)
print(len(cache), "queries cached")
