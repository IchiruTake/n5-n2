"""One chapter at a time on screen, with Previous / Next, and the reading place kept in the browser (localStorage).
The same file in the Grammar and the Vocabulary book: change it in both.   page = pager.add(page, 'G' or 'V')
- Every chapter (h2 of main) is one <section class="ch">. The others are hidden; Ctrl+F turns them into hidden="until-found", so the browser finds their text and opens them. Print shows everything.
- The reading place is found again by the TEXT of the section title and of the line, then by number, so it survives a new version of the file.
- The storage key depends only on the name below, never on the content. Do not change the names: readers would lose their place."""
import re, html, hashlib
NAME = {'G': 'irodori-n5-n4-grammar', 'V': 'irodori-genki-n5-n4-vocabulary'}
KEY = {b: ''.join(hashlib.sha512(f'{n}/reading-place/{i}'.encode()).hexdigest() for i in range(4)) for b, n in NAME.items()}  # 4 x SHA-512 = 512 characters
CSS = '''<style>
.pgn{display:none}
@media screen{
.pg:not(.pgr) .ch{display:none}
.pg:not(.p1) .hero{display:none}
.pg .ch>h2:first-child{margin-top:20px}
.pg .pgn{display:grid;grid-template-columns:1fr auto 1fr;gap:12px;align-items:stretch;margin:56px 0 0;padding-top:22px;border-top:1px solid var(--line)}
.pgn a{display:flex;flex-direction:column;justify-content:center;min-height:56px;padding:9px 18px;border-radius:14px;border:1.5px solid var(--aq);color:var(--aq);background:var(--panel);text-decoration:none;line-height:1.35;font-weight:700}
.pgn a small{font-weight:500;font-size:13px}
.pgn .nx{grid-column:3;text-align:right;background:var(--aq);color:var(--panel)}
.pgn .pv{grid-column:1}.pgn span{grid-column:2;grid-row:1;align-self:center;color:var(--mute);font-size:14px;white-space:nowrap}
.pgn a:hover{filter:brightness(1.08)}.pgn a:focus-visible{outline:3px solid var(--mocha);outline-offset:2px}
}
@media screen and (max-width:720px){.pg .pgn{grid-template-columns:1fr 1fr;gap:10px}.pgn .nx{grid-column:2}.pgn a{padding:9px 12px;font-size:15px}.pgn span{grid-column:1/-1;grid-row:2;justify-self:center}}
@media print{.ch[hidden]{display:block!important;content-visibility:visible!important}#rsm{display:none!important}}
#rsm{position:fixed;left:50%;bottom:22px;transform:translateX(-50%);z-index:40;display:flex;gap:12px;align-items:center;max-width:min(620px,94vw);box-sizing:border-box;padding:9px 10px 9px 18px;border-radius:14px;background:var(--ink);color:var(--bg);font-size:14.5px;line-height:1.4;box-shadow:0 12px 34px rgba(0,0,0,.3)}
#rsm[hidden]{display:none}#rsm button{font:inherit;font-weight:700;min-height:40px;padding:4px 14px;border-radius:10px;border:1px solid currentColor;background:none;color:inherit;cursor:pointer;white-space:nowrap}
</style>
'''
# runs before the page is drawn: no flash of the first chapter when the reader continues in another one
HEAD = '''<script>
{ const r = document.documentElement; r.classList.add('pg'); let s; try { s = JSON.parse(localStorage.getItem('@KEY@')); } catch (e) {}
  if (!(location.hash.length > 1 || s && !s.p1)) r.classList.add('p1'); }
</script>
'''
JS = r'''<div id="rsm" role="status" hidden><span></span><button type="button">Go to the start</button></div>
<script>
{
  const KEY = '@KEY@', root = document.documentElement, chs = [...document.querySelectorAll('main > .ch')], BL = 'tr,.ex,.dl,.pat,li,p,h2,h3,h4';
  const byId = h => { try { return h.length > 1 ? document.getElementById(decodeURIComponent(h.slice(1))) : null; } catch (e) { return null; } };
  const txt = e => e.textContent.replace(/\s+/g, ' ').trim().slice(0, 80), bare = s => s.replace(/^[\d.\s]+/, '');
  const line = () => document.querySelector('.bar').offsetHeight + 12;
  let now = -1, busy = 0;
  // --- one chapter on screen
  const show = i => {
    if (i < 0 || i === now) return false; now = i;
    chs.forEach((c, k) => k === i ? c.removeAttribute('hidden') : c.setAttribute('hidden', ''));
    root.classList.toggle('p1', i === 0); return true;
  };
  const chOf = el => chs.indexOf(el?.closest?.('main > .ch'));
  // stay on the target while fonts and placeholder heights settle; any input of the reader ends it
  const hold = (el, y) => {
    const me = ++busy, t0 = performance.now(); let still = 0;
    const go = () => { if (me !== busy || !el.isConnected) return; const d = el.getBoundingClientRect().top - (y ?? line());
      if (Math.abs(d) > 1) { const a = scrollY; scrollBy({top: d, behavior: 'instant'}); still = scrollY === a ? still + 1 : 0; } else still++;
      if (still < 12 && performance.now() - t0 < 2500) requestAnimationFrame(go); else { busy++; save(); } }; go();
  };
  for (const e of ['wheel', 'touchstart', 'pointerdown', 'keydown']) addEventListener(e, () => busy++, {capture: true, passive: true});
  const open = (el, y) => { show(chOf(el)); window.showSection?.(el); hold(el, y); };
  // --- the reading place: section title + text of the line at the top + its distance from the top
  const place = () => {
    const top = line(), m = chs[now].getBoundingClientRect(), x = m.left + Math.min(m.width / 2, 260); let b = null;
    if (now === 0 && scrollY < 40) return {p1: 1, h: location.hash};
    for (let y = top; y < top + 160 && !b; y += 14) { b = document.elementFromPoint(x, y)?.closest(BL); if (b && chOf(b) !== now) b = null; }
    b ??= chs[now].querySelector('h2');
    let hd = null; for (const h of chs[now].querySelectorAll('h2[id],h3[id]')) { if (h !== b && !(h.compareDocumentPosition(b) & 4)) break; hd = h; }
    if (!hd) hd = chs[now].querySelector('h2[id]');
    const same = lines(hd).filter(e => txt(e) === txt(b));
    return {c: chs[now].querySelector('h2:last-of-type').id, s: hd.id, t: txt(hd), l: txt(b), n: Math.max(0, same.indexOf(b)), i: lines(hd).indexOf(b), y: Math.round(b.getBoundingClientRect().top), h: location.hash};
  };
  const lines = hd => { const c = hd.closest('.ch'), hs = [...c.querySelectorAll('h2[id],h3[id]')], nx = hs[hs.indexOf(hd) + 1]; return [...c.querySelectorAll(BL)].filter(e => e === hd || (hd.compareDocumentPosition(e) & 4) && (!nx || e !== nx && nx.compareDocumentPosition(e) & 2)); };
  const find = p => {
    if (!p?.t) return null; const same = h => h && bare(txt(h)) === bare(p.t), all = [...document.querySelectorAll('.ch h2[id],.ch h3[id]')], id = document.getElementById(p.s);
    // a title such as "Good to Know" stands in many chapters: first the same number, then the same chapter, then anywhere
    const hit = same(id) ? id : all.find(h => same(h) && chOf(h) === chOf(document.getElementById(p.c))) || all.find(same), hd = hit || id || document.getElementById(p.c);
    if (!hd || chOf(hd) < 0) return null; if (!hit) return [hd]; const ls = lines(hd), eq = ls.filter(e => txt(e) === p.l);
    const el = eq[p.n] || eq[0]; return el ? [el, p.y, hd] : [hd, undefined, hd];
  };
  let tm = 0;
  const save = () => { clearTimeout(tm); tm = 0; if (now < 0 || matchMedia('print').matches) return; const p = place(), s = JSON.stringify(p);
    try { localStorage.setItem(KEY, s); } catch (e) {} try { history.replaceState({pl: p}, ''); } catch (e) {} };
  addEventListener('scroll', () => { if (!tm) tm = setTimeout(save, 400); }, {passive: true});
  addEventListener('pagehide', save); document.addEventListener('visibilitychange', () => { if (document.hidden) save(); });
  // --- links, Back / Forward, Ctrl+F
  document.addEventListener('click', e => {
    const a = e.target.closest?.('a[href^="#"]'); if (!a || e.ctrlKey || e.metaKey || e.shiftKey || e.button) return;
    const el = byId(a.getAttribute('href')); if (chOf(el) < 0 || el.closest('#contents')) return;
    save(); show(chOf(el)); setTimeout(() => { if (e.defaultPrevented) { save(); return; } window.showSection?.(el); hold(el); });
  }, true);
  addEventListener('popstate', e => { const f = e.state?.pl; if (f?.p1) { show(0); scrollTo(0, 0); return; } const r = f && find(f); if (r) open(r[0], r[1]); else { const el = byId(location.hash); if (chOf(el) >= 0) open(el); else if (!location.hash) { show(0); scrollTo(0, 0); } } });
  // Ctrl+F searches the other chapters too. Not before: Chrome reads the text of the page after loading and would lay out the whole book (4-7 s)
  addEventListener('keydown', e => { if (e.key === 'F3' || (e.ctrlKey || e.metaKey) && /^[fg]$/i.test(e.key)) chs.forEach(c => c.hidden && c.setAttribute('hidden', 'until-found')); }, true);
  chs.forEach((c, i) => c.addEventListener('beforematch', () => { busy++; show(i); setTimeout(() => window.showSection?.(c.querySelector('.cv')), 60); }));
  // --- start: the link in the address, else the saved place, else the first page
  history.scrollRestoration = 'manual';
  let old = null; try { old = JSON.parse(localStorage.getItem(KEY)); } catch (e) {}
  const el = byId(location.hash), r = old && !old.p1 && (!location.hash || old.h === location.hash || chOf(el) < 0) ? find(old) : null;
  const box = document.getElementById('rsm');
  if (r) { show(chOf(r[0])); root.classList.add('pgr'); open(r[0], r[1]);
    box.firstChild.textContent = 'You are back at: ' + txt(r[2] || r[0]); box.hidden = false; let off; const cnt = () => off = setTimeout(() => box.hidden = true, 8000); document.readyState === 'complete' ? cnt() : addEventListener('load', cnt);
    box.lastChild.onclick = () => { clearTimeout(off); box.hidden = true; save(); history.pushState(null, '', location.pathname + location.search); busy++; show(0); scrollTo(0, 0); save(); }; }
  else if (chOf(el) >= 0) { show(chOf(el)); root.classList.add('pgr'); open(el); }
  else { show(0); root.classList.add('pgr'); }
}
</script>
'''
def add(t, b):
    a = t.index('<main'); a = t.index('>', a) + 1; z = t.index('</main>'); m = t[a:z]
    cut = [x.start() for x in re.finditer(r'<h2(?: class="[^"]*")? id="(?:note|u\d+|end)"', m)]
    assert len(cut) == len(re.findall(r'<h2[ >]', m[cut[0]:])), 'every h2 after the contents must start a chapter'
    cut[0] = 0; parts = [m[i:j] for i, j in zip(cut, cut[1:] + [len(m)])]
    for p in parts:
        for g in ('div', 'section', 'table', 'ul', 'ol'): assert len(re.findall(f'<{g}[ >]', p)) == p.count(f'</{g}>'), (g, p[:80])
    hs = [re.findall(r'<h2(?: class="[^"]*")? id="((?:note|u\d+|end))"[^>]*>(.*?)</h2>', p, re.S)[0] for p in parts]
    name = [re.sub(r'\s+', ' ', html.unescape(re.sub(r'<rp>.*?</rp>|<rt>.*?</rt>|<[^>]+>', '', x))).strip() for _, x in hs]
    out = []
    for i, p in enumerate(parts):
        pv = f'<a class="pv" href="#{hs[i-1][0]}"><small>‹ Previous</small>{html.escape(name[i-1])}</a>' if i else ''
        nx = f'<a class="nx" href="#{hs[i+1][0]}"><small>Next ›</small>{html.escape(name[i+1])}</a>' if i + 1 < len(parts) else ''
        out.append(f'<section class="ch">\n{p}<nav class="pgn" aria-label="Chapters">{pv}<span>{i+1} / {len(parts)}</span>{nx}</nav>\n</section>\n')
    t = t[:a] + '\n' + ''.join(out) + t[z:]
    assert t.count('</head>') == 1 and t.count('</body>') == 1
    k = lambda s: s.replace('@KEY@', KEY[b])
    return t.replace('</head>', CSS + k(HEAD) + '</head>').replace('</body>', k(JS) + '</body>')
