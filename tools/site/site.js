(function () {
  const up = document.body.dataset.up, q = document.getElementById('q'), box = document.getElementById('results');
  const button = document.getElementById('menu-button'), menu = document.getElementById('menu');
  let index = null, loading = null, on = -1, quiet = false;

  button.addEventListener('click', () => button.setAttribute('aria-expanded', menu.classList.toggle('open')));
  const current = menu.querySelector('[aria-current]');
  if (current && menu.scrollHeight > menu.clientHeight) menu.scrollTop = Math.max(0, current.offsetTop - menu.clientHeight / 2);

  function load() {
    if (!loading) loading = fetch(up + '/search.json').then(r => { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(d => { index = d; }).catch(e => { loading = null; throw e; });
    return loading;
  }

  function find(text) {
    const words = text.toLowerCase().split(/\s+/).filter(Boolean), hits = [];
    for (const [url, page, sections] of index) {
      for (const [title, anchor, body] of sections) {
        const t = title.toLowerCase(), b = body.toLowerCase(), p = page.toLowerCase();
        let score = 0;
        for (const w of words) {
          const s = (t.includes(w) ? 8 : 0) + (p.includes(w) ? 4 : 0) + (b.includes(w) ? 1 + Math.min(b.split(w).length - 1, 5) / 5 : 0);
          if (!s) { score = 0; break; }
          score += s;
        }
        if (!score) continue;
        if (words.length > 1 && (t.includes(words.join(' ')) || b.includes(words.join(' ')))) score += 6;
        hits.push({ score, url: up + '/' + url + (anchor ? '#' + anchor : ''), page, title, body, words });
      }
    }
    return hits.sort((a, b) => b.score - a.score).slice(0, 20);
  }

  function marked(into, text, words) {
    const parts = text.split(new RegExp('(' + words.map(w => w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|') + ')', 'gi'));
    parts.forEach((s, i) => { const n = document.createElement(i % 2 ? 'mark' : 'i'); if (i % 2) { n.textContent = s; into.append(n); } else into.append(s); });
  }

  function excerpt(hit) {
    const low = hit.body.toLowerCase(), first = Math.min(...hit.words.map(w => { const i = low.indexOf(w); return i < 0 ? Infinity : i; }));
    if (first === Infinity) return hit.body.slice(0, 140);
    const line = hit.body.lastIndexOf('\n', first) + 1, start = Math.max(line, first - 60);
    return (start > line ? '... ' : '') + hit.body.slice(start, start + 170).split('\n')[0];
  }

  function show(hits) {
    box.replaceChildren(); on = -1;
    if (!hits.length) { const p = document.createElement('p'); p.textContent = 'Nothing found. Try one word, a function name or an address without 0x.'; box.append(p); }
    for (const h of hits) {
      const a = document.createElement('a'), b = document.createElement('b'), s = document.createElement('small'), x = document.createElement('span');
      a.href = h.url; b.textContent = h.title; s.textContent = h.title === h.page ? '' : h.page; marked(x, excerpt(h), h.words);
      a.append(b, s, x); box.append(a);
    }
    box.hidden = false;
  }

  function run() {
    const text = q.value.trim();
    if (text.length < 2) { box.hidden = true; return; }
    load().then(() => { if (q.value.trim() === text) show(find(text)); }, () => {
      const p = document.createElement('p'); p.textContent = 'The search could not be loaded. Reload the page and try again.'; box.replaceChildren(p); box.hidden = false;
    });
  }

  q.addEventListener('focus', () => { load().catch(() => {}); if (!quiet) run(); quiet = false; });
  q.addEventListener('input', run);
  q.addEventListener('keydown', e => {
    const links = box.querySelectorAll('a');
    if (e.key === 'Escape') { box.hidden = true; q.blur(); return; }
    if (box.hidden || !links.length) return;
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault(); if (on >= 0) links[on].classList.remove('on');
      on = (on + (e.key === 'ArrowDown' ? 1 : links.length - (on < 0 ? 0 : 1))) % links.length;
      links[on].classList.add('on'); links[on].scrollIntoView({ block: 'nearest' });
    } else if (e.key === 'Enter') { e.preventDefault(); links[Math.max(on, 0)].click(); }
  });
  const find_box = q.closest('.find');
  find_box.addEventListener('focusout', e => { if (e.relatedTarget && !find_box.contains(e.relatedTarget)) box.hidden = true; });
  box.addEventListener('keydown', e => { if (e.key === 'Escape') { quiet = true; q.focus(); box.hidden = true; } });
  document.addEventListener('click', e => { if (!e.target.closest('.find') || e.target.closest('#results a')) box.hidden = true; });
  document.addEventListener('keydown', e => { if (e.key === '/' && !/^(INPUT|TEXTAREA)$/.test(document.activeElement.tagName)) { e.preventDefault(); q.focus(); } });
})();
