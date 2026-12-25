# lef-model.com — rules for anyone editing this site

## Links stay in the page's language (Zohar's decision, 14.12.2026)
- Everything clickable on a page in language X leads to the X version: "(see entry …)" cross-references, paper links, the home button (index-X.html; English: index.html), "Contents" and "Encyclopedia" (both encyclopedia-toc-X.html — one contents page per language; encyclopedia-X.html is only a forward to it, Zohar 24.12.2026).
- A link may point to another language only while no X version exists yet. When a translation is added, links to it in existing X pages must be switched to X.
- Exceptions (intentional): the language bar, links with a hreflang attribute, and #raw links to the Hebrew raw quotes.
- Every non-Hebrew page carries `<script id="langlinks">` before `</body>` (on click it goes to the page-language version if it already exists).
- **After every translation round run `python3 _tools/langlinks_fix.py`** in the repo root. It rewrites fixed links and injects the script into new pages. It also covers the contents pages and the foreword (encyclopedia-foreword-X). Where no X version exists, it falls back to English rather than Hebrew.
- Links to the foreword (0.1–0.3) carry no #section jump, so the page opens at the top (Zohar, 14.12.2026). The fix tool enforces this, Hebrew contents included.

## PDF buttons (Zohar, 14.12.2026)
- Every entry (and the foreword and story pages) shows three buttons under the title: Read as PDF (pdf.html?f=FILE — in-site reader, pdf.js in /pdfjs), Download PDF, Contents. The entry itself still opens as HTML by default.
- `_tools/langlinks_fix.py` adds the buttons to new pages; run it after every translation round.

## PDF page flow (Zohar, 14.12.2026)
- In every PDF a heading is never left alone at the bottom of a page, and a paragraph is not split across pages: each page starts with a new paragraph or heading. The print rules live in `<style id="printflow">` (source: `_tools/printflow.css.html`), injected into every entry page by `_tools/langlinks_fix.py`.
- Make entry PDFs with `_tools/make_entry_pdf.py` (Chrome, print media, A4; also keeps short sections whole), or at least by printing the entry page in Chrome with print media and A4 so the printflow rules apply.
- `_tools/make_entry_pdf.py PAGE.html LEF_enc_x_XX.pdf` measures every page before printing and moves any heading, paragraph, list item or box that would be cut to the next page, together with the heading above it (`_tools/paginate.js`). Use it for every new entry PDF.

## The author's raw material (Zohar, 14.12.2026)
- Never publish the "raw · the author's words" section (חומר גולמי של הכותב) in readable form. It is encrypted into `raw/<slug>.json` with the public key in `raw/key.json`; only the author's password opens it, through the tiny ✎ button at the end of each entry.
- `_tools/langlinks_fix.py` does this automatically: it encrypts the Hebrew raw section, removes raw sections in every language and adds the ✎ button. It needs the Python package `cryptography` (pip install cryptography). Run it after every translation round, before making PDFs.

## Full-screen figures (Zohar, 15.12.2026)
- Every picture and figure opens full screen on click (lightbox.js, loaded on every page). Click, Esc or × closes it.
- `_tools/langlinks_fix.py` adds `<script src="lightbox.js" defer></script>` to new pages; run it after every round.

## Structured data (Zohar approved, 19.12.2026)
- Every public page carries schema.org JSON-LD in `<script type="application/ld+json" id="ldjson">` in the head: entries = Article (part of the encyclopedia), papers = ScholarlyArticle, story chapters = Chapter, home pages = WebSite + author, contents pages = CollectionPage (Hebrew contents also PodcastSeries with the feed).
- **After every translation round run `python3 _tools/jsonld_fix.py`** (after langlinks_fix.py). It is idempotent and builds the block from the page's own title, description, canonical and citation tags — so every new entry needs its own meta description (never copied from another entry).
- The Hebrew podcast feed is `podcast-he.xml` (Spotify + YouTube read it). Its URL must never change. Hebrew texts in it are wrapped in U+202B…U+202C so Spotify shows them right to left.

## Podcast play buttons (Zohar, 15.12.2026)
- Podcast episodes live in `audio/<lang>/epNN.mp3`. In the contents page, a ▶ button sits after the dots of the matching entry: `<button class="pl" data-src="audio/he/ep01.mp3" data-title="...">▶</button>`, and the page loads `<script src="audio.js" defer></script>` (one shared player bar at the bottom).
- Each entry (or foreword) page with an episode also gets a wide listen button in its `.btns` row: `<button class="btn pl wide" data-src=... data-title=... data-label="האזנה · 0.1">▶ האזנה · 0.1</button>`.
- Episode order follows the encyclopedia order: 0.1–0.3, then the 16 story chapters, then the entries.
- Clicking a ▶ button opens `listen-<lang>-epNN.html` (Zohar, 15.12.2026): the episode's audio with its script shown below, the current sentence highlighted as it plays (click a sentence to jump), and buttons "לפרק הבא ←", "לקריאת הערך" and "חזרה לתוכן העניינים". Build these pages with `/home/claude/podcast/make_listen.py` after adding an episode.

## SEO and navigation (Zohar approved, 25.12.2026)
- **After every translation round, after langlinks_fix.py and jsonld_fix.py, run `python3 _tools/seo_fix.py`** (idempotent). It adds hreflang links (+ x-default) to every page that exists in more than one language, alt text from figure captions, spaces between top-menu links, the live search box on the contents pages, previous/next entry links in contents order, links from key terms to the glossary (first occurrence, up to 6 per page), and the "three mysteries" cards on the home pages.
