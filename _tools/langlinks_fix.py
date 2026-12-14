import re,glob,os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
LANGS=['en','he','ru','de','ja','zh','ko','hi','es','fr']
files=set(glob.glob('*.html'))
STEMS='index|papers|story|about|encyclopedia|encyclopedia-toc|encyclopedia-foreword'
def lang_of(f):
    m=re.match(rf'({STEMS})-([a-z]{{2}})\.html$',f)
    if m: return m.group(2)
    if f in('index.html','papers.html','story.html','about.html'): return 'en'
    m=re.match(r'.*_([a-z]{2})\.html$',f)
    return m.group(1) if m and m.group(1) in LANGS else None
def equiv(t,L):
    base={'index.html':'index','papers.html':'papers','story.html':'story','about.html':'about'}
    if t in base: stem=base[t]
    else:
        m=re.match(rf'({STEMS})-([a-z]{{2}})\.html$',t)
        if m: stem=m.group(1)
        else:
            m=re.match(r'(.*)_([a-z]{2})\.html$',t)
            return f'{m.group(1)}_{L}.html' if m else None
    if L=='en' and stem in('index','papers','story','about'): return stem+'.html'
    return f'{stem}-{L}.html'
JS=r'''<script id="langlinks">(function(){try{var P0=(location.pathname.split('/').pop()||'index.html'),P,T;

var LS='en|he|ru|de|ja|zh|ko|hi|es|fr',S='index|papers|story|about|encyclopedia|encyclopedia-toc|encyclopedia-foreword';
function lang(f){var m=f.match(new RegExp('^('+S+')-([a-z]{2})\\.html$'));if(m)return m[2];if(/^(index|papers|story|about)\.html$/.test(f))return 'en';m=f.match(new RegExp('_('+LS+')\\.html$'));return m?m[1]:null}
function eq(f,L){var m=f.match(/^(index|papers|story|about)\.html$/),s;if(m)s=m[1];else{m=f.match(new RegExp('^('+S+')-([a-z]{2})\\.html$'));if(m)s=m[1];else{m=f.match(/^(.*)_([a-z]{2})\.html$/);return m?m[1]+'_'+L+'.html':null}}
if(L==='en'&&/^(index|papers|story|about)$/.test(s))return s+'.html';return s+'-'+L+'.html'}
P=lang(P0)||document.documentElement.lang||'en';T=P;if(document.getElementById('backlang')){try{T=sessionStorage.getItem('lef_enc_from')||P}catch(e){}}
if(T==='he')return;document.addEventListener('click',function(e){if(e.defaultPrevented||e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
var a=e.target.closest&&e.target.closest('a[href]');if(!a||a.hasAttribute('hreflang')||a.hasAttribute('download')||a.closest('.lbar'))return;
var h=a.getAttribute('href');if(/^[a-z]+:|^\/\//i.test(h))return;var i=h.search(/[?#]/),f=i<0?h:h.slice(0,i),tail=i<0?'':h.slice(i);
if(/#raw/.test(tail)||!/\.html$/.test(f))return;var tl=lang(f);if(!tl||tl===T)return;var g=eq(f,T);if(!g||g===f)return;
e.preventDefault();fetch(g,{method:'HEAD'}).then(function(r){location.href=r.ok?g+tail:h}).catch(function(){location.href=h})},true)}catch(e){}})();</script>'''
changed=0
for f in sorted(files):
    L=lang_of(f)
    if f=='encyclopedia-foreword-he.html': L='he*'
    elif L=='he' and re.match(r'encyclopedia(-toc)?-he\.html$',f):
        s=open(f,encoding='utf-8').read(); o=s
        s=re.sub(r'href="(encyclopedia-foreword-[a-z]{2}\.html)#s[0-9]+"',r'href="\1"',s)
        if s!=o: open(f,'w',encoding='utf-8').write(s); changed+=1
        continue
    elif not L or L=='he': continue
    pass
    s=open(f,encoding='utf-8').read(); o=s
    if L!='he*':
        parts=re.split(r'(<div class="lbar">.*?</div></div>|<head>.*?</head>)',s,flags=re.S)
        def fixa(m):
            pre,t,anc,post=m.group(1),m.group(2),m.group(3) or '',m.group(4)
            if 'hreflang' in pre+post or 'download' in pre+post or anc.startswith('#raw'): return m.group(0)
            tl=lang_of(t)
            if not tl or tl==L: return m.group(0)
            e=equiv(t,L)
            if e and e in files: return f'<a{pre}href="{e}{anc}"{post}>'
            if tl=='he':
                e2=equiv(t,'en')
                if e2 and e2 in files: return f'<a{pre}href="{e2}{anc}"{post}>'
            return m.group(0)
        for k in range(len(parts)):
            if parts[k].startswith('<div class="lbar">') or parts[k].startswith('<head>'): continue
            parts[k]=re.sub(r'<a\b([^>]*?)href="([^"#?:]+\.html)(#[^"]*)?"([^>]*)>',fixa,parts[k])
        s=''.join(parts)
        if L!='en':
            s=s.replace('a.brand[href="index.html"]','a.brand[href^="index"]').replace('.top .in>a[href="index.html"]','.top .in>a[href^="index"]')
    s=re.sub(r'<script id="langlinks">.*?</script>','',s,flags=re.S)
    if s.count('</body>')==1:
        s=s.replace('</body>',JS+'</body>')
    s=re.sub(r'href="(encyclopedia-foreword-[a-z]{2}\.html)#s[0-9]+"',r'href="\1"',s)
    if s!=o:
        open(f,'w',encoding='utf-8').write(s); changed+=1
print('changed',changed)

# ---- PDF buttons (Zohar, 14.12.2026): Read as PDF · Download PDF · Contents, under the title of every entry
LBL={'he':('קריאה כ־PDF','הורדת PDF','תוכן העניינים'),'en':('Read as PDF','Download PDF','Contents'),
'es':('Leer en PDF','Descargar PDF','Índice'),'fr':('Lire en PDF','Télécharger le PDF','Table des matières'),
'de':('Als PDF lesen','PDF herunterladen','Inhaltsverzeichnis'),'ru':('Читать в PDF','Скачать PDF','Содержание'),
'ja':('PDFで読む','PDFをダウンロード','目次'),'zh':('以 PDF 阅读','下载 PDF','目录'),'ko':('PDF로 읽기','PDF 내려받기','목차'),
'hi':('PDF में पढ़ें','PDF डाउनलोड करें','विषय-सूची')}
CSS='<style id="pdfbtns-css">.pdfbtns{display:flex;flex-wrap:wrap;gap:10px;margin:22px 0 0}.pdfbtns a{display:inline-block;border:1px solid rgba(255,255,255,.6);color:#fff;border-radius:999px;padding:8px 18px;font-size:15px;text-decoration:none;font-family:Arial,Helvetica,sans-serif}.pdfbtns a.rd{background:#f2c9a0;border-color:#f2c9a0;color:#16294a;font-weight:700}.pdfbtns a:hover{background:#fff;color:#16294a}@media print{.pdfbtns{display:none}}</style>'
def tocof(L):
    return f'encyclopedia-toc-{L}.html' if os.path.exists(f'encyclopedia-toc-{L}.html') else f'encyclopedia-{L}.html'
pchanged=0
for f in sorted(glob.glob('enc_*_*.html'))+sorted(glob.glob('encyclopedia-foreword-*.html')):
    s=open(f,encoding='utf-8').read(); o=s
    m=re.search(r'href="(LEF_enc_[a-z0-9]+_[A-Z]{2}\.pdf)"',s)
    if not m: continue
    pdf=m.group(1); L=pdf[-6:-4].lower(); rd,dl,tc=LBL.get(L,LBL['en'])
    if '<header class="hero">' in s:
        s=re.sub(r'<div class="pdfbtns">.*?</div>','',s,flags=re.S)
        if CSS not in s: s=re.sub(r'<style id="pdfbtns-css">.*?</style>','',s,flags=re.S)
        row=f'<div class="pdfbtns"><a class="rd" href="pdf.html?f={pdf}">{rd}</a><a href="{pdf}" download>{dl}</a><a href="{tocof(L)}">{tc}</a></div>'
        s2,k=re.subn(r'(<header class="hero"><div class="in">.*?)(\s*</div></header>)',lambda mm:mm.group(1)+row+mm.group(2),s,count=1,flags=re.S)
        if k==1:
            s=s2 if CSS in s2 else s2.replace('</head>',CSS+'</head>',1)
    elif '<div class="btns">' in s:
        s=re.sub(r'<a class="btn primary" href="pdf\.html\?f=[^"]*">[^<]*</a>','',s)
        s=re.sub(r'<div class="btns"><a class="btn primary"([^>]*)>',r'<div class="btns"><a class="btn"\1>',s,count=1)
        s=s.replace('<div class="btns">',f'<div class="btns"><a class="btn primary" href="pdf.html?f={pdf}">{rd}</a>',1)
    if s!=o:
        open(f,'w',encoding='utf-8').write(s); pchanged+=1
print('pdf buttons',pchanged)

# ---- PDF page flow (Zohar, 14.12.2026): no heading left at the bottom of a page, no paragraph split across pages
PRINTFLOW=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'printflow.css.html'),encoding='utf-8').read().strip() if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),'printflow.css.html')) else None
fchanged=0
if PRINTFLOW:
    for f in sorted(glob.glob('enc_*_*.html'))+sorted(glob.glob('encyclopedia-foreword-*.html')):
        s=open(f,encoding='utf-8').read(); o=s
        if PRINTFLOW in s: continue
        s=re.sub(r'<style id="printflow">.*?</style>','',s,flags=re.S)
        s=s.replace('</head>',PRINTFLOW+'</head>',1)
        if s!=o: open(f,'w',encoding='utf-8').write(s); fchanged+=1
print('printflow',fchanged)
