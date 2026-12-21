# The Japanese Classroom

English-language site about Japanese school practices for teachers outside Japan.

- `content/*.md` — articles (front matter: title, description, date, tag, minutes, kanji, short, printable, photo_query)
- `printables/*.html` — free printable pages
- `build.py` — builds `dist/` (pages, cover art, Pinterest pins, sitemap, RSS)
- `photos.py` — picks an Unsplash photo per article (needs the `UNSPLASH_ACCESS_KEY` secret)
- `bluesky.py` + `.github/workflows/bluesky.yml` — posts one article a day to Bluesky (22:07 JST), oldest unposted first; texts in `social/bluesky_posts.json` (new articles fall back to title + description), what was posted in `social/bluesky_posted.json`. Secrets: `BLUESKY_HANDLE`, `BLUESKY_APP_PASSWORD`. Same run: `bluesky_follow.py` follows up to 10 teachers a day found through teacher hashtags (never unfollows; list in `social/bluesky_followed.json`)
- `.github/workflows/deploy.yml` — on every push to `main`: pick photos, build, publish to GitHub Pages
