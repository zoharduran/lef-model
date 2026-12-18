/* Podcast play buttons: <button class="pl" data-src="audio/he/ep01.mp3" data-title="...">. One shared player. */
(function(){
  var css=document.createElement('style');
  css.textContent=".pl{display:inline-flex;align-items:center;justify-content:center;width:22px;height:22px;margin:0 6px;border:0;border-radius:50%;background:#1f3a5f;color:#fff;font-size:10px;line-height:1;cursor:pointer;vertical-align:middle;padding:0 0 0 2px}.pl.on{background:#9e2c20;padding:0}.pl.heard{background:#2e7d32}.pl:hover{filter:brightness(1.2)}#plbar{position:fixed;left:12px;right:12px;bottom:12px;z-index:9998;background:#fffdf7;border:1px solid #d9cfb8;border-radius:10px;box-shadow:0 4px 18px rgba(0,0,0,.18);padding:8px 12px;display:none;align-items:center;gap:10px;font:14px system-ui,sans-serif}#plbar.show{display:flex}#plbar .t{flex:0 1 auto;color:#1f3a5f;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:40%}#plbar audio{flex:1 1 auto;height:34px;min-width:120px}#plbar .x{border:0;background:none;font-size:20px;cursor:pointer;color:#666}.pl.wide{width:auto;height:auto;border-radius:6px;padding:8px 14px;font:600 15px system-ui,sans-serif;gap:6px}.pl.wide.on{padding:8px 14px}@media print{.pl,#plbar{display:none!important}}";
  document.head.appendChild(css);
  var bar,au,cur;
  function ensure(){ if(bar) return;
    bar=document.createElement('div'); bar.id='plbar';
    bar.innerHTML='<span class="t"></span><audio controls preload="none"></audio><button class="x" aria-label="close">×</button>';
    document.body.appendChild(bar); au=bar.querySelector('audio');
    bar.querySelector('.x').onclick=function(){au.pause();bar.classList.remove('show');mark(null);};
    au.addEventListener('pause',function(){if(cur){cur.classList.remove('on');lab(cur,false);}});
    au.addEventListener('play',function(){if(cur){cur.classList.add('on');lab(cur,true);}});
  }
  function lab(x,on){var l=x.getAttribute('data-label');x.textContent=(on?'❚❚':'▶')+(l?' '+l:'');}
  function mark(b){document.querySelectorAll('.pl.on').forEach(function(x){x.classList.remove('on');lab(x,false);});cur=b;}
  document.addEventListener('click',function(e){
    var b=e.target.closest&&e.target.closest('.pl'); if(!b) return; e.preventDefault(); e.stopPropagation();
    var m=(b.getAttribute('data-src')||'').match(/audio\/(\w+)\/ep(\d+)\.mp3/); if(m){location.href='listen-'+m[1]+'-ep'+m[2]+'.html#play';return;}
    ensure();
    var src=b.getAttribute('data-src');
    if(cur===b && !au.paused){au.pause();return;}
    if(cur!==b){mark(b); au.src=src; bar.querySelector('.t').textContent=b.getAttribute('data-title')||'';}
    bar.classList.add('show'); au.play();
  },true);
  function heard(){var h={};try{(JSON.parse(localStorage.getItem('lef_heard')||'[]')).forEach(function(k){h[k]=1;});}catch(e){}
    document.querySelectorAll('.pl[data-src]').forEach(function(b){var m=(b.getAttribute('data-src')||'').match(/audio\/(\w+)\/ep(\d+)\.mp3/);if(m&&h[m[1]+'/ep'+m[2]])b.classList.add('heard');});}
  if(document.readyState!=='loading')heard();else document.addEventListener('DOMContentLoaded',heard);
  window.addEventListener('pageshow',heard);
})();
