"""Put the new text of build/grammar/index.html (made by build.py) into the web page: body, sidebar and contents list.  -> assets/template/grammar/page.html
Order: build.py, web/fill.py, web/upgrade.py, web/sizes.py, web/upgrade.py"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parents[2]/'common'))
from paths import OUT, TEMPLATE
import re
from pathlib import Path
H = TEMPLATE/'grammar'; rd = lambda n: (H/n).read_text(encoding='utf-8')
src, page = (OUT['G']/'index.html').read_text(encoding='utf-8'), rd('page.html')
def span(t, s, e):
    i = re.search(s, t).start(); return i, t.index(e, i)
for s, e in [(r'<aside class="sb"', '</aside>'), (r'<ol class="toc">', '</ol>\n</section>'), (r'<h2[^>]*id="u0"', '</main>')]:
    if s.startswith('<ol'): e = '</ol>' if e not in src else e
    a, b = span(src, s, e); c, d = span(page, s, e); page = page[:c] + src[a:b] + page[d:]
page = re.sub(r'/\*<blocks>\*/.*?/\*</blocks>\*/\n?', '', page, flags=re.S)
page = page.replace('</style>\n<main id="main">', '/*<blocks>*/\n' + rd('blocks.css') + '/*</blocks>*/\n</style>\n<main id="main">', 1)
assert '/*<blocks>*/' in page
(H/'page.html').write_text(page, encoding='utf-8', newline='\n'); print(len(page), 'characters')
