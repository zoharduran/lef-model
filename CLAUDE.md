# lef-model.com — rules for anyone editing this site

## Links stay in the page's language (Zohar's decision, 14.12.2026)
- Everything clickable on a page in language X leads to the X version: "(see entry …)" cross-references, paper links, the home button (index-X.html; English: index.html), "Contents" (encyclopedia-toc-X.html) and "Encyclopedia" (encyclopedia-X.html).
- A link may point to another language only while no X version exists yet. When a translation is added, links to it in existing X pages must be switched to X.
- Exceptions (intentional): the language bar, links with a hreflang attribute, and #raw links to the Hebrew raw quotes.
- Every non-Hebrew page carries `<script id="langlinks">` before `</body>` (on click it goes to the page-language version if it already exists).
- **After every translation round run `python3 _tools/langlinks_fix.py`** in the repo root. It rewrites fixed links and injects the script into new pages. It also covers the contents pages and the foreword (encyclopedia-foreword-X). Where no X version exists, it falls back to English rather than Hebrew.
- Links to the foreword (0.1–0.3) carry no #section jump, so the page opens at the top (Zohar, 14.12.2026). The fix tool enforces this, Hebrew contents included.

## PDF buttons (Zohar, 14.12.2026)
- Every entry (and the foreword and story pages) shows three buttons under the title: Read as PDF (pdf.html?f=FILE — in-site reader, pdf.js in /pdfjs), Download PDF, Contents. The entry itself still opens as HTML by default.
- `_tools/langlinks_fix.py` adds the buttons to new pages; run it after every translation round.
