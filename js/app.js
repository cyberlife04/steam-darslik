/* Elektron darslik: boshqaruv dasturi (navigatsiya, qidiruv, yozuv almashtirish, sozlamalar) */
{
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const BOOK = JSON.parse($('#toc-data').textContent);
  const store = {
    get(k, d) { try { const v = localStorage.getItem('dgu-ebook:' + k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem('dgu-ebook:' + k, JSON.stringify(v)); } catch (e) {} }
  };
  const esc = s => s.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  /* ---------- Kirill -> Lotin (o'zbek) ---------- */
  const MAP = { 'а':'a','б':'b','в':'v','г':'g','д':'d','ж':'j','з':'z','и':'i','й':'y','к':'k','л':'l','м':'m','н':'n','о':'o','п':'p','р':'r','с':'s','т':'t','у':'u','ф':'f','х':'x','ц':'ts','ч':'ch','ш':'sh','щ':'sh','ъ':'’','ы':'i','ь':'','э':'e','ю':'yu','я':'ya','ё':'yo','ў':'o‘','қ':'q','ғ':'g‘','ҳ':'h','е':'e' };
  const VOW = /[аеёиоуўэюяaeiou]/i;
  const isCyr = ch => /[Ѐ-ӿ]/.test(ch);
  const CHEM = { 'С': 'C', 'Н': 'H', 'О': 'O', 'Р': 'P', 'К': 'K' };
  function toLatin(s) {
    if (!/[Ѐ-ӿ]/.test(s)) return s;
    /* Kimyoviy formulalardagi kirill harflari (СН3, С1–С4) lotin belgilariga */
    s = s.replace(/(^|[^Ѐ-ӿA-Za-z])([СНОРК]{1,4})(?=$|[^Ѐ-ӿa-z])/g, (m, a, w) => a + [...w].map(c => CHEM[c]).join(''));
    let o = '';
    for (let i = 0; i < s.length; i++) {
      const ch = s[i], lo = ch.toLowerCase();
      if (!(lo in MAP)) { o += ch; continue; }
      let r = MAP[lo];
      const prev = s[i - 1] || '';
      if (lo === 'е' && (!prev || !isCyr(prev) || VOW.test(prev) || prev === 'ъ' || prev === 'ь' || prev === 'Ъ' || prev === 'Ь')) r = 'ye';
      if (lo === 'ц' && prev && !VOW.test(prev) && isCyr(prev)) r = 's';
      if (ch !== lo) {
        const nx = s[i + 1] || '', pv = prev;
        const caps = (nx && isCyr(nx) && nx === nx.toUpperCase() && nx !== nx.toLowerCase()) || (pv && isCyr(pv) && pv === pv.toUpperCase() && pv !== pv.toLowerCase() && !(nx && isCyr(nx)));
        r = caps ? r.toUpperCase() : r.charAt(0).toUpperCase() + r.slice(1);
      }
      o += r;
    }
    return o;
  }
  const norm = s => toLatin(s.toLowerCase()).replace(/[‘’'`ʻʼ]/g, '').replace(/\s+/g, ' ');

  let script = store.get('yozuv', 'lat');
  const orig = new WeakMap();
  function applyScript(root) {
    const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    let n;
    while ((n = w.nextNode())) {
      if (n.parentElement && n.parentElement.closest('[data-keep]')) continue;
      if (script === 'lat') {
        if (!orig.has(n)) { if (!/[Ѐ-ӿ]/.test(n.data)) continue; orig.set(n, n.data); }
        n.data = toLatin(orig.get(n));
      } else if (orig.has(n)) n.data = orig.get(n);
    }
  }
  function setScript(v) {
    script = v; store.set('yozuv', v);
    $('#scrBtn').textContent = v === 'lat' ? 'Кир' : 'Lot';
    $('#scrBtn').title = v === 'lat' ? 'Kirill yozuviga o‘tish' : 'Lotin yozuviga o‘tish';
    applyScript(document.body);
  }

  /* ---------- Mundarija ---------- */
  const tocEl = $('#tocList');
  tocEl.innerHTML = BOOK.map(c =>
    `<a href="#${c.id}" data-id="${c.id}">${c.label ? `<small>${esc(c.id === 'steam' ? 'STEAM' : c.label.split('–')[0])}</small>` : ''}${esc(c.title)}</a>` +
    (c.secs.length ? `<div class="secs" data-for="${c.id}">${c.secs.map(s => `<a href="#${s.id}">${esc(s.title)}</a>`).join('')}</div>` : '')
  ).join('');
  const secOwner = {};
  BOOK.forEach(c => c.secs.forEach(s => { secOwner[s.id] = c.id; }));

  /* ---------- Rasmlarni bob bo'yicha yuklash (p/<bob>.js) ---------- */
  window.IMG = map => { for (const k in map) $$('img[data-i="' + k + '"]').forEach(im => { im.src = map[k]; }); };
  const packed = new Set();
  function loadPack(id) {
    const sec = document.getElementById('c-' + id);
    if (!sec || !sec.hasAttribute('data-pack') || packed.has(id)) return;
    packed.add(id);
    const sc = document.createElement('script');
    sc.src = 'p/' + id + '.js';
    document.body.appendChild(sc);
  }

  /* ---------- Ko'rinishlar ---------- */
  const views = $$('[data-view]');
  let current = 'cover';
  function show(id, anchor) {
    const chIdx = BOOK.findIndex(c => c.id === id);
    views.forEach(v => { v.hidden = v.dataset.view !== (chIdx >= 0 ? 'reader' : id); });
    $$('section.ch').forEach(s => { s.hidden = s.id !== 'c-' + id; });
    $$('#tocList > a').forEach(a => a.classList.toggle('on', a.dataset.id === id));
    $$('#tocList .secs').forEach(d => d.classList.toggle('open', d.dataset.for === id));
    current = id;
    if (chIdx >= 0) {
      const c = BOOK[chIdx], pv = BOOK[chIdx - 1], nx = BOOK[chIdx + 1];
      $('#chLabel').textContent = c.label || 'Darslik';
      $('#chTitle').textContent = c.title;
      const pb = $('#prevBtn'), nb = $('#nextBtn');
      pb.hidden = !pv; nb.hidden = !nx;
      if (pv) pb.innerHTML = `<small>← Oldingi</small>${esc(pv.title)}`;
      if (nx) nb.innerHTML = `<small>Keyingi →</small>${esc(nx.title)}`;
      store.set('last', id);
      loadPack(id);
      applyScript($('#reader'));
    }
    document.body.classList.remove('nav');
    if (anchor) {
      const el = document.getElementById(anchor);
      if (el) { el.scrollIntoView(); el.classList.remove('hit'); void el.offsetWidth; el.classList.add('hit'); return; }
    }
    window.scrollTo(0, 0);
  }
  function route() {
    const h = decodeURIComponent(location.hash.slice(1));
    if (!h || h === 'cover') return show('cover');
    if (h === 'about') return show('about');
    if (secOwner[h]) return show(secOwner[h], h);
    if (BOOK.some(c => c.id === h)) return show(h);
    const el = document.getElementById(h);
    if (el && el.closest('section.ch')) return show(el.closest('section.ch').id.slice(2), h);
    show('cover');
  }
  addEventListener('hashchange', route);
  const go = id => { if (location.hash === '#' + id) route(); else location.hash = id; };
  $('#prevBtn').addEventListener('click', () => { const i = BOOK.findIndex(c => c.id === current); if (i > 0) go(BOOK[i - 1].id); });
  $('#nextBtn').addEventListener('click', () => { const i = BOOK.findIndex(c => c.id === current); if (i < BOOK.length - 1) go(BOOK[i + 1].id); });
  $('#startBtn').addEventListener('click', () => go(store.get('last', BOOK[0].id)));
  $('#homeBtn').addEventListener('click', () => go('cover'));
  $('#menuBtn').addEventListener('click', () => document.body.classList.toggle('nav'));
  $('.scrim').addEventListener('click', () => document.body.classList.remove('nav'));
  if (store.get('last', null)) $('#startBtn').textContent = 'O‘qishni davom ettirish';

  /* ---------- Shrift o'lchami ---------- */
  let fs = store.get('fs', 18);
  const setFs = v => { fs = Math.max(14, Math.min(26, v)); document.documentElement.style.setProperty('--fs', fs + 'px'); store.set('fs', fs); };
  setFs(fs);
  $('#fsDown').addEventListener('click', () => setFs(fs - 1));
  $('#fsUp').addEventListener('click', () => setFs(fs + 1));
  $('#scrBtn').addEventListener('click', () => setScript(script === 'lat' ? 'cyr' : 'lat'));

  /* ---------- Qidiruv ---------- */
  let index = null;
  function buildIndex() {
    index = [];
    let k = 0;
    $$('section.ch').forEach(sec => {
      const ch = BOOK.find(c => 'c-' + c.id === sec.id);
      $$('p,h3,h4,li,td', sec).forEach(el => {
        if (el.tagName === 'TD' && el.querySelector('p')) return;
        const raw = el.textContent;
        if (raw.trim().length < 3) return;
        if (!el.id) el.id = 'q' + (k++);
        index.push({ el, ch, id: el.id, n: norm(raw) });
      });
    });
  }
  function search(q) {
    const nq = norm(q.trim());
    const view = $('#results');
    if (nq.length < 2) { view.innerHTML = '<h1>Qidiruv</h1><p class="cnt">Kamida 2 ta harf kiriting.</p>'; return; }
    if (!index) buildIndex();
    const words = nq.split(' ').filter(Boolean);
    const hits = index.filter(r => words.every(w => r.n.includes(w)));
    const shown = hits.slice(0, 300);
    view.innerHTML = `<h1>Qidiruv: “${esc(q)}”</h1><p class="cnt">${hits.length} ta natija${hits.length > 300 ? ' (birinchi 300 tasi)' : ''}</p>` +
      shown.map(r => {
        const t = r.n, p = t.indexOf(words[0]);
        const a = Math.max(0, p - 70), b = Math.min(t.length, p + 160);
        let snip = esc((a ? '…' : '') + t.slice(a, b) + (b < t.length ? '…' : ''));
        words.forEach(w => { snip = snip.split(esc(w)).join(`<mark>${esc(w)}</mark>`); });
        return `<button data-go="${r.id}"><small>${esc((r.ch.label ? r.ch.label + ' · ' : '') + toLatin(r.ch.title))}</small>${snip}</button>`;
      }).join('');
    applyScript(view);
  }
  let tmr;
  const sIn = $('#q');
  sIn.addEventListener('input', () => {
    clearTimeout(tmr);
    tmr = setTimeout(() => {
      if (!sIn.value.trim()) { route(); return; }
      views.forEach(v => { v.hidden = v.dataset.view !== 'search'; });
      search(sIn.value); window.scrollTo(0, 0);
    }, 250);
  });
  $('#searchForm').addEventListener('submit', e => { e.preventDefault(); clearTimeout(tmr); views.forEach(v => { v.hidden = v.dataset.view !== 'search'; }); search(sIn.value); });
  $('#results').addEventListener('click', e => {
    const b = e.target.closest('[data-go]');
    if (!b) return;
    const el = document.getElementById(b.dataset.go);
    const chId = el.closest('section.ch').id.slice(2);
    if (location.hash !== '#' + chId) history.pushState(null, '', '#' + chId);
    show(chId, b.dataset.go);
  });

  /* ---------- O'z-o'zini tekshirish testlari ---------- */
  document.addEventListener('submit', e => {
    const f = e.target.closest('form.quiz');
    if (!f) return;
    e.preventDefault();
    const sets = $$('fieldset', f);
    let ok = 0;
    sets.forEach(fs => {
      $$('label', fs).forEach(l => l.classList.remove('ok', 'bad'));
      const pick = $('input:checked', fs);
      const right = $('input[data-ok]', fs);
      right.closest('label').classList.add('ok');
      if (pick === right) ok++;
      else if (pick) pick.closest('label').classList.add('bad');
    });
    $('.qres', f).textContent = `Натижа: ${ok} / ${sets.length}`;
  });
  document.addEventListener('reset', e => {
    const f = e.target.closest('form.quiz');
    if (!f) return;
    $$('label', f).forEach(l => l.classList.remove('ok', 'bad'));
    $('.qres', f).textContent = '';
  });

  /* ---------- O'qish jarayoni ---------- */
  const bar = $('.prog');
  addEventListener('scroll', () => {
    const h = document.documentElement.scrollHeight - innerHeight;
    bar.style.width = (current.startsWith('bob') || ['kirish', 'suzboshi', 'adabiyotlar', 'steam'].includes(current)) && h > 0 ? (scrollY / h * 100) + '%' : '0';
  }, { passive: true });
  addEventListener('keydown', e => {
    if (e.target.closest('input')) return;
    if (e.key === 'ArrowRight' && !$('#nextBtn').hidden && !$('#reader').hidden) $('#nextBtn').click();
    if (e.key === 'ArrowLeft' && !$('#prevBtn').hidden && !$('#reader').hidden) $('#prevBtn').click();
    if (e.key === '/') { e.preventDefault(); sIn.focus(); }
  });

  setScript(script);
  route();
}
