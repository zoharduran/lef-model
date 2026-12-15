/* Click any figure or picture to see it full screen. Click again, press Esc or tap × to close. */
(function(){
  var css='.lbx-zoom{cursor:zoom-in}'+
  '#lbx{position:fixed;inset:0;z-index:99999;background:rgba(8,12,20,.94);display:none;align-items:center;justify-content:center;cursor:zoom-out;touch-action:pinch-zoom}'+
  '#lbx.on{display:flex}'+
  '#lbx .lbx-in{max-width:96vw;max-height:92vh;display:flex;align-items:center;justify-content:center}'+
  '#lbx img{max-width:96vw;max-height:92vh;width:auto;height:auto;object-fit:contain;background:#fff;box-shadow:0 0 40px rgba(0,0,0,.6)}'+
  '#lbx svg{width:96vw;height:92vh;background:#fff}'+
  '#lbx .lbx-x{position:fixed;top:10px;right:14px;font:600 34px/1 Arial,sans-serif;color:#fff;background:none;border:0;cursor:pointer;padding:6px 10px}'+
  '#lbx .lbx-cap{position:fixed;left:0;right:0;bottom:0;padding:8px 16px;color:#e8ecf2;font:14px/1.45 Arial,sans-serif;background:rgba(0,0,0,.55);max-height:22vh;overflow:auto;text-align:center}'+
  '@media print{#lbx{display:none!important}.lbx-zoom{cursor:auto}}';
  var st=document.createElement('style');st.id='lbx-css';st.textContent=css;document.head.appendChild(st);
  var box,inner,cap;
  function build(){box=document.createElement('div');box.id='lbx';box.setAttribute('role','dialog');
    box.innerHTML='<button class="lbx-x" aria-label="close">×</button><div class="lbx-in"></div><div class="lbx-cap"></div>';
    document.body.appendChild(box);inner=box.querySelector('.lbx-in');cap=box.querySelector('.lbx-cap');
    box.addEventListener('click',close);}
  function open(node,src,caption){if(!box)build();inner.innerHTML='';
    if(src){var i=new Image();i.src=src;i.alt='';inner.appendChild(i);}else{var c=node.cloneNode(true);c.removeAttribute('width');c.removeAttribute('height');c.style.cssText='';c.setAttribute('preserveAspectRatio','xMidYMid meet');inner.appendChild(c);}
    if(caption){cap.textContent=caption;cap.style.display='block';cap.dir=document.documentElement.dir||'auto';}else cap.style.display='none';
    box.classList.add('on');document.documentElement.style.overflow='hidden';}
  function close(){if(box){box.classList.remove('on');inner.innerHTML='';document.documentElement.style.overflow='';}}
  document.addEventListener('keydown',function(e){if(e.key==='Escape')close();});
  function captionOf(el){var f=el.closest('figure');if(f){var fc=f.querySelector('figcaption');if(fc)return fc.textContent.trim();}return '';}
  function eligible(el){
    if(el.closest('nav,.top,.lbar,.pdfbtns,header .home,#lbx,button'))return false;
    if(el.tagName==='IMG'){var w=el.naturalWidth||el.width,h=el.naturalHeight||el.height;if(w&&w<140&&h<140)return false;
      var a=el.closest('a');if(a&&!/\.(jpe?g|png|gif|webp|svg)(\?|#|$)/i.test(a.getAttribute('href')||''))return false;return true;}
    if(el.tagName.toLowerCase()==='svg'){if(!el.closest('figure,.fig,.figure'))return false;var r=el.getBoundingClientRect();return r.width>160;}
    return false;}
  function mark(){var els=document.querySelectorAll('main img, article img, .wrap img, figure img, figure svg, .fig svg');
    for(var k=0;k<els.length;k++){var el=els[k];if(el.dataset.lbx)continue;el.dataset.lbx='1';
      if(el.tagName==='IMG'&&!el.complete){el.addEventListener('load',function(){if(eligible(this))this.classList.add('lbx-zoom')});}
      if(eligible(el))el.classList.add('lbx-zoom');}}
  document.addEventListener('click',function(e){var el=e.target.closest&&e.target.closest('img.lbx-zoom, svg.lbx-zoom');
    if(!el)return;e.preventDefault();e.stopPropagation();
    if(el.tagName==='IMG'){var a=el.closest('a');var src=(a&&/\.(jpe?g|png|gif|webp)(\?|#|$)/i.test(a.getAttribute('href')||''))?a.href:(el.currentSrc||el.src);open(el,src,captionOf(el));}
    else open(el,null,captionOf(el));},true);
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',mark);else mark();
  window.addEventListener('load',mark);
})();
