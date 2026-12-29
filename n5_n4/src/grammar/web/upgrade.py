"""Grammar web page: add search, wider text and fast rendering.  page.html (restyled page before the upgrade) -> release/html/Grammar N5-N4.html
python upgrade.py; python sizes.py; python upgrade.py    (sizes.py measures the placeholder heights in Chrome)"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parents[2]/'common'))
from paths import HTML, TEMPLATE
import re, json, collections
from pathlib import Path
H = Path(__file__).parent; rd = lambda n: (TEMPLATE/'grammar'/n).read_text(encoding='utf-8')
t = rd('page.html')
def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
sub('html{scroll-padding-top:76px}', 'html{scroll-padding-top:calc(var(--bar,57px) + 12px)}')
sub(':target{scroll-margin-top:76px}', ':target{scroll-margin-top:8px}')
sub('top:57px;height:calc(100vh - 57px);overflow:auto', 'top:var(--bar,57px);height:calc(100vh - var(--bar,57px));overflow:auto;contain:layout paint style')
sub('main{max-width:1060px;width:100%;margin:0 auto;padding:8px clamp(16px,3.5vw,48px) 80px}', '''/* side space = half of what a centred 1060px column would leave */
main{max-width:calc(530px + 50%);width:100%;margin:0 auto;padding:8px clamp(14px,1.75vw,24px) 80px}
/* only the parts near the screen are laid out and painted; --h / --m = measured height on desktop / phone (sizes.py) */
.cv{content-visibility:auto;contain-intrinsic-size:auto calc(var(--h)*1px);margin:-8px 0 -14px}
@media(max-width:720px){.cv{contain-intrinsic-size:auto calc(var(--m)*1px)}}
@media print{.cv{content-visibility:visible;margin:0}}''')
sub(' th,td{padding:3px 6px;line-height:1.6}', ' th,td{padding:2px 6px;line-height:1.6}')
# examples in two columns without a line between them (web and print)
for a_, b_ in [('.exs{margin:12px 0 16px;display:flex;flex-direction:column;gap:2px}', '/* examples side by side; one line on the left of the group, none between the two columns */\n.exs{margin:12px 0 16px;display:grid;grid-template-columns:1fr 1fr;gap:2px 28px;border-left:3px solid var(--aqua);padding-left:14px}\n.ex:only-child{grid-column:1/-1}\n@media(max-width:720px){.exs{grid-template-columns:minmax(0,1fr)}}'), ('padding:6px 0 8px 14px;border-left:3px solid var(--aqua)}', 'padding:6px 0 8px;align-content:start}'), (' .exs{display:grid;grid-template-columns:1fr 1fr;column-gap:5mm;row-gap:1mm}', ' .exs{grid-template-columns:1fr 1fr;gap:0 6mm;margin:3px 0 7px;padding-left:10px}.tw{margin:6px 0 9px!important}'), ('.ex{padding:2px 0 3px 10px}', '.ex{padding:1px 0 2px}')]: sub(a_, b_)
sub('.bar .sp{flex:1}', rd('search.css'))
sub('<span class="sp"></span>\n', rd('search.html') + '<div class="tg">\n')
sub('<button id="b-th" aria-pressed="false">Dark mode</button>\n', '<button id="b-th" aria-pressed="false">Dark mode</button>\n</div>\n')
sub('</body>', rd('search.js.html') + '</body>')
# contents list: follow jumps into the middle of a section
OLD='''    for (const e of es) if (e.isIntersecting) {
      const a = links.get(e.target.id); if (!a || a === last) continue;
'''
NEW='''    for (const e of es) if (e.isIntersecting) here(e.target.id);
  }, {rootMargin: '-70px 0px -75% 0px'});
'''
def cur(t):
    i=t.index('  const io = new IntersectionObserver(es => {\n'+OLD); end="  }, {rootMargin: '-70px 0px -75% 0px'});\n"; j=t.index(end,i)+len(end)
    body=t[i:j].split('continue;\n',1)[1].split('    }\n  }, {rootMargin')[0].replace('\n      ','\n    ')
    return t[:i]+'''  const here = id => {
    const a = links.get(id); if (!a || a === last) return;
'''+body.replace('      if (last)','    if (last)',1)+'''  };
  // after a jump into the middle of a section, show that section in the contents
  window.showSection = el => { const x = el?.closest('.extra'); if (x) return here(x.querySelector('h3').id); let n = el?.closest('.cv'); while (n && !(n.id && /^H[23]$/.test(n.tagName))) n = n.previousElementSibling; if (n) here(n.id); };
  const byHash = () => { const el = location.hash.length > 1 && document.getElementById(location.hash.slice(1)); if (el) showSection(el); };
  addEventListener('hashchange', byHash); byHash();
  const io = new IntersectionObserver(es => {
'''+NEW+t[j:]
t = cur(t)
# unit introductions: markdown that was left as plain text
t = re.sub(r'<p(?: class="\w+")?>.*?</p>', lambda m: re.sub(r'\*([^*]+)\*', r'<em>\1</em>', re.sub(r'\[([^\]]+)\]\((#[^)]+)\)', r'<a href="\2">\1</a>', m[0])), t, flags=re.S)
sz = json.loads((H/'sizes.json').read_text(encoding='utf-8')) if (H/'sizes.json').exists() else {}; cn = collections.Counter(); miss = 0
a = t.index('<h2 id="u0"') if '<h2 id="u0"' in t else re.search(r'<h2[^>]*id="u0"', t).start(); b = t.index('</main>')
t = t[:a] + re.sub(r'\[([^\]<]+)\]\((#[^)]+)\)', r'<a href="\2">\1</a>', t[a:b]) + t[b:]; b = t.index('</main>')
def chunk(h, i):
    global miss
    if not h.strip(): return h
    for g in ('div', 'table', 'section'): assert len(re.findall(f'<{g}[ >]', h)) == h.count(f'</{g}>'), i
    cn[i] += 1; k = f'{i}/{cn[i]}'; miss += k not in sz; d, m = sz.get(k) or (600, 1200)
    return f'\n<div class="cv" data-k="{k}" style="--h:{d};--m:{m}">{h}</div>\n'
out = []; i = ''
for p in re.split(r'(?=<h[234][ >])', t[a:b]):
    m = re.match(r'(<h([234])[ >].*?</h\2>)(.*)', p, re.S)
    if not m: out.append(p); continue
    x = re.search(r'^<h\d[^>]* id="([^"]+)"', m[1]); i = x[1] if x else i
    out.append(m[1] + chunk(m[3], i))
t = t[:a] + ''.join(out) + t[b:]
import fonts, notes, pager, secure; t = secure.add(fonts.face(pager.add(notes.add(t, 'G'), 'G')))
HTML['G'].write_text(t, encoding='utf-8', newline='\n'); print(sum(cn.values()), 'chunks,', miss, 'without measured height')
