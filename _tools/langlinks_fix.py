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
