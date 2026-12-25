"""SEO and navigation fixes for lef-model.com. Idempotent: run after every translation round,
after langlinks_fix.py and jsonld_fix.py.
  1. hreflang links in <head> for every page that exists in more than one language (+ x-default)
  2. alt text for images inside figures, taken from the figure caption
  3. whitespace between the links of the top menus (so crawlers read separate words)
  4. live search box on the contents pages
  5. previous / next entry links at the end of every encyclopedia entry, in contents order
  6. links from key terms to the glossary (first occurrence per page)
"""
import re, os, glob, html, json
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(S)
LANGS = ['en', 'he', 'es', 'ru', 'zh', 'ja', 'fr', 'de', 'ko', 'hi']
DOM = 'https://lef-model.com/'
SKIP = {'404.html', 'pdf.html'}

def rd(f): return open(f, encoding='utf-8').read()
def wr(f, t): open(f, 'w', encoding='utf-8').write(t)

# ---------- groups of language versions ----------
def groups():
    G = {}
    files = [f for f in glob.glob('*.html') if f not in SKIP]
    fs = set(files)
    for f in files:
        m = re.match(r'^listen-(\w\w)-ep(\d+)\.html$', f)
        if m: G.setdefault(('listen', m.group(2)), {})[m.group(1)] = f; continue
        m = re.match(r'^(.*)([_-])(\w\w)\.html$', f)
        if m and m.group(3) in LANGS:
            G.setdefault((m.group(1), m.group(2)), {})[m.group(3)] = f; continue
        b = f[:-5]
        if f'{b}-he.html' in fs: G.setdefault((b, '-'), {})['en'] = f
    return {k: v for k, v in G.items() if len(v) > 1}

def url(f): return DOM if f == 'index.html' else DOM + f

def is_forward(t): return 'http-equiv="refresh"' in t

def fix_hreflang(G):
    n = 0
    for k, v in G.items():
        block = '<!--hreflang-->' + ''.join(f'<link rel="alternate" hreflang="{L}" href="{url(v[L])}">' for L in LANGS if L in v)
        xd = v.get('en') or v.get('he')
        block += f'<link rel="alternate" hreflang="x-default" href="{url(xd)}"><!--/hreflang-->'
        for L, f in v.items():
            t = rd(f)
            if is_forward(t) or '</head>' not in t: continue
            o = t
            head, rest = t.split('</head>', 1)
            cur = re.search(r'<!--hreflang-->.*?<!--/hreflang-->', head, flags=re.S)
            others = re.sub(r'<!--hreflang-->.*?<!--/hreflang-->', '', head, flags=re.S)
            if cur and cur.group(0) == block and not re.search(r'<link\b[^>]*\bhreflang=', others):
                continue
            head = re.sub(r'<!--hreflang-->.*?<!--/hreflang-->\n?', '', head, flags=re.S)
            head = re.sub(r'\s*<link\b[^>]*\bhreflang="[^"]*"[^>]*>', '', head)
            t = head + block + '\n</head>' + rest
            if t != o: wr(f, t); n += 1
    return n

def fix_home_canonical():
    t = rd('index.html'); o = t
    t = re.sub(r'<link rel="canonical"[^>]*>', f'<link rel="canonical" href="{DOM}">', t)
    if t != o: wr('index.html', t); return 1
    return 0

# ---------- alt from captions ----------
def clean_caption(c):
    c = re.sub(r'<bdi class="figsrc".*?</bdi>', '', c, flags=re.S)
    c = re.sub(r'<[^>]+>', '', c); c = html.unescape(c)
    c = re.split(r'\s(?:צילום|קרדיט|Credit|Photo|Image|Source|Crédit|Foto|Fuente|Bild|Источник|Фото|写真|出典|图片|来源|사진|출처|चित्र|स्रोत)\s?:', c)[0]
    c = re.sub(r'\s+', ' ', c).strip()
    if len(c) > 180:
        c = c[:180].rsplit(' ', 1)[0] + '…'
    return html.escape(c, quote=True)

def fix_alt(files):
    n = 0
    for f in files:
        t = rd(f)
        if '<figure' not in t: continue
        def fig(m):
            g = m.group(0)
            cap = re.search(r'<figcaption[^>]*>(.*?)</figcaption>', g, flags=re.S)
            if not cap: return g
            a = clean_caption(cap.group(1))
            if not a: return g
            def im(mm):
                tag = mm.group(0)
                if re.search(r'alt="[^"]+"', tag): return tag
                if 'alt=' in tag: return re.sub(r'alt="[^"]*"', lambda _m: f'alt="{a}"', tag, count=1)
                return tag.replace('<img', f'<img alt="{a}"', 1)
            return re.sub(r'<img\b[^>]*>', im, g)
        o = t
        t = re.sub(r'<figure\b.*?</figure>', fig, t, flags=re.S)
        if t != o: wr(f, t); n += 1
    return n

# ---------- menus ----------
def fix_nav(files):
    n = 0
    for f in files:
        t = rd(f); o = t
        t = re.sub(r'(<nav\b[^>]*>)(.*?)(</nav>)', lambda m: m.group(1) + re.sub(r'</a>\s*<a', '</a> <a', m.group(2)) + m.group(3), t, flags=re.S)
        if t != o: wr(f, t); n += 1
    return n

# ---------- contents search ----------
PH = {'en': 'Search the entries…', 'he': 'חיפוש בערכים…', 'es': 'Buscar en las entradas…', 'ru': 'Поиск по статьям…',
      'zh': '搜索词条…', 'ja': '項目を検索…', 'fr': 'Rechercher dans les entrées…', 'de': 'Einträge durchsuchen…',
      'ko': '항목 검색…', 'hi': 'प्रविष्टियाँ खोजें…'}
NONE = {'en': 'No matching entries.', 'he': 'לא נמצאו ערכים.', 'es': 'No hay entradas que coincidan.', 'ru': 'Ничего не найдено.',
        'zh': '没有找到匹配的词条。', 'ja': '該当する項目はありません。', 'fr': 'Aucune entrée ne correspond.', 'de': 'Keine passenden Einträge.',
        'ko': '일치하는 항목이 없습니다.', 'hi': 'कोई मेल खाती प्रविष्टि नहीं।'}
SEARCH_JS = '''<script id="tocsearch">(function(){var i=document.getElementById('tocq');if(!i)return;var out=document.getElementById('tocres'),none=document.getElementById('tocnone');
var seen={},items=[];[].forEach.call(document.querySelectorAll('main li'),function(li){var a=li.querySelector('a[href^="enc_"],a[href^="encyclopedia-foreword"]');if(!a||seen[a.getAttribute('href')])return;seen[a.getAttribute('href')]=1;var n=li.querySelector('.n');items.push({h:a.getAttribute('href'),t:a.textContent,c:n?n.textContent:'',s:(li.textContent||'').toLowerCase()});});
i.addEventListener('input',function(){var q=i.value.trim().toLowerCase();out.innerHTML='';if(!q){none.style.display='none';return;}var k=0;
items.forEach(function(it){if(k>=60||it.s.indexOf(q)<0)return;k++;var li=document.createElement('li');li.innerHTML='<span class="n">'+it.c+'</span> <a href="'+it.h+'"></a>';li.querySelector('a').textContent=it.t;out.appendChild(li);});
none.style.display=k?'none':'';});})();</script>'''
def fix_toc_search():
    n = 0
    for L in LANGS:
        f = f'encyclopedia-toc-{L}.html'
        if not os.path.exists(f): continue
        t = rd(f)
        if 'id="tocq"' in t: continue
        box = (f'<div id="tocsearchbox" style="position:sticky;top:0;z-index:4;background:var(--bg,#fdfcf8);padding:10px 0 8px">'
               f'<input id="tocq" type="search" placeholder="{PH[L]}" aria-label="{PH[L]}" '
               f'style="width:100%;box-sizing:border-box;font-size:17px;padding:11px 14px;border:1px solid #cfc6b0;border-radius:10px">'
               f'<ul id="tocres" style="list-style:none;margin:8px 0 0;padding:0 4px;max-height:60vh;overflow:auto"></ul>'
               f'<p id="tocnone" style="display:none;color:#777;margin:10px 2px">{NONE[L]}</p></div>')
        m = re.search(r'<main[^>]*>', t)
        t = t[:m.end()] + box + t[m.end():]
        t = t.replace('</body>', SEARCH_JS + '\n</body>', 1)
        wr(f, t); n += 1
    return n

# ---------- previous / next ----------
PN = {'en': ('Previous entry', 'Next entry'), 'he': ('הערך הקודם', 'הערך הבא'), 'es': ('Entrada anterior', 'Entrada siguiente'),
      'ru': ('Предыдущая статья', 'Следующая статья'), 'zh': ('上一词条', '下一词条'), 'ja': ('前の項目', '次の項目'),
      'fr': ('Entrée précédente', 'Entrée suivante'), 'de': ('Vorheriger Eintrag', 'Nächster Eintrag'),
      'ko': ('이전 항목', '다음 항목'), 'hi': ('पिछली प्रविष्टि', 'अगली प्रविष्टि')}
def fix_prevnext():
    n = 0
    for L in LANGS:
        f = f'encyclopedia-toc-{L}.html'
        if not os.path.exists(f): continue
        toc = rd(f)
        seq = []
        for code, href, title in re.findall(r'<span class="n">([^<]+)</span><span><a href="(enc_[a-z0-9]+_' + L + r'\.html)">(.*?)</a>', toc):
            if href not in [s[1] for s in seq] and os.path.exists(href): seq.append((code, href, re.sub('<[^>]+>', '', title)))
        rtl = L == 'he'
        for i, (code, href, title) in enumerate(seq):
            t = rd(href); o = t
            t = re.sub(r'<nav id="prevnext".*?</nav>\n?', '', t, flags=re.S)
            parts = []
            if i > 0:
                c, h, ti = seq[i - 1]
                parts.append(f'<a class="btn" rel="prev" href="{h}" style="flex:1 1 260px">{"→" if rtl else "←"} {PN[L][0]}: <span dir="ltr">{c}</span> · {html.escape(html.unescape(ti), quote=False)}</a>')
            if i + 1 < len(seq):
                c, h, ti = seq[i + 1]
                parts.append(f'<a class="btn" rel="next" href="{h}" style="flex:1 1 260px">{PN[L][1]}: <span dir="ltr">{c}</span> · {html.escape(html.unescape(ti), quote=False)} {"←" if rtl else "→"}</a>')
            if parts and '</main>' in t:
                navh = '<nav id="prevnext" style="display:flex;gap:12px;flex-wrap:wrap;margin:34px 0 10px">' + ' '.join(parts) + '</nav>\n'
                t = t.replace('</main>', navh + '</main>', 1)
            if t != o: wr(href, t); n += 1
    return n

# ---------- glossary links ----------
def glossary_terms(L):
    f = f'enc_glossary_{L}.html'
    if not os.path.exists(f): return []
    t = rd(f); o = t; terms = []
    def dt(m):
        term = html.unescape(re.sub('<[^>]+>', '', m.group(2))).strip()
        gid = 'g-' + re.sub(r'[^\w]+', '-', term.lower()).strip('-')
        terms.append((term, gid))
        tag = m.group(1)
        if 'id=' not in tag: tag = tag.replace('<dt', f'<dt id="{gid}"', 1)
        return tag + m.group(2)
    t = re.sub(r'(<dt\b[^>]*>)(.*?)(?=</dt>)', dt, t, flags=re.S)
    if t != o: wr(f, t)
    # ids actually present
    real = dict((html.unescape(re.sub('<[^>]+>', '', b)).strip(), a) for a, b in re.findall(r'<dt[^>]*id="([^"]+)"[^>]*>(.*?)</dt>', t, flags=re.S))
    return [(k, v) for k, v in real.items()]

def strip_terms(term):
    term = re.sub(r'\s*\(.*?\)\s*', ' ', term).strip()
    for art in ('The ', 'the '):
        if term.startswith(art): term = term[len(art):]
    return term

def fix_glossary_links():
    n = 0
    for L in LANGS:
        terms = glossary_terms(L)
        terms = [(strip_terms(a), b) for a, b in terms]
        terms = [(a, b) for a, b in terms if len(a) >= (2 if L in ('zh', 'ja', 'ko') else 4)]
        terms.sort(key=lambda x: -len(x[0]))
        if not terms: continue
        gl = f'enc_glossary_{L}.html'
        pages = [p for p in glob.glob(f'enc_*_{L}.html') if p != gl] + [p for p in [f'story-{L}.html' if L != 'en' else 'story.html'] if os.path.exists(p)]
        for p in pages:
            t = rd(p)
            if '<main' not in t: continue
            o = t
            t = re.sub(r'<a class="gl" href="enc_glossary_\w\w\.html#[^"]*">(.*?)</a>', r'\1', t, flags=re.S)
            a, b = t.find('<main'), t.find('</main>')
            body = t[a:b]
            used = 0
            for term, gid in terms:
                if used >= 6: break
                if L in ('zh', 'ja', 'ko'):
                    pat = re.escape(term)
                elif L == 'he':
                    pat = r'(?<![\u0590-\u05FF])(?:[הבלמו]?)' + re.escape(term) + r'(?![\u0590-\u05FF])'
                else:
                    pat = r'(?<![\w-])' + re.escape(term) + r'(?![\w-])'
                # first occurrence inside a <p> text node, not inside a link, heading or tag
                for pm in re.finditer(r'<p\b[^>]*>(.*?)</p>', body, flags=re.S):
                    seg = pm.group(1)
                    if 'class="gl"' in seg and term in seg: continue
                    pos = 0; done = False
                    for tm in re.finditer(r'(<a\b.*?</a>|<[^>]+>)|([^<]+)', seg, flags=re.S):
                        if tm.group(2):
                            mm = re.search(pat, tm.group(2), flags=0 if L in ('he', 'zh', 'ja', 'ko') else re.I)
                            if mm:
                                txt = tm.group(2)
                                new = txt[:mm.start()] + f'<a class="gl" href="{gl}#{gid}">' + txt[mm.start():mm.end()] + '</a>' + txt[mm.end():]
                                seg2 = seg[:tm.start(2)] + new + seg[tm.end(2):]
                                s0 = pm.start(1)
                                body = body[:s0] + seg2 + body[s0 + len(seg):]
                                done = True
                                break
                    if done: used += 1; break
            t = t[:a] + body + t[b:]
            if 'id="glcss"' not in t:
                t = t.replace('</head>', '<style id="glcss">a.gl{color:inherit;text-decoration:underline dotted;text-underline-offset:3px}</style>\n</head>', 1)
            if t != o: wr(p, t); n += 1
    return n


# ---------- home: three mysteries ----------
MYST = ['craters', 'mnearfar', 'lockspin']
MH = {'en': 'Three mysteries the model explains', 'he': 'שלוש תעלומות שהמודל מסביר', 'es': 'Tres misterios que el modelo explica',
      'ru': 'Три загадки, которые объясняет модель', 'zh': '模型解释的三个谜题', 'ja': 'モデルが説明する三つの謎',
      'fr': 'Trois énigmes que le modèle explique', 'de': 'Drei Rätsel, die das Modell erklärt', 'ko': '모델이 설명하는 세 가지 수수께끼',
      'hi': 'तीन रहस्य जिन्हें मॉडल समझाता है'}
def fix_home_mysteries():
    n = 0
    for L in LANGS:
        home = 'index.html' if L == 'en' else f'index-{L}.html'
        if not os.path.exists(home): continue
        toc = rd(f'encyclopedia-toc-{L}.html')
        cards = []
        for s in MYST:
            pg = f'enc_{s}_{L}.html'
            if not os.path.exists(pg): continue
            m = re.search(r'<span class="n">([^<]+)</span><span><a href="' + re.escape(pg) + r'">(.*?)</a>', toc)
            if not m: continue
            pt = rd(pg)
            d = re.search(r'<meta name="description" content="([^"]*)"', pt) or re.search(r'<meta content="([^"]*)" name="description"', pt)
            desc = html.unescape(d.group(1)) if d else ''
            mm = re.match(r'^(.{0,90}?)(?::\s|：)', desc)
            if mm and m.group(1) in mm.group(1): desc = desc[mm.end():]
            if len(desc) > 170: desc = desc[:170].rsplit(' ', 1)[0] + '…'
            cards.append(f'<a class="bigbtn" href="{pg}">{m.group(2)}<small><span dir="ltr">{m.group(1)}</span> · {html.escape(desc, quote=False)}</small></a>')
        if not cards: continue
        block = f'<section id="mysteries"><h2 style="text-align:center">{MH[L]}</h2><div class="choose">' + ''.join(cards) + '</div></section>\n'
        t = rd(home); o = t
        t = re.sub(r'\n?<section id="mysteries">.*?</section>\n?', '', t, flags=re.S)
        i = t.find('<section class="fold"')
        j = t.find('</section>', i) + len('</section>') if i >= 0 else -1
        if j <= 0: continue
        t = t[:j] + '\n' + block + t[j:]
        if t != o: wr(home, t); n += 1
    return n

if __name__ == '__main__':
    import sys
    G = groups()
    allf = [f for f in glob.glob('*.html') if f not in SKIP]
    steps = sys.argv[1:] or ['hreflang', 'alt', 'nav', 'search', 'prevnext', 'glossary', 'home']
    if 'hreflang' in steps: print('hreflang', fix_hreflang(G), 'home canonical', fix_home_canonical())
    if 'alt' in steps: print('alt', fix_alt(allf))
    if 'nav' in steps: print('nav', fix_nav(allf))
    if 'search' in steps: print('toc search', fix_toc_search())
    if 'prevnext' in steps: print('prev/next', fix_prevnext())
    if 'glossary' in steps: print('glossary links', fix_glossary_links())
    if 'home' in steps: print('home mysteries', fix_home_mysteries())
