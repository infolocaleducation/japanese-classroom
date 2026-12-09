#!/usr/bin/env python3
"""Pick one Unsplash photo per article and record it in photos.json.

Runs in GitHub Actions with the secret UNSPLASH_ACCESS_KEY. For each article whose front matter has
`photo_query:` and no entry yet in photos.json, it searches Unsplash, keeps the first landscape result,
and triggers the photo's download endpoint (required by the Unsplash API guidelines).
Images are hotlinked from images.unsplash.com, and the photographer is credited under the photo.
"""
import json, os, re, sys, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).parent
STORE = ROOT / "photos.json"
KEY = os.environ.get("UNSPLASH_ACCESS_KEY")
UTM = "utm_source=japanese_classroom_site&utm_medium=referral"

def api(url):
    req = urllib.request.Request(url, headers={"Authorization": f"Client-ID {KEY}", "Accept-Version": "v1"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)

def main():
    if not KEY:
        print("UNSPLASH_ACCESS_KEY not set; skipping photos"); return
    store = json.loads(STORE.read_text()) if STORE.exists() else {}
    for md in sorted((ROOT / "content").glob("*.md")):
        m = re.search(r"^photo_query: (.+)$", md.read_text(encoding="utf-8"), re.M)
        if not m or md.stem in store: continue
        q = urllib.parse.quote(m.group(1).strip())
        res = api(f"https://api.unsplash.com/search/photos?query={q}&orientation=landscape&per_page=5&content_filter=high")
        if not res.get("results"):
            print(f"no photo for {md.stem}"); continue
        p = res["results"][0]
        api(p["links"]["download_location"])  # count the use, as the guidelines require
        store[md.stem] = {
            "url": p["urls"]["regular"], "alt": p.get("alt_description") or "",
            "name": p["user"]["name"], "profile": f'{p["user"]["links"]["html"]}?{UTM}',
            "unsplash": f"https://unsplash.com/?{UTM}", "color": p.get("color", "#ddd"),
        }
        print(f"photo for {md.stem}: {p['user']['name']}")
    STORE.write_text(json.dumps(store, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
