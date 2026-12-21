#!/usr/bin/env python3
"""Static site builder for The Japanese Classroom.

content/*.md      articles with front matter (title, description, date, tag, minutes, kanji, icon, short, printable)
printables/*.html printable pages (body fragments)
-> dist/: pages, cover art (inline SVG), Pinterest pins (dist/pins/*.png), sitemap.xml, robots.txt, feed.xml
Usage: python3 build.py [--base https://example.com] [--no-pins]
"""
import html, json, os, re, sys, shutil, subprocess
from pathlib import Path
import markdown
from covers import cover

ROOT = Path(__file__).parent
CONTENT, DIST = ROOT / "content", ROOT / "dist"
SITE = "The Japanese Classroom"
TAGLINE = "Japanese classroom routines, explained for teachers everywhere."
BASE = sys.argv[sys.argv.index("--base") + 1].rstrip("/") if "--base" in sys.argv else "https://example.com"
AUTHOR = {"name": "Isamu Kita", "initials": "IK",
          "bio": "Educator in Tagawa, Fukuoka. Taught at a Japanese public elementary school from 2018 and a public high school from 2021, and runs Local Education, a nonprofit for community-based learning."}
TOPICS = ["Routines", "Tokkatsu", "School lunch", "Daily routines"]
CONF = json.loads((ROOT / "site.json").read_text()) if (ROOT / "site.json").exists() else {}

def signup(context="home"):
    fid = CONF.get("kit_form_id", "").strip()
    head = {"home": "Get a free printable every month",
            "article": "Liked this? Get the next guide and a free printable by email",
            "printable": "Want more templates like this one?"}[context]
    if fid:
        form = (f'<form class="su-form" action="https://app.convertkit.com/forms/{esc(fid)}/subscriptions" method="post">'
                '<label class="sr" for="su-email">Email address</label>'
                '<input id="su-email" type="email" name="email_address" required placeholder="you@school.org" autocomplete="email">'
                '<button class="btn" type="submit">Send me the printables</button></form>')
    else:
        form = '<p class="su-soon">Email sign-up opens soon.</p>'
    return (f'<aside class="signup"{' id="newsletter"' if context == "home" else ""}><div><p class="kicker">Free for teachers</p><h2>{head}</h2>'
            '<p>One short email a month: a new guide to a Japanese classroom practice and a printable you can use straight away. Unsubscribe any time.</p></div>'
            f'<div>{form}<p class="su-fine">We only use your email to send these letters. See our <a href="privacy.html">privacy policy</a>.</p></div></aside>')

# Contact address comes from the CONTACT_EMAIL environment variable (a GitHub Actions variable), not from this file.
_CFT = CONF.get("cf_beacon_token", "").strip()
# Visiting any page with ?me=1 marks this browser as the owner's and stops counting it; ?me=0 counts it again.
ANALYTICS = ("<script>(function(){try{var q=new URLSearchParams(location.search).get('me');"
             "if(q==='1')localStorage.setItem('jc_owner','1');if(q==='0')localStorage.removeItem('jc_owner');"
             "if(localStorage.getItem('jc_owner')==='1')return;}catch(e){}"
             "var s=document.createElement('script');s.defer=true;s.src='https://static.cloudflareinsights.com/beacon.min.js';"
             f"s.setAttribute('data-cf-beacon','{{\"token\": \"{_CFT}\"}}');document.head.appendChild(s);}})();</script>") if _CFT else ""
_CONTACT = os.environ.get("CONTACT_EMAIL", "").strip()
CONTACT_LINE = f"email us at {html.escape(_CONTACT)}" if _CONTACT else "reply to any of our emails and we will delete it"
CONTACT_SHORT = html.escape(_CONTACT) if _CONTACT else "To reach us, reply to any of our emails."

# Printables registry: printables/index.json maps a page key to {"title", "description"}; each key has printables/<key>.html
_PR = json.loads((ROOT / "printables" / "index.json").read_text(encoding="utf-8")) if (ROOT / "printables" / "index.json").exists() else {}
PRINTABLES = {k: (v["title"], v["description"]) for k, v in _PR.items()}

def esc(s): return html.escape(str(s), quote=True)

def parse(path):
    m = re.match(r"---\n(.*?)\n---\n(.*)", path.read_text(encoding="utf-8"), re.S)
    meta = dict(line.split(": ", 1) for line in m.group(1).splitlines() if ": " in line)
    meta["slug"] = path.stem
    body = markdown.markdown(m.group(2), extensions=["tables"])
    toc = []
    def anchor(mt):
        text = re.sub("<.*?>", "", mt.group(1)); aid = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
        toc.append((aid, text)); return f'<h2 id="{aid}">{mt.group(1)}</h2>'
    meta["body"] = re.sub(r"<h2>(.*?)</h2>", anchor, body)
    meta["toc"] = [t for t in toc if t[1] != "Sources"]
    return meta

def page(title, desc, body, canonical, extra_head="", image="", og_type="article"):
    image = image or "img/classroom/classroom-evening.jpg"
    og_img = (f'<meta property="og:image" content="{BASE}/{image}"><meta property="og:url" content="{canonical}">'
              f'<meta property="og:site_name" content="{SITE}"><meta name="twitter:card" content="summary_large_image">'
              f'<meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc)}">'
              f'<meta name="twitter:image" content="{BASE}/{image}">')
    nav = '<a href="index.html#articles">Articles</a>' 
    return f"""<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="claude:search" content="An English-language magazine-style website for teachers outside Japan about Japanese classroom routines such as class meetings, student cleaning and school lunch duty. Readers browse illustrated article cards by topic, read practical guides with sources, and print free classroom templates. Chalkboard-green illustrations with chalk-yellow accents; a teaching blog or resource site.">
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:type" content="{og_type}">{og_img}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter:wght@400;500;600&family=Shippori+Mincho+B1:wght@600;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css">
<link rel="icon" href="favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png">
<link rel="icon" type="image/png" sizes="192x192" href="icon-192.png"><link rel="apple-touch-icon" href="apple-touch-icon.png">
<meta name="p:domain_verify" content="089151b3c5eb1de908f35ae2b0270361">
<link rel="alternate" type="application/rss+xml" title="{SITE}" href="feed.xml">
{extra_head}{ANALYTICS}</head><body>
<header class="top"><a class="brand" href="index.html"><span class="mark" aria-hidden="true">教</span><span>The Japanese <i>Classroom</i></span></a>
<nav class="scroll">{nav}<a class="free" href="index.html#printables">Free printables</a><a href="index.html#newsletter">Newsletter</a><a href="about.html">About</a></nav></header>
{body}
<footer class="foot"><div><strong>{SITE}</strong><p>{TAGLINE} Every article lists its sources; if you spot an error, tell us and we will fix it.</p></div>
<nav><a href="index.html">Home</a><a href="index.html#printables">Free printables</a><a href="about.html">About</a><a href="privacy.html">Privacy</a><a href="feed.xml">RSS</a></nav></footer>
</body></html>"""

def card(p, big=False):
    return f"""<a class="card{' big' if big else ''}" href="{p['slug']}.html" data-topic="{esc(p['tag'])}"><div class="art">{cover(p)}</div>
<div class="txt"><div class="tags"><span class="tag">{esc(p['tag'])}</span>{'<span class="tag free">Free printable</span>' if p.get('printable') else ''}</div>
<h3>{esc(p['title'])}</h3>{f"<p>{esc(p['description'])}</p>" if big else ''}<span class="more">{p['minutes']} min read</span></div></a>"""

def author_box(short=False):
    a = AUTHOR
    return f"""<div class="author{' short' if short else ''}"><img class="avatar" src="img/isamu-kita-face.jpg" alt="{a['name']}" width="120" height="120"><div><b>{a['name']}</b>{'' if short else f"<p>{esc(a['bio'])}</p>"}</div></div>"""

def printable_box(key):
    t, d = PRINTABLES[key]
    return f"""<aside class="getit"><div><span class="tag free">Free printable</span><b>{t}</b><p>{d}</p></div><a class="btn" href="{key}.html">Get the template</a></aside>"""

def build(pins=True):
    if DIST.exists(): shutil.rmtree(DIST)
    (DIST / "pins").mkdir(parents=True)
    shutil.copy(ROOT / "style.css", DIST / "style.css"); shutil.copytree(ROOT / "img", DIST / "img")
    for f in ["favicon.ico", "favicon-32.png", "icon-192.png", "apple-touch-icon.png"]:
        shutil.copy(ROOT / f, DIST / f)
    for f in list(ROOT.glob("google*.html")) + list(ROOT.glob("llms.txt")):  # search engine verification, AI guide
        shutil.copy(f, DIST / f.name)
    photos = json.loads((ROOT / "photos.json").read_text()) if (ROOT / "photos.json").exists() else {}
    posts = sorted((parse(p) for p in CONTENT.glob("*.md")), key=lambda p: (p["date"], p["title"]), reverse=True)

    for p in posts:
        ld = json.dumps({"@context": "https://schema.org", "@type": "Article", "headline": p["title"], "description": p["description"],
                         "datePublished": p["date"], "dateModified": p.get("updated", p["date"]),
                         "image": f"{BASE}/pins/{p['slug']}.png", "mainEntityOfPage": f"{BASE}/{p['slug']}.html", "inLanguage": "en",
                         "author": {"@type": "Person", "name": AUTHOR["name"], "url": f"{BASE}/about.html", "jobTitle": "Teacher",
                                    "worksFor": {"@type": "Organization", "name": "Local Education"}},
                         "publisher": {"@type": "Organization", "name": SITE, "logo": {"@type": "ImageObject", "url": f"{BASE}/icon-192.png"}}})
        toc = "".join(f'<a href="#{i}">{esc(t)}</a>' for i, t in p["toc"])
        related = "".join(card(q) for q in posts if q is not p)[:99999]
        pb = printable_box(p["printable"]) if p.get("printable") else ""
        ph = photos.get(p["slug"])
        if p.get("photo"):
            fig = (f'<figure class="photo"><img src="{esc(p["photo"])}" alt="{esc(p.get("photo_alt",""))}" loading="lazy">'
                   f'<figcaption>{esc(p.get("photo_caption",""))} Photo: {AUTHOR["name"]}.</figcaption></figure>')
            p["body"] = p["body"].replace("</p>", "</p>" + fig, 1)
        elif ph:
            fig = (f'<figure class="photo"><img src="{esc(ph["url"])}" alt="{esc(ph["alt"])}" loading="lazy" style="background:{esc(ph["color"])}">'
                   f'<figcaption>Photo by <a href="{esc(ph["profile"])}">{esc(ph["name"])}</a> on <a href="{esc(ph["unsplash"])}">Unsplash</a></figcaption></figure>')
            p["body"] = p["body"].replace("</p>", "</p>" + fig, 1)
        body = f"""<main class="article"><div class="head band"><p class="meta"><span class="tag">{esc(p['tag'])}</span>{p['minutes']} min read · {p['date']}</p>
<h1>{esc(p['title'])}</h1><p class="lede">{esc(p['description'])}</p>{author_box(short=True)}</div>
<div class="hero-art">{cover(p)}</div>
<div class="band body"><nav class="toc"><b>In this article</b>{toc}</nav>
<div class="prose">{pb}{p['body']}{pb}{author_box()}
{signup("article")}
<p class="pinit">Saving ideas on Pinterest? <a href="pins/{p['slug']}.png">Open the pin image</a> for this article.</p></div></div>
<section class="band more-reads"><h2>Keep reading</h2><div class="cards">{related}</div></section></main>"""
        (DIST / f"{p['slug']}.html").write_text(page(f"{p['title']} | {SITE}", p["description"], body, f"{BASE}/{p['slug']}.html",
            f'<script type="application/ld+json">{ld}</script>\n', f"cards/{p['slug']}.png"), encoding="utf-8")
        if pins:
            svg = DIST / "pins" / f"{p['slug']}.svg"
            svg.write_text(cover(p, 1000, 1500), encoding="utf-8")
            subprocess.run(["rsvg-convert", "-w", "1000", "-o", str(svg.with_suffix(".png")), str(svg)], check=True)
            svg.unlink()
            # landscape 1200x630 card for link previews (X, Bluesky, Facebook, LinkedIn)
            (DIST / "cards").mkdir(exist_ok=True)
            csvg = DIST / "cards" / f"{p['slug']}.svg"
            csvg.write_text(cover(p, 1200, 630), encoding="utf-8")
            subprocess.run(["rsvg-convert", "-w", "1200", "-o", str(csvg.with_suffix(".png")), str(csvg)], check=True)
            csvg.unlink()

    for key, (t, d) in PRINTABLES.items():
        frag = (ROOT / "printables" / f"{key}.html").read_text(encoding="utf-8")
        (DIST / f"{key}.html").write_text(page(f"{t} (Free Printable) | {SITE}", d, frag.replace("</main>", '<div class="noprint">' + signup("printable") + "</div></main>"), f"{BASE}/{key}.html"), encoding="utf-8")

    feat, rest = posts[0], posts[1:]
    chips = '<button class="chip on" data-f="all">All</button>' + "".join(f'<button class="chip" data-f="{esc(t)}">{esc(t)}</button>' for t in sorted({p["tag"] for p in posts}))
    anchors = "".join(f'<span id="{re.sub(r"[^a-z]+","-",t.lower())}"></span>' for t in ["Routines", "Tokkatsu", "School lunch"])
    prints = "".join(f'<a class="pcard" href="{k}.html"><span class="sheet-ico" aria-hidden="true"><i></i><i></i><i></i></span><b>{t}</b><p>{d}</p><span class="more">Print it free</span></a>' for k, (t, d) in PRINTABLES.items())
    terms = [("学級会","Class meetings"),("給食","School lunch"),("掃除","Cleaning time"),("日直","Daily leaders"),("班","Small groups"),("係活動","Class jobs"),("振り返り","Reflection"),("運動会","Sports day")]
    strip = "".join(f"<span><b lang=ja>{j}</b>{e}</span>" for j, e in terms)
    hero_fig = ('<figure class="portrait"><img src="img/classroom/classroom-evening.jpg" alt="An empty Japanese elementary school classroom after school, with desks, cubbies and a maths lesson still on the blackboard">'
                '<span class="vert" lang="ja" aria-hidden="true">日本の教室から</span>'
                f'<figcaption>A public elementary school classroom in Fukuoka. Photo: {AUTHOR["name"]}</figcaption></figure>')
    gal = [("classroom-day","Children's self-portraits on the wall, a class library and a cubby for each child's things."),
           ("class-meeting-flow-poster","A poster showing the week leading up to a class meeting: choosing the topic, sharing roles, preparing notes, then the meeting itself."),
           ("class-meeting-board","A class meeting written up on the blackboard: the topic, the reason for the proposal and the rules the children agreed."),
           ("board-kindness-pyramid","Ideas the children listed for being kind to one another, drawn as a pyramid."),
           ("cleaning-cupboard","The cleaning cupboard: brooms, dustpans and buckets, with slots labelled for the classroom, shoe lockers and stairs."),
           ("sweet-potato-garden","A second-grade sweet potato patch in the school grounds."),
           ("tanabata-bamboo","Tanabata in July: wishes and paper decorations hung on bamboo inside the school."),
           ("class-problems-board","A list the children made of problems in their own class, written up on the board.")]
    gallery = "".join(f'<figure class="g"><img src="img/classroom/{f}.jpg" alt="{esc(c)}" loading="lazy"><figcaption>{esc(c)}</figcaption></figure>' for f, c in gal)
    home = f"""<section class="hero"><div class="hero-copy"><p class="kicker">For teachers everywhere</p>
<h1>Lessons from the <i>Japanese</i> classroom</h1>
<p class="intro">How Japanese schools teach children to run their own class: class meetings, cleaning time, lunch duty. Practical guides with sources, and free printables to try it next week.</p>
<p class="ctas"><a class="btn" href="{feat['slug']}.html">Read the guide</a><a class="link" href="#printables">Free printables →</a></p></div>
{hero_fig}</section>
<div class="strip" aria-hidden="true"><div class="track">{strip}{strip}</div></div>
<section class="band featured"><a class="feat" href="{feat['slug']}.html"><div class="art">{cover(feat)}</div>
<div class="feat-txt"><p class="kicker">Start here · {esc(feat['tag'])}</p><h2>{esc(feat['title'])}</h2><p>{esc(feat['description'])}</p><span class="more">{feat['minutes']} min read →</span></div></a></section>
"""
    home += f"""<section class="band printables" id="printables"><div><h2>Free printables</h2><p>Templates you can use in your class tomorrow. No sign-up needed.</p></div><div class="plist">{prints}</div></section>
<section class="band">{signup("home")}</section>
<section class="band list" id="articles"><div class="listhead"><h2>All articles</h2><div class="chips" role="group" aria-label="Filter by topic">{chips}</div></div>
<div class="cards" id="grid">{''.join(card(p) for p in posts)}</div></section>
<section class="band gallery"><div class="ghead"><p class="kicker">Inside a real Japanese classroom</p><h2>Photos from the author's own classroom</h2><p>Children's names have been blurred.</p></div><div class="gscroll">{gallery}</div></section>
<section class="band aboutband"><img src="img/classroom/author-hallway.jpg" alt="Isamu Kita in a school hallway" width="880" height="1100"><div><p class="kicker">Who writes this</p><h2>A teacher in a small Japanese city, writing for teachers everywhere</h2><p>{esc(AUTHOR['bio'])}</p><a class="link" href="about.html">About this site →</a></div></section>
<script>{{const cs=document.querySelectorAll('.chip'),cards=document.querySelectorAll('#grid .card');
cs.forEach(c=>c.addEventListener('click',()=>{{cs.forEach(x=>x.classList.toggle('on',x===c));const f=c.dataset.f;
cards.forEach(k=>k.hidden=!(f==='all'||k.dataset.topic===f))}}))}}</script>"""
    (DIST / "index.html").write_text(page(f"{SITE}: Japanese classroom routines for teachers", TAGLINE, home, f"{BASE}/",
        f'<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@type": "WebSite", "name": SITE, "url": BASE + "/", "description": TAGLINE, "publisher": {"@type": "Organization", "name": "Local Education", "address": {"@type": "PostalAddress", "addressLocality": "Tagawa", "addressRegion": "Fukuoka", "addressCountry": "JP"}}})}</script>\n',
        og_type="website"), encoding="utf-8")

    about = f"""<main class="about">
<section class="about-hero band"><div class="about-copy"><p class="kicker">About this site</p>
<h1>A teacher in a small Japanese city, writing for teachers everywhere</h1>
<p class="lede">{SITE} explains everyday practices from Japanese schools — class meetings, cleaning time, school lunch — for teachers and school leaders in other countries, and shows how to adapt them to your own classroom.</p></div>
<figure class="about-photo"><img src="img/classroom/author-hallway.jpg" alt="{AUTHOR['name']} in a Japanese elementary school hallway" width="1599" height="1065"></figure></section>
<section class="band about-body"><div class="about-grid">
<div><h2>Why this site exists</h2><p>Japanese education is often seen abroad through a few viral clips: children serving lunch, children cleaning their school. Those moments are real, but they are only the visible part of a system built to help children run their own classroom.</p>
<p>Here you will find what each practice actually involves, what it is designed to teach, what the official guidance and research say, and how to try it in a school outside Japan.</p></div>
<div><h2>How articles are made</h2><p>Every article follows the same four steps: what teachers outside Japan want to know, what Japan's Ministry of Education (MEXT), JICA and researchers say, how schools actually run the practice, and how to adapt it.</p>
<p>Every article lists its sources. Photos from the author's own classroom have children's names blurred. If you spot an error, tell us and we will fix it.</p></div>
<div><h2>Who writes it</h2>{author_box()}</div>
</div></section></main>"""
    (DIST / "about.html").write_text(page(f"About | {SITE}", TAGLINE, about, f"{BASE}/about.html"), encoding="utf-8")

    privacy = f"""<main class="article"><div class="head band"><h1>Privacy policy</h1><p class="meta">Last updated: 10 December 2026</p></div><div class="band"><div class="prose" style="max-width:720px;margin:0 auto">
<p>{SITE} is run by Local Education, a general incorporated association based in Tagawa, Fukuoka, Japan.</p>
<h2>What we collect</h2><p>If you sign up for our emails, we collect your email address. We do not ask for any other personal information. The site itself does not use advertising cookies. We count page views with Cloudflare Web Analytics, which does not use cookies or track individual visitors.</p>
<h2>How we use it</h2><p>We use your email address only to send you our newsletter and the free printables you asked for. We never sell or share it with anyone else.</p>
<h2>Where it is stored</h2><p>Email addresses are stored by our email service, Kit (kit.com), which sends the emails on our behalf.</p>
<h2>Unsubscribing and deleting your data</h2><p>Every email has an unsubscribe link. To have your address deleted completely, {CONTACT_LINE}.</p>
<h2>Photos</h2><p>Photos from the author's classroom are published with children's names blurred and without children's faces.</p>
<h2>Contact</h2><p>Local Education, 558-3-A202 Ita, Tagawa, Fukuoka 825-0002, Japan. {CONTACT_SHORT}</p></div></div></main>"""
    (DIST / "privacy.html").write_text(page(f"Privacy policy | {SITE}", "How The Japanese Classroom handles your data.", privacy, f"{BASE}/privacy.html"), encoding="utf-8")

    newest = max(p.get("updated", p["date"]) for p in posts)
    urls = [(f"{BASE}/", newest), (f"{BASE}/about.html", ""), (f"{BASE}/privacy.html", "")] + [(f"{BASE}/{k}.html", "") for k in PRINTABLES] \
        + [(f"{BASE}/{p['slug']}.html", p.get("updated", p["date"])) for p in posts]
    (DIST / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{u}</loc>{f'<lastmod>{d}</lastmod>' if d else ''}</url>\n" for u, d in urls) + "</urlset>\n")
    (DIST / "sitemap.txt").write_text("".join(f"{u}\n" for u, _ in urls))  # plain-text sitemap, a fallback Search Console also accepts
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    from email.utils import format_datetime
    from datetime import datetime, timezone, timedelta
    rfc = lambda d: format_datetime(datetime.strptime(d, "%Y-%m-%d").replace(hour=9, tzinfo=timezone(timedelta(hours=9))))
    def pin(p):  # Pinterest's RSS auto-publish takes each Pin's image from <enclosure>
        f = DIST / "pins" / f"{p['slug']}.png"
        return f'<enclosure url="{BASE}/pins/{p["slug"]}.png" length="{f.stat().st_size}" type="image/png"/>' if f.exists() else ""
    items = "".join(f"<item><title>{esc(p['title'])}</title><link>{BASE}/{p['slug']}.html</link><guid>{BASE}/{p['slug']}.html</guid>"
                    f"<pubDate>{rfc(p['date'])}</pubDate><description>{esc(p['description'])}</description>{pin(p)}</item>" for p in posts)
    (DIST / "feed.xml").write_text(f'<?xml version="1.0"?><rss version="2.0"><channel><title>{SITE}</title><link>{BASE}/</link><description>{TAGLINE}</description>{items}</channel></rss>')
    # llms.txt: a plain guide to the site for AI assistants, regenerated on every build
    lines = [f"# {SITE}", "", f"> Practical guides to everyday Japanese school practices for teachers outside Japan, written by {AUTHOR['name']}, "
             "who has taught in Japanese public elementary and high schools. Every article lists its sources and ends with steps for adapting the practice.", "",
             "## Articles"] + [f"- [{p['title']}]({BASE}/{p['slug']}.html): {p['description']}" for p in posts] + \
            ["", "## Free printables"] + [f"- [{t}]({BASE}/{k}.html): {d}" for k, (t, d) in PRINTABLES.items()] + \
            ["", "## Optional", f"- [About]({BASE}/about.html)", f"- [RSS feed]({BASE}/feed.xml)", ""]
    (DIST / "llms.txt").write_text("\n".join(lines), encoding="utf-8")
    print(f"Built {len(posts)} articles, {len(PRINTABLES)} printables -> {DIST}")

if __name__ == "__main__":
    build(pins="--no-pins" not in sys.argv)
