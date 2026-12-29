"""Book icons for the two volumes. usage: python make_icons.py <zen-maru-gothic-japanese-900-normal.woff2> <out dir>
-> icon-grammar.svg/.png/.ico, icon-vocabulary.svg/.png/.ico. The glyph is an outline (Zen Maru Gothic, SIL OFL), so no font is needed to show the icon."""
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parents[1]/'common'))
from paths import CHROME
import sys, io
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from PIL import Image
from playwright.sync_api import sync_playwright
F = TTFont(sys.argv[1]); O = Path(sys.argv[2]); O.mkdir(exist_ok=True); GS = F.getGlyphSet(); CM = F.getBestCmap()
def glyph(c, cx, cy, size):
    g = GS[CM[ord(c)]]; b = BoundsPen(GS); g.draw(b); x0, y0, x1, y1 = b.bounds; k = size / max(x1 - x0, y1 - y0)
    p = SVGPathPen(GS, ntos=lambda v: f'{v:.2f}'.rstrip('0').rstrip('.')); g.draw(TransformPen(p, (k, 0, 0, -k, cx - k * (x0 + x1) / 2, cy + k * (y0 + y1) / 2))); return p.getCommands()
def svg(c, bg, spine, rib, name, small=False):
    # a closed book seen from the front: spine, cover, bookmark ribbon, page edge; the small version keeps only spine, ribbon and a larger glyph
    body = f'<rect width="64" height="64" rx="13" fill="{bg}"/><path d="M13 0H{11 if small else 12}V64H13A13 13 0 0 1 0 51V13A13 13 0 0 1 13 0Z" fill="{spine}"/>'
    if small: body += f'<path d="M{47} 0H57V15L52 10.5L47 15Z" fill="{rib}"/><path d="{glyph(c, 37, 37, 45)}" fill="#FFFAF0"/>'
    else: body += f'<path d="M46 0H56V17.5L51 13L46 17.5Z" fill="{rib}"/><path d="{glyph(c, 36, 36, 33)}" fill="#FFFAF0"/><path d="M12 57.5H58.5" stroke="#FFFAF0" stroke-opacity=".9" stroke-width="2.2"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="{name}">{body}</svg>'
V = {'grammar': ('文', '#7A4D3B', '#4F3026', '#85CED1', 'Grammar book icon'), 'vocabulary': ('語', '#1A6A73', '#0E444C', '#F6C667', 'Vocabulary book icon')}
TINY = {'語': '言'}  # at 16 px 語 is a blur, so only its left part is drawn (言, word)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME)
    def png(s, n):
        pg = b.new_page(viewport={'width': n, 'height': n}); pg.set_content(f'<style>*{{margin:0}}svg{{display:block;width:{n}px;height:{n}px}}</style>{s}'); r = pg.screenshot(omit_background=True); pg.close(); return Image.open(io.BytesIO(r)).convert('RGBA')
    for k, a in V.items():
        big, sm, tiny = svg(*a), svg(*a, small=True), svg(TINY.get(a[0], a[0]), *a[1:], small=True)
        (O/f'icon-{k}.svg').write_text(big, encoding='utf-8'); (O/f'icon-{k}-small.svg').write_text(sm, encoding='utf-8'); png(big, 512).save(O/f'icon-{k}.png'); png(big, 180).save(O/f'icon-{k}-180.png', optimize=True)
        im = [png(tiny if n < 20 else sm if n <= 32 else big, n) for n in (16, 24, 32, 48, 64, 128, 256)]; im[0].save(O/f'icon-{k}-16.png'); im[2].save(O/f'icon-{k}-32.png'); im[-1].save(O/f'icon-{k}.ico', sizes=[i.size for i in im], append_images=im[:-1])
    b.close()
import base64
for k in V:   # ready-made lines for the <head> of the web page
    u = lambda f: 'data:image/png;base64,' + base64.b64encode((O/f).read_bytes()).decode()
    (O/f'head-{k}.html').write_text(f'<link rel="icon" type="image/png" sizes="16x16" href="{u(f"icon-{k}-16.png")}">\n<link rel="icon" type="image/png" sizes="32x32" href="{u(f"icon-{k}-32.png")}">\n<link rel="apple-touch-icon" href="{u(f"icon-{k}-180.png")}">\n', encoding='utf-8')
