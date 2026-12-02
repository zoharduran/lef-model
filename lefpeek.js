/* LEF encyclopedia: hover preview for links to other entries (desktop only).
   Shows the code, title and the whole "מה זה" section of the target entry, with a button to the full entry. */
(function () {
  if (!window.matchMedia || !matchMedia('(hover: hover) and (pointer: fine)').matches) return;
  var cache = {}, box, hideT, showT, cur = null;

  var css = document.createElement('style');
  css.textContent =
    '.lefpeek{position:absolute;z-index:60;width:min(460px,90vw);max-height:60vh;overflow:auto;background:#fffdf7;' +
    'border:1px solid #d8cfb8;border-right:4px solid #1f3a5f;border-radius:8px;box-shadow:0 6px 24px rgba(0,0,0,.18);' +
    'padding:12px 16px 14px;direction:rtl;text-align:right;font:15px/1.6 Heebo,Arial,sans-serif;color:#1d2430}' +
    '.lefpeek .pc{font:600 12px "IBM Plex Mono",monospace;color:#b23a2e;letter-spacing:.3px}' +
    '.lefpeek .pt{font-weight:700;font-size:16.5px;color:#1f3a5f;margin:2px 0 8px}' +
    '.lefpeek p,.lefpeek div{margin:0 0 6px}' +
    '.lefpeek .pg{display:inline-block;margin-top:6px;background:#1f3a5f;color:#fff!important;text-decoration:none!important;' +
    'padding:5px 14px;border-radius:16px;font-weight:600;font-size:14px}' +
    '@media print{.lefpeek{display:none!important}}';
  document.head.appendChild(css);

  function load(href) {
    if (cache[href]) return cache[href];
    cache[href] = fetch(href).then(function (r) { return r.text(); }).then(function (t) {
      var d = new DOMParser().parseFromString(t, 'text/html');
      var h = [].filter.call(d.querySelectorAll('h2'), function (x) { return x.textContent.trim() === 'מה זה'; })[0];
      if (!h) return null;
      var parts = [], n = h.nextElementSibling;
      for (; n; n = n.nextElementSibling) {
        if (n.tagName === 'H2' || n.classList.contains('lab')) break;
        if (n.textContent.trim()) parts.push(n.outerHTML);
      }
      var title = (d.querySelector('h1') || {}).textContent || '';
      var hero = d.querySelector('.hero') || d.body;
      var m = (hero.textContent || '').match(/[אבגדנ]-\d+(?:\.\d+)*/);
      return { code: m ? m[0] : '', title: title.trim(), html: parts.join('') };
    }).catch(function () { return null; });
    return cache[href];
  }

  function place(a) {
    var r = a.getBoundingClientRect(), bw = box.offsetWidth, bh = box.offsetHeight;
    var top = r.bottom + 8, left = r.right - bw;
    if (top + bh > innerHeight - 8 && r.top - bh - 8 > 8) top = r.top - bh - 8;
    left = Math.max(8, Math.min(left, innerWidth - bw - 8));
    box.style.top = (top + scrollY) + 'px'; box.style.left = (left + scrollX) + 'px';
  }

  function show(a) {
    var href = a.getAttribute('href').split('#')[0];
    cur = a;
    load(href).then(function (info) {
      if (cur !== a || !info || !info.html) return;
      if (!box) {
        box = document.createElement('div'); box.className = 'lefpeek';
        box.addEventListener('mouseenter', function () { clearTimeout(hideT); });
        box.addEventListener('mouseleave', hide);
        document.body.appendChild(box);
      }
      box.innerHTML = '<div class="pc">' + info.code + '</div><div class="pt">' + info.title + '</div>' +
        info.html + '<a class="pg" href="' + a.getAttribute('href') + '">לערך המלא ←</a>';
      box.style.display = 'block'; place(a);
    });
  }
  function hide() { hideT = setTimeout(function () { cur = null; if (box) box.style.display = 'none'; }, 250); }

  document.addEventListener('mouseover', function (e) {
    var a = e.target.closest && e.target.closest('a[href^="enc_"]');
    if (!a || a.closest('.lefpeek') || /enc_story_he/.test(a.getAttribute('href'))) return;
    if (a.getAttribute('href').split('#')[0] === location.pathname.split('/').pop()) return;
    clearTimeout(hideT); clearTimeout(showT);
    showT = setTimeout(function () { show(a); }, 300);
    a.addEventListener('mouseleave', function () { clearTimeout(showT); hide(); }, { once: true });
  });
})();
