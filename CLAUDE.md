# lef-model.com — rules for anyone editing this site

## Links stay in the page's language (Zohar's decision, 14.12.2026)
- Everything clickable on a page in language X leads to the X version: "(see entry …)" cross-references, paper links, the home button (index-X.html; English: index.html), "Contents" (encyclopedia-toc-X.html) and "Encyclopedia" (encyclopedia-X.html).
- A link may point to another language only while no X version exists yet. When a translation is added, links to it in existing X pages must be switched to X.
- Exceptions (intentional): the language bar, links with a hreflang attribute, and #raw links to the Hebrew raw quotes.
- Every non-Hebrew page carries `<script id="langlinks">` before `</body>` (on click it goes to the page-language version if it already exists).
- **After every translation round run `python3 _tools/langlinks_fix.py`** in the repo root. It rewrites fixed links and injects the script into new pages. It skips the contents pages (encyclopedia-X / encyclopedia-toc-X), which the translation runs maintain — keep their entry links in their own language.
