# Roles

The site is run by five automated roles. Each runs on a schedule, works only inside this repository (plus the tools named below), follows editorial/GUIDE.md, and adds one line to editorial/log.md every run.
None of them publishes anything outside the site, posts on social media, emails anyone except Isamu, or spends money.

| Role | When (JST) | Does | Output |
|---|---|---|---|
| Editor | Mon, Wed, Fri ~13:30 | Writes one article with the 4-step process | New file in content/, published |
| SEO | Tue ~14:30 | Improves findability of existing pages | Small edits to content/ front matter and links, backlog ideas |
| PR | Sat ~10:30 | Drafts posts for the week's new articles; monthly newsletter draft | Drafts appended to the "SNS投稿文まとめ" Claude doc (https://claude.ai/artifact/P1rcH6hqB5YqcCM6gQp4Ni); short email to Isamu with the doc link |
| Monetization | 1st and 15th of each month ~15:30 | 15th: one new free printable on the site. 1st: one paid product draft (PDF) | Site printable; paid PDF in Google Drive + email |
| Status report | Mon ~07:30 | Weekly report of what happened and what needs Isamu | Email to Isamu |

## SEO rules
- Titles under 70 characters where possible, descriptions 120–160 characters, one clear search intent per article.
- Every article links to at least two other articles where it genuinely helps; new articles get links from one or two older ones.
- Never change facts, quotes or sources to suit SEO. Never add keyword stuffing.
- Add topic ideas with clear overseas search interest to editorial/topics.md (Backlog), with a one-line reason.

## PR rules
- Drafts only. Isamu posts them himself.
- Bluesky is posted automatically (one article a day, bluesky.py). When drafting posts for a new article, also add {"slug", "text"} to social/bluesky_posts.json: the X text without the URL (the link goes in a card), 300 characters max.
- Links: only direct site URLs (https://infolocaleducation.github.io/japanese-classroom/<slug>.html or /pins/<slug>.png) for slugs that exist in content/. Never copy drafts or links out of Gmail: Gmail rewrites them to google.com/url?q=... redirects that expire and show an error.
- Per new article: Pinterest (title ≤100 chars, description ≤500 chars, natural keywords), X (≤280 chars), one longer post for LinkedIn/Facebook teacher groups (≤120 words, no hard sell).
- Newsletter (first Saturday of the month): subject, preview text, 150–250 words, links to the month's articles and the newest printable.

## Monetization rules
- Free printables: HTML fragment in printables/<key>.html (same structure as class-meeting-template.html), register in printables/index.json, and add `printable: <key>` to the matching article's front matter.
- Paid products: never commit them to this public repository. Build the PDF from editorial/product-template.html (Letter and A4), save to the Google Drive folder named "The Japanese Classroom - Paid products" (create it once if missing), and write store listing text (title, short description, description, tags, suggested price in USD).
- Content rules from GUIDE.md apply: no invented facts, children's names never shown, real classroom photos only from editorial/photos.md.

## Status report contents
1. Published this week (articles, printables, products) with links
2. Site health: GitHub Actions results, build or photo errors
3. What each role did (from log.md)
4. Needs Isamu: reviews, drafts to post, decisions
5. Numbers Isamu should glance at himself (Cloudflare Web Analytics page views: dash.cloudflare.com → Web Analytics; Search Console; Kit subscribers), since the roles cannot read them yet
6. Next week's plan (next topics from topics.md)
