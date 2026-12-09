# The Japanese Classroom

English-language site about Japanese school practices for teachers outside Japan.

- `content/*.md` — articles (front matter: title, description, date, tag, minutes, kanji, short, printable, photo_query)
- `printables/*.html` — free printable pages
- `build.py` — builds `dist/` (pages, cover art, Pinterest pins, sitemap, RSS)
- `photos.py` — picks an Unsplash photo per article (needs the `UNSPLASH_ACCESS_KEY` secret)
- `.github/workflows/deploy.yml` — on every push to `main`: pick photos, build, publish to GitHub Pages
