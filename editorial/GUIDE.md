# Editorial guide — The Japanese Classroom

Audience: teachers and school leaders outside Japan (mostly English-speaking), plus education officials interested in Japanese-style education.
Author byline: Isamu Kita (public elementary 2018–, public high school 2021–, runs Local Education in Tagawa, Fukuoka). Never invent personal anecdotes for him.

## The 4-step process for every article (follow in order)

1. **Overseas interest** — Check why people outside Japan care about the topic: English-language searches, news, research, foreign ministries/JICA/EDU-Port visit reports, Pinterest/teacher blogs. Decide the angle a foreign teacher would search for (e.g. "how to run a class meeting", not "gakkyukai").
2. **What MEXT and experts say** — Find what Japan's Ministry of Education (MEXT, Course of Study and its commentary, EDU-Port Japan, NIER), JICA, and researchers (e.g. University of Tokyo, Tokyo Gakugei, Hiroshima University) say about its purpose and rules. Prefer English versions; Japanese official pages are fine.
3. **How schools actually run it** — Find concrete practice: school websites, board-of-education guides, MEXT case collections, research observations. Note timing, roles, steps, materials, variations between schools.
4. **Write the article** — Required sections, in this order (adapt headings to the topic, keep them as plain H2s):
   - Intro (2–3 short paragraphs, no heading): what it is and why foreign teachers care
   - **Why Japanese schools do it** (purpose, with what MEXT/experts say)
   - **Where it stands today** (current state, numbers with years, recent reforms or debates — include honest criticism)
   - **What it looks like in a real school** (concrete examples, a sample schedule/steps/table)
   - **How to bring it into your classroom** (numbered steps for a non-Japanese school, plus cautions)
   - **Common questions** (2–4 Q&As)
   - **Sources** (bulleted list of linked sources actually used)

## Rules

- Every factual claim must come from a source you opened in this run. No invented numbers, quotes, schools or anecdotes. If unsure, leave it out.
- Paraphrase; at most one short quote (under 15 words) per source.
- 1,200–1,800 words. Plain, warm, practical English. Japanese terms in italics with romanization (macrons ok) at first use.
- Title: concrete and searchable, ideally a number or a how-to ("How Japanese Teachers Use Lesson Study (and How Your School Can Start)").
- Link to 1–2 existing articles on the site where relevant (relative links like `what-is-tokkatsu.html`).

## Front matter (content/<slug>.md)

```
---
title: ...
description: one or two sentences, under 160 characters ideally
date: YYYY-MM-DD (today, JST)
tag: one of the existing tags or a new short one (e.g. Teaching, Health, Events)
minutes: estimated reading minutes
kanji: two characters that name the topic (e.g. 研究, 保健)
short: cover title, under 5 words
photo_query: 3–5 English words for an Unsplash photo search (no people's names)
---
```
Optional: `printable: class-meeting-template` if that printable fits.
Optional own photo (preferred over Unsplash when one fits — see editorial/photos.md):
```
photo: img/classroom/<file>.jpg
photo_alt: short description
photo_caption: factual caption based only on the photos.md description
```

## After writing

- Run `python3 build.py --no-pins` and make sure it succeeds.
- Update `editorial/topics.md`: move the topic to Published with date and slug, and add any new topic ideas found during research.
- Commit to `main` and push. The GitHub Action picks the photo, builds and publishes.
