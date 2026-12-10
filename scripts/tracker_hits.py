#!/usr/bin/env python3
"""Print, per bug, the de-duplicated tracker hits found by tracker_search.py (for manual triage)."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bugs = json.load(open(os.path.join(ROOT, "findings", "bugs.json")))
cache = json.load(open(os.path.join(ROOT, "findings", "verification", "tracker_search.json")))
only = set(sys.argv[1:])
for b in bugs:
    if only and b["id"] not in only and b["engine"] not in only:
        continue
    hits = {}
    for q in b["search"]:
        for repo in [b["repo"]] + ([b["upstream"]] if b.get("upstream") else []):
            for kind in ("issues", "prs"):
                r = cache.get(f"{kind}|{repo}|{q}", [])
                if isinstance(r, dict):
                    print("  !! search error", repo, q, r); continue
                for h in r:
                    hits[h["url"]] = (kind[:-1] if kind == "issues" else "pr", h["state"], h["title"])
    print(f"== {b['id']} {b['title'][:90]}  [{len(hits)} hits]")
    for u, (k, s, t) in sorted(hits.items()):
        print(f"   {k:5} {s:6} {u.split('/')[-1]:>6} {t[:110]}")
