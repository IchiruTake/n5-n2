"""Measure the height of every chunk (.cv) of index.html on a desktop and a phone -> sizes.json. Run after content or layout changes, then build again."""
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parents[2]/'common'))
from paths import HTML, CHROME
import json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright
H = Path(__file__).parent
def measure(size):
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME); pg = b.new_page(viewport=size); pg.goto(HTML['G'].as_uri(), wait_until='load')
        pg.add_style_tag(content='.cv,.ch{content-visibility:visible!important;display:block!important}'); pg.evaluate('document.fonts.ready.then(()=>1)'); pg.wait_for_timeout(2500)
        r = pg.evaluate("Object.fromEntries([...document.querySelectorAll('.cv')].map(e=>[e.dataset.k,Math.round(e.offsetHeight)]))"); b.close(); return r
with ThreadPoolExecutor(2) as ex: a, m = ex.map(measure, [{'width': 1600, 'height': 900}, {'width': 390, 'height': 850}])
json.dump({k: [a[k], m[k]] for k in a}, open(H/'sizes.json', 'w'), indent=0); print(len(a), 'chunks,', sum(a.values()), 'px desktop,', sum(m.values()), 'px phone')
