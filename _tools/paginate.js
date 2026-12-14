()=>{
 const PW=186*96/25.4, PH=(269*96/25.4)*0.94;
 const st=document.createElement('style');
 st.textContent='@media print{*{break-inside:auto!important;page-break-inside:auto!important;break-after:auto!important;page-break-after:auto!important}.lefpb{break-before:page!important;page-break-before:always!important;height:0;margin:0;padding:0;border:0}}';
 document.head.appendChild(st);
 const sel='main h1,main h2,main h3,main h4,main h5,main .lab,main p,main li,main .box,main .card,main .eq,main .eqs,main table,main figure,main pre,main summary,main .tw,main blockquote,main dl,main details:not([open])';
 let c=[...document.querySelectorAll(sel)].filter(e=>e.getBoundingClientRect().height>0);
 const H=e=>e.getBoundingClientRect().height;
 // keep the outermost candidate that fits on a page; drop candidates nested in it
 c=c.filter(e=>{let a=e.parentElement;while(a&&a!==document.body){if(c.includes(a)&&H(a)<PH*0.95)return false;a=a.parentElement}return true});
 // a candidate that contains other candidates and is too tall is not an atom itself
 c=c.filter(e=>!(H(e)>=PH*0.95&&c.some(o=>o!==e&&e.contains(o))));
 const top=e=>e.getBoundingClientRect().top+scrollY, bot=e=>e.getBoundingClientRect().bottom+scrollY;
 const isHead=e=>/^H[1-6]$/.test(e.tagName)||e.classList.contains('lab')||e.tagName==='SUMMARY'||(e.tagName==='P'&&/[:：]\s*$/.test(e.textContent)&&e.textContent.length<160);
 let ps=0; const breaks=[];
 for(let i=0;i<c.length;i++){
  const e=c[i], t=top(e), b=bot(e);
  if(t<ps) continue;
  if(b-ps<=PH) continue;
  if(b-t>PH){ // taller than a page: let it split, continue from where it ends
    let k=i; while(k>0&&isHead(c[k-1])&&top(c[k-1])>=ps) k--;
    if(k<i||t-ps>PH*0.35){ /* start it on a fresh page if a heading leads it or much space is used */ breaks.push(c[k]); ps=top(c[k]); }
    while(b-ps>PH) ps+=PH; continue; }
  let k=i; while(k>0&&isHead(c[k-1])&&top(c[k-1])>=ps&&i-k<3) k--;
  const tgt=c[k]; if(top(tgt)<=ps+1){ps+=PH;continue;}
  breaks.push(tgt); ps=top(tgt);
 }
 for(const e of breaks){const d=document.createElement('div');d.className='lefpb';e.parentNode.insertBefore(d,e);}
 return breaks.length;
}
