"""Automatic cover art: an editorial poster per article, built from front matter.

Front matter: kanji (2 characters), short (cover title), tag. Colour comes from the tag.
cover(meta, w, h) -> SVG string. Wide 1200x630 for pages/og, tall 1000x1500 for Pinterest pins.
"""
from html import escape

PALETTE = {  # tag -> (field, ink, kanji tint)
    "Routines": ("#1b1b1b", "#f7f5f0", "#2e2e2e"),
    "Tokkatsu": ("#22305a", "#f7f5f0", "#2f3f70"),
    "School lunch": ("#e9e3d3", "#1b1b1b", "#d9d1bb"),
    "Daily routines": ("#a9c6d3", "#1b1b1b", "#93b5c4"),
}
EXTRA = [("#3d4a3a", "#f7f5f0", "#4b5a47"), ("#5a2e3a", "#f7f5f0", "#6b3a48"), ("#d9cbb0", "#1b1b1b", "#c9b996"),
         ("#2f4858", "#f7f5f0", "#3c5a6d"), ("#b9c4b0", "#1b1b1b", "#a5b39b"), ("#433c5a", "#f7f5f0", "#524a6d")]
SEAL = "#d6402b"
SERIF = "Shippori Mincho B1, Noto Serif CJK JP, serif"
DISPLAY = "Instrument Serif, Noto Serif CJK JP, serif"

def _wrap(text, limit):
    lines, cur = [], ""
    for wd in text.split():
        if cur and len(cur) + len(wd) + 1 > limit: lines.append(cur); cur = wd
        else: cur = (cur + " " + wd).strip()
    return lines + [cur]

def cover(m, w=1200, h=630):
    tall = h > w
    field, ink, tint = PALETTE.get(m.get("tag")) or EXTRA[sum(map(ord, m.get("tag", ""))) % len(EXTRA)]
    kanji, tag = escape(m.get("kanji", "教")), escape(m.get("tag", ""))
    pad = w * 0.06
    # big kanji bleeding off the right / bottom edge
    ks = w * 0.62 if tall else h * 0.95
    kx, ky = (w * 0.12, h * 0.62) if tall else (w * 0.50, h * 0.93)
    big = f'<text x="{kx:.0f}" y="{ky:.0f}" fill="{tint}" font-size="{ks:.0f}" font-family="{SERIF}" font-weight="800" writing-mode="{"tb" if tall else "lr"}">{kanji}</text>' if not tall else \
          "".join(f'<text x="{w*0.52:.0f}" y="{h*0.08 + ks*(i+0.88):.0f}" fill="{tint}" font-size="{ks:.0f}" font-family="{SERIF}" font-weight="800">{escape(ch)}</text>' for i, ch in enumerate(m.get("kanji", "教")[:2]))
    ts = w * (0.095 if tall else 0.062)
    lines = _wrap(m.get("short", m["title"]), 14 if tall else 22)
    ty = (h * 0.80 if tall else h * 0.80) - ts * 1.02 * (len(lines) - 1)
    title = "".join(f'<tspan x="{pad:.0f}" dy="{0 if i == 0 else ts*1.02:.0f}">{escape(l)}</tspan>' for i, l in enumerate(lines))
    # vermilion seal with the kanji, like a hanko stamp
    ss = w * (0.13 if tall else 0.085)
    sx, sy = pad, pad
    seal_txt = "".join(f'<text x="{sx+ss/2:.0f}" y="{sy+ss*(0.47 if i==0 else 0.9):.0f}" text-anchor="middle" fill="#fff" font-size="{ss*0.4:.0f}" font-family="{SERIF}" font-weight="800">{escape(ch)}</text>' for i, ch in enumerate(m.get("kanji", "教")[:2]))
    label = f'<text x="{sx+ss+pad*0.4:.0f}" y="{sy+ss*0.62:.0f}" fill="{ink}" font-size="{w*(0.03 if tall else 0.02):.0f}" font-family="Inter, Noto Sans CJK JP, sans-serif" font-weight="600" letter-spacing="0.5">{tag}</text>'
    rule = f'<path d="M{pad:.0f} {ty - ts*1.15:.0f} H{pad + w*0.12:.0f}" stroke="{SEAL}" stroke-width="{max(3, w*0.004):.0f}"/>'
    brand = f'<text x="{pad:.0f}" y="{h - pad*0.8:.0f}" fill="{ink}" fill-opacity=".7" font-size="{w*0.03:.0f}" font-family="{DISPLAY}" font-style="italic">The Japanese Classroom</text>' if tall else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(m["title"])}">
<rect width="{w}" height="{h}" fill="{field}"/>{big}
<rect x="{sx:.0f}" y="{sy:.0f}" width="{ss:.0f}" height="{ss:.0f}" rx="{ss*0.08:.0f}" fill="{SEAL}"/>{seal_txt}{label}{rule}
<text y="{ty:.0f}" fill="{ink}" font-size="{ts:.0f}" font-family="{DISPLAY}">{title}</text>{brand}</svg>'''
