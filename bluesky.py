#!/usr/bin/env python3
"""Post one article a run to Bluesky, oldest unposted first.

Text: social/bluesky_posts.json ({"slug", "text"}) if the article has an entry there,
otherwise built from the article's front matter (short title + description + hashtag).
The link goes in a card (title, description, landscape card image), so it is always the direct site URL.
State: social/bluesky_posted.json. Secrets: BLUESKY_HANDLE, BLUESKY_APP_PASSWORD.
Usage: python3 bluesky.py [--dry-run] [--slug SLUG] [--replace]
--replace deletes the earlier post of that slug (made by this bot) before posting it again.
"""
import io, json, os, re, sys, datetime, urllib.request
from pathlib import Path

ROOT = Path(__file__).parent
BASE = "https://infolocaleducation.github.io/japanese-classroom"
POSTS, STATE = ROOT / "social" / "bluesky_posts.json", ROOT / "social" / "bluesky_posted.json"
LIMIT = 300  # Bluesky's limit, in characters


def front_matter(path):
    m = re.match(r"---\n(.*?)\n---\n", path.read_text(encoding="utf-8"), re.S)
    meta = dict(line.split(": ", 1) for line in m.group(1).splitlines() if ": " in line)
    meta["slug"] = path.stem
    return meta


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "japanese-classroom-bot"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def default_text(meta):
    tag = "#" + re.sub(r"[^A-Za-z0-9]", "", meta.get("tag", "teachers")) if meta.get("tag") else ""
    text = f"{meta.get('short') or meta['title']}\n\n{meta['description']}"
    tail = f"\n\n{tag} #teachers" if tag and tag.lower() != "#teachers" else "\n\n#teachers"
    if len(text) + len(tail) > LIMIT:
        text = text[: LIMIT - len(tail) - 1].rsplit(" ", 1)[0] + "…"
    return text + tail


def thumb_bytes(slug):
    """Landscape card image (1200x630) as JPEG under Bluesky's ~1 MB blob limit."""
    from PIL import Image
    try:
        raw = fetch(f"{BASE}/cards/{slug}.png")
    except Exception as e:
        print(f"no card image for {slug}: {e}")
        return None
    img = Image.open(io.BytesIO(raw)).convert("RGB")
    img.thumbnail((1200, 1200))
    out = io.BytesIO()
    img.save(out, "JPEG", quality=85)
    return out.getvalue()


def rich_text(text):
    from atproto import client_utils
    tb = client_utils.TextBuilder()
    for part in re.split(r"(#[A-Za-z][A-Za-z0-9_]*)", text):
        if part.startswith("#") and len(part) > 1:
            tb.tag(part, part[1:])
        elif part:
            tb.text(part)
    return tb


def main():
    dry = "--dry-run" in sys.argv
    replace = "--replace" in sys.argv
    only = sys.argv[sys.argv.index("--slug") + 1] if "--slug" in sys.argv else None
    custom = {p["slug"]: p["text"] for p in json.loads(POSTS.read_text(encoding="utf-8"))}
    order = [p["slug"] for p in json.loads(POSTS.read_text(encoding="utf-8"))]
    state = json.loads(STATE.read_text(encoding="utf-8"))
    done = {p["slug"] for p in state["posted"]}
    today = datetime.date.today().isoformat()

    articles = {p.stem: front_matter(p) for p in (ROOT / "content").glob("*.md")}
    # queue: the drafted posts in their order, then newer articles by date
    rest = sorted((s for s in articles if s not in order), key=lambda s: articles[s].get("date", ""))
    queue = [s for s in order + rest if s in articles and s not in done and articles[s].get("date", "") <= today]
    if only:
        queue = [only] if only in articles else []
    elif replace:
        sys.exit("--replace needs --slug")
    if not queue:
        print("nothing to post"); return

    slug = queue[0]
    meta = articles[slug]
    url = f"{BASE}/{slug}.html"
    fetch(url)  # raises if the page is not live yet, so nothing broken gets posted
    text = custom.get(slug) or default_text(meta)
    assert len(text) <= LIMIT, f"{slug}: text is {len(text)} characters"
    assert "google.com/url" not in text
    print(f"posting {slug} ({len(text)} chars)\n{text}\n-> {url}")
    if dry:
        return

    from atproto import Client, models
    client = Client()
    client.login(os.environ["BLUESKY_HANDLE"].strip().lstrip("@"), os.environ["BLUESKY_APP_PASSWORD"].strip())
    if replace:
        for old in [p for p in state["posted"] if p["slug"] == slug]:
            rkey = old["post"].rstrip("/").rsplit("/", 1)[-1]
            client.delete_post(old.get("uri") or f"at://{client.me.did}/app.bsky.feed.post/{rkey}")
            state["posted"].remove(old)
            print(f"deleted earlier post: {old['post']}")
    thumb = thumb_bytes(slug)
    blob = client.upload_blob(thumb).blob if thumb else None
    card = models.AppBskyEmbedExternal.Main(external=models.AppBskyEmbedExternal.External(
        uri=url, title=meta["title"], description=meta["description"], thumb=blob))
    res = client.send_post(text=rich_text(text), embed=card, langs=["en"])
    web = f"https://bsky.app/profile/{client.me.handle}/post/{res.uri.rsplit('/', 1)[-1]}"
    state["posted"].append({"slug": slug, "date": today, "post": web, "uri": res.uri})
    STATE.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"posted: {web}")


if __name__ == "__main__":
    main()
