#!/usr/bin/env python3
"""Follow a few teachers a day on Bluesky, slowly and only real-looking accounts.

Finds recent English posts with teacher hashtags, keeps authors whose profile says they
teach or work in schools, and follows at most MAX_PER_RUN of them. Never unfollows,
never follows the same account twice. State: social/bluesky_followed.json.
Secrets: BLUESKY_HANDLE, BLUESKY_APP_PASSWORD. Usage: python3 bluesky_follow.py [--dry-run]
"""
import json, os, re, sys, time, datetime
from pathlib import Path

ROOT = Path(__file__).parent
STATE = ROOT / "social" / "bluesky_followed.json"
MAX_PER_RUN = 10
QUERIES = ["#edusky", "#teachers", "#mathsky", "#teachersky", "#lessonstudy", "#SEL", "#classroommanagement", "#elementaryteacher"]
EDU = re.compile(r"teach|educat|school|classroom|principal|maths?\b|math teacher|pedagog|curriculum|instructional|"
                 r"\bSEL\b|primary|elementary|kindergarten|EdD|lecturer|PGCE|\bNQT\b|\bECT\b|headteacher|SENCO|edtech",
                 re.I)
AVOID = re.compile(r"\bbot\b|onlyfans|nsfw|crypto|forex|follow ?back|f4f|giveaway", re.I)


def main():
    dry = "--dry-run" in sys.argv
    from atproto import Client
    client = Client()
    client.login(os.environ["BLUESKY_HANDLE"].strip().lstrip("@"), os.environ["BLUESKY_APP_PASSWORD"].strip())
    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {"followed": []}
    seen = {f["did"] for f in state["followed"]} | {client.me.did}

    candidates = {}
    for q in QUERIES:
        try:
            res = client.app.bsky.feed.search_posts(params={"q": q, "lang": "en", "sort": "latest", "limit": 50})
        except Exception as e:
            print(f"search {q} failed: {e}"); continue
        for post in res.posts:
            a = post.author
            if a.did in seen or a.did in candidates:
                continue
            if a.viewer and a.viewer.following:
                seen.add(a.did); continue
            candidates[a.did] = q

    picked = []
    dids = list(candidates)
    for i in range(0, len(dids), 25):
        profiles = client.app.bsky.actor.get_profiles(params={"actors": dids[i:i + 25]}).profiles
        for p in profiles:
            bio = f"{p.display_name or ''} {p.description or ''}"
            if (p.viewer and p.viewer.following) or not p.avatar or not p.description:
                continue
            if not EDU.search(bio) or AVOID.search(bio):
                continue
            if (p.posts_count or 0) < 20 or not (10 <= (p.followers_count or 0) <= 20000):
                continue
            if (p.follows_count or 0) > 5000:  # follow-for-follow accounts
                continue
            picked.append((p, candidates[p.did]))
            if len(picked) >= MAX_PER_RUN:
                break
        if len(picked) >= MAX_PER_RUN:
            break

    today = datetime.date.today().isoformat()
    for p, q in picked:
        print(f"follow @{p.handle} ({p.followers_count} followers, found via {q}): {(p.description or '')[:80]!r}")
        if dry:
            continue
        client.follow(p.did)
        state["followed"].append({"did": p.did, "handle": p.handle, "date": today, "via": q})
        time.sleep(3)
    if not dry:
        STATE.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(picked)} followed{' (dry run)' if dry else ''}")


if __name__ == "__main__":
    main()
