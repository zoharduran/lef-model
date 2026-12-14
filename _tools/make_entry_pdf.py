import os,re,sys
from playwright.sync_api import sync_playwright
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+'/'
CSS=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'printflow.css.html'),encoding='utf-8').read().strip()
KEEP='''()=>{const H=(297-28)*96/25.4*0.9;
document.querySelectorAll('main section, main .box, main .card, main ul, main ol, main table, main .tw, main .eqs').forEach(e=>{if(e.getBoundingClientRect().height<H){e.style.breakInside='avoid';e.style.pageBreakInside='avoid'}});}'''
PAG=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'paginate.js'),encoding='utf-8').read()
def route(r):
    u=r.request.url
    if 'lef-model.com' not in u: return r.abort()
    f=u.split('lef-model.com/')[1].split('#')[0].split('?')[0] or 'index.html'
    r.fulfill(path=R+f) if os.path.exists(R+f) else r.fulfill(status=404,body='nf')
def run(pairs,outdir=None):
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path="/usr/bin/google-chrome"); pg=b.new_page(viewport={'width':703,'height':1000}); pg.route("**/*",route)
        for html,pdf in pairs:
            pg.goto('https://lef-model.com/'+html,wait_until='load'); pg.wait_for_timeout(150)
            pg.evaluate("()=>{document.querySelectorAll('details').forEach(d=>{if(!d.classList.contains('rawq'))d.open=true})}")
            if 'id="printflow"' not in pg.content(): pg.add_style_tag(content=re.sub(r'</?style[^>]*>','',CSS))
            pg.emulate_media(media='print')
            pg.evaluate(PAG)
            pg.pdf(path=(outdir or R)+pdf,format='A4',print_background=True,prefer_css_page_size=True)
        b.close()
if __name__=='__main__':
    run([(a,b_) for a,b_ in zip(sys.argv[1::2],sys.argv[2::2])],outdir=None)
