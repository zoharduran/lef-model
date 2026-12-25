/* Podcast listen pages: highlighted transcript, click-to-seek, and continuous play
   (when an episode ends, the next one loads and plays in the same player, without a click). */
(function(){
  var a=document.getElementById('lsa'); if(!a) return;
  var css=document.createElement('style');
  css.textContent='.ls-auto{display:flex;align-items:center;gap:8px;margin-top:8px;font:15px system-ui,sans-serif;color:#1f3a5f;cursor:pointer}.ls-auto input{width:20px;height:20px}';
  document.head.appendChild(css);
  var EN=(document.documentElement.lang||'').slice(0,2)!=='he';
  var ps=[],cur=-1;
  function bind(){
    ps=[].slice.call(document.querySelectorAll('#lst span'));cur=-1;
    ps.forEach(function(p){p.onclick=function(){a.currentTime=+p.dataset.t;a.play();};});
  }
  /* keep the highlighted sentence in the middle of the free area below the sticky player
     (computed by hand: some TV browsers ignore scrollIntoView options and align to the top, under the player) */
  var smooth='scrollBehavior' in document.documentElement.style;
  function show(el){
    var r=el.getBoundingClientRect(), vh=window.innerHeight||document.documentElement.clientHeight;
    var pl=document.querySelector('.ls-player'), top=pl?pl.getBoundingClientRect().bottom:0; if(top<0) top=0;
    var free=vh-top, y=(window.pageYOffset||document.documentElement.scrollTop)+r.top-top-Math.max(0,(free-r.height)/2);
    if(r.top>=top+free*0.2 && r.bottom<=vh-free*0.2) return;
    y=Math.max(0,y);
    if(smooth) window.scrollTo({top:y,behavior:'smooth'}); else window.scrollTo(0,y);
  }
  function upd(){
    if(!ps.length) return;
    var t=a.currentTime,i=0;
    for(var k=0;k<ps.length;k++) if(+ps[k].dataset.t<=t) i=k;
    if(t<+ps[0].dataset.t) i=-1;
    if(i===cur) return; cur=i;
    ps.forEach(function(p,k){p.classList.toggle('cur',k===i);p.classList.toggle('done',k<i);});
    if(i>=0) show(ps[i]);
  }
  function meta(){
    try{
      if('mediaSession' in navigator && window.MediaMetadata){
        var h=document.querySelector('main h1');
        navigator.mediaSession.metadata=new MediaMetadata({title:h?h.textContent:document.title,artist:EN?'Zohar Duran':'זהר דוראן',album:EN?'The LEF Model Encyclopedia':'האנציקלופדיה של מודל LEF'});
        navigator.mediaSession.setActionHandler('nexttrack',function(){goNext(true);});
      }
    }catch(e){}
  }
  var auto=true; try{auto=localStorage.getItem('lef_autonext')!=='0';}catch(e){}
  var box=document.createElement('label'); box.className='ls-auto';
  box.innerHTML='<input type="checkbox"'+(auto?' checked':'')+'> '+(EN?'Continue to the next episode':'המשך אוטומטי לפרק הבא');
  var pl=document.querySelector('.ls-player'); if(pl) pl.appendChild(box);
  box.querySelector('input').onchange=function(){auto=this.checked;try{localStorage.setItem('lef_autonext',auto?'1':'0');}catch(e){}};
  function nextHref(){var n=document.querySelector('.ls-nav a.primary');return n?n.getAttribute('href'):null;}
  function goNext(force){
    if(!auto && !force) return;
    var h=nextHref(); if(!h) return;
    fetch(h).then(function(r){return r.text();}).then(function(t){
      var d=new DOMParser().parseFromString(t,'text/html'), na=d.getElementById('lsa');
      if(!na){location.href=h+'#play';return;}
      ['main .ls-top','main h1','#lst','.ls-nav'].forEach(function(sel){
        var o=document.querySelector(sel),n=d.querySelector(sel); if(o&&n) o.innerHTML=n.innerHTML;
      });
      document.title=d.title;
      try{history.replaceState(null,'',h+'#play');}catch(e){}
      a.src=na.getAttribute('src'); bind(); meta(); window.scrollTo(0,0);
      var p=a.play(); if(p&&p.catch) p.catch(function(){location.href=h+'#play';});
    }).catch(function(){location.href=h+'#play';});
  }
  function markHeard(){try{var m=(a.getAttribute('src')||'').match(/audio\/(\w+)\/ep(\d+)\.mp3/);if(!m)return;var k=m[1]+'/ep'+m[2];var h=JSON.parse(localStorage.getItem('lef_heard')||'[]');if(h.indexOf(k)<0){h.push(k);localStorage.setItem('lef_heard',JSON.stringify(h));}}catch(e){}}
  a.addEventListener('play',markHeard);
  a.addEventListener('timeupdate',upd);
  a.addEventListener('ended',function(){goNext(false);});
  bind(); meta();
  if(location.hash==='#play'){var p=a.play(); if(p&&p.catch) p.catch(function(){});}
})();
