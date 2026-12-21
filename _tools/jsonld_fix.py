# Adds or refreshes structured data (schema.org JSON-LD) in the <head> of every public page.
# Idempotent: the block is <script type="application/ld+json" id="ldjson"> and is replaced on each run.
# Run after every translation round, after langlinks_fix.py:  python3 _tools/jsonld_fix.py
import re, html, json, glob, os

BASE = 'https://lef-model.com/'
ORCID = 'https://orcid.org/0009-0005-3194-9387'
AUTHOR = {'@type': 'Person', 'name': 'Zohar Duran', 'url': BASE + 'about.html', 'sameAs': [ORCID]}
SITE = {'@type': 'WebSite', 'name': 'The LEF Model', 'url': BASE}
LANGS = ['he', 'en', 'es', 'de', 'fr', 'ru', 'zh', 'ja', 'hi', 'ko']
ENC_NAME = {'he': 'האנציקלופדיה של מודל LEF', 'en': 'The LEF Model Encyclopedia'}
STORY_NAME = {'he': 'הסיפור של מודל LEF', 'en': 'The Story of the LEF Model'}
SERIES_NAME = 'The LEF Model paper series'
BLOCK = re.compile(r'\n?<script type="application/ld\+json" id="ldjson">.*?</script>', re.S)


def meta(head, name, attr='name'):
    for pat in (r'<meta content="([^"]*)" %s="%s"' % (attr, re.escape(name)),
                r'<meta %s="%s" content="([^"]*)"' % (attr, re.escape(name))):
        m = re.search(pat, head)
        if m:
            return html.unescape(m.group(1)).strip()
    return None


def canonical(head, fname):
    m = re.search(r'<link href="([^"]+)" rel="canonical"', head) or re.search(r'rel="canonical" href="([^"]+)"', head)
    return m.group(1) if m else BASE + fname


def lang_of(t):
    m = re.search(r'<html[^>]*lang="([a-z]{2})', t)
    return m.group(1) if m else 'en'


def title(head):
    m = re.search(r'<title>(.*?)</title>', head, re.S)
    return html.unescape(m.group(1)).strip() if m else ''


def headline(t):
    t = re.split(r' — | – ', t)[0].strip() if ' — ' in t or ' – ' in t else t
    return t[:110]


def first_img(body):
    m = re.search(r'<img[^>]+src="([^"]+\.(?:png|jpe?g|webp))"', body)
    if not m or m.group(1).startswith('data:'):
        return None
    src = m.group(1)
    return src if src.startswith('http') else BASE + src.lstrip('./')


def toc(lang):
    return BASE + ('encyclopedia-toc-%s.html' % lang)


def build(fname, t):
    head, body = t.split('</head>', 1)
    lang = lang_of(t)
    url = canonical(head, fname)
    desc = meta(head, 'description')
    ttl = title(head)
    img = first_img(body) or meta(head, 'og:image', 'property')
    if fname.startswith('enc_'):
        d = {'@context': 'https://schema.org', '@type': 'Article', 'headline': headline(ttl),
             'inLanguage': lang, 'url': url, 'mainEntityOfPage': url, 'author': AUTHOR, 'publisher': AUTHOR,
             'isPartOf': {'@type': 'CreativeWork', 'name': ENC_NAME.get(lang, ENC_NAME['en']), 'alternateName': 'Moonclopedia', 'url': toc(lang)}}
        if desc: d['description'] = desc
        if img: d['image'] = img
        return d
    if re.match(r'paper\d+_[a-z]{2}\.html$', fname):
        d = {'@context': 'https://schema.org', '@type': 'ScholarlyArticle',
             'headline': (meta(head, 'citation_title') or headline(ttl))[:110],
             'name': meta(head, 'citation_title') or headline(ttl),
             'inLanguage': lang, 'url': url, 'mainEntityOfPage': url, 'author': AUTHOR,
             'isPartOf': {'@type': 'CreativeWorkSeries', 'name': SERIES_NAME, 'url': BASE + 'papers-%s.html' % lang if lang != 'en' else BASE + 'papers.html'}}
        dp = meta(head, 'citation_publication_date')
        if dp: d['datePublished'] = dp.replace('/', '-')
        pdf = meta(head, 'citation_pdf_url')
        if pdf: d['encoding'] = {'@type': 'MediaObject', 'contentUrl': pdf, 'encodingFormat': 'application/pdf'}
        if desc: d['description'] = desc
        if img: d['image'] = img
        return d
    if re.match(r'story\d+_[a-z]{2}\.html$', fname):
        d = {'@context': 'https://schema.org', '@type': 'Chapter', 'name': headline(ttl), 'inLanguage': lang,
             'url': url, 'author': AUTHOR,
             'isPartOf': {'@type': 'Book', 'name': STORY_NAME.get(lang, STORY_NAME['en']), 'author': AUTHOR}}
        if desc: d['description'] = desc
        return d
    if re.match(r'index(-[a-z]{2})?\.html$', fname):
        d = {'@context': 'https://schema.org', '@graph': [
            dict(SITE, inLanguage=lang, description=desc or ''),
            dict(AUTHOR, **{'@id': BASE + '#author'})]}
        return d
    if fname == 'encyclopedia-toc-he.html':
        return {'@context': 'https://schema.org', '@graph': [
            {'@type': 'CollectionPage', 'name': ttl, 'alternateName': 'Moonclopedia', 'url': url, 'inLanguage': 'he', 'author': AUTHOR, 'sameAs': ['https://moonclopedia.com/'], 'isPartOf': SITE},
            {'@type': 'PodcastSeries', 'name': 'האנציקלופדיה של מודל LEF', 'inLanguage': 'he',
             'url': url, 'webFeed': BASE + 'podcast-he.xml', 'author': AUTHOR,
             'image': BASE + 'podcast/cover_he.jpg'}]}
    if re.match(r'encyclopedia(-toc)?-[a-z]{2}\.html$', fname):
        return {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': ttl, 'alternateName': 'Moonclopedia', 'url': url,
                'inLanguage': lang, 'author': AUTHOR, 'sameAs': ['https://moonclopedia.com/'], 'isPartOf': SITE}
    return None


def main():
    n = 0
    for f in sorted(glob.glob('*.html')):
        if f.startswith('listen-') or f in ('404.html', 'pdf.html'):
            continue
        t = open(f, encoding='utf-8').read()
        if '</head>' not in t:
            continue
        d = build(f, t)
        if not d:
            continue
        js = json.dumps(d, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
        blk = '\n<script type="application/ld+json" id="ldjson">%s</script>' % js
        head, rest = t.split('</head>', 1)
        head = BLOCK.sub('', head).rstrip('\n')
        new = head + blk + '\n</head>' + rest
        if new != t:
            open(f, 'w', encoding='utf-8').write(new)
            n += 1
    print('jsonld updated in', n, 'pages')


if __name__ == '__main__':
    main()
