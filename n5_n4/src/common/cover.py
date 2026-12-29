"""Render a cover drawing (SVG, A4) with the fonts of assets/font. Used by vocabulary/make_cover.py.
python cover.py  -> the front cover of the Grammar book from original/irodori-n5-n4-cover-A4.svg: cover.png (300 dpi), cover.jpg, cover-small.jpg, cover.pdf, and the front page of covers.pdf"""
import re
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
from paths import COVER, FONT, CHROME
NAME = {'shippori-mincho-b1': 'Shippori Mincho', 'zen-kaku-gothic-new': 'Zen Kaku Gothic New', 'zen-maru-gothic': 'Zen Maru Gothic'}
def css(folder=FONT):
    o = ''
    for f in sorted(Path(folder).glob('**/*.woff2')):
        m = re.match(r'(shippori-mincho-b1|zen-kaku-gothic-new|zen-maru-gothic)-(japanese|latin|latin-ext)-(\d+)-normal', f.name)
        if m: o += "@font-face{font-family:'%s';font-weight:%s;src:url('%s') format('woff2');unicode-range:%s}" % (NAME[m[1]], m[3], f.resolve().as_uri(), 'U+2E80-9FFF,U+FF00-FFEF,U+3000-30FF' if m[2] == 'japanese' else 'U+0-24F,U+2000-22FF')
    return o
def render(svg, folder, stem, width, fonts=FONT):
    """folder/stem.png (width in pixels) and folder/stem.pdf"""
    t = Path(folder)/f'_{stem}.html'
    t.write_text(f'<!doctype html><meta charset=utf-8><style>{css(fonts)}@page{{size:210mm 297mm;margin:0}}body{{margin:0}}svg{{display:block;width:210mm;height:297mm}}svg svg{{width:auto;height:auto}}</style>{svg}', encoding='utf-8')
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME); pg = b.new_page(viewport={'width': 794, 'height': 1123}, device_scale_factor=width/794)
            pg.goto(t.as_uri()); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(1200)
            pg.screenshot(path=str(Path(folder)/f'{stem}.png')); pg.pdf(path=str(Path(folder)/f'{stem}.pdf'), prefer_css_page_size=True, print_background=True); b.close()
    finally: t.unlink()
def front(svg, folder, fonts=FONT):
    """cover.png and cover.jpg with 300 dpi, cover-small.jpg for the README and the website, cover.pdf"""
    folder = Path(folder); render(svg, folder, 'cover', 2480, fonts)
    im = Image.open(folder/'cover.png').convert('RGB'); im.save(folder/'cover.png', dpi=(300, 300), optimize=True); im.save(folder/'cover.jpg', quality=90, dpi=(300, 300))
    im.resize((600, 849), Image.LANCZOS).save(folder/'cover-small.jpg', quality=88, optimize=True); print(folder.name, im.size)
if __name__ == '__main__':
    from pypdf import PdfReader, PdfWriter
    G = COVER/'grammar'; front((G/'original/irodori-n5-n4-cover-A4.svg').read_text(encoding='utf-8'), G)
    back = PdfReader(str(G/'covers.pdf')).pages[-1]; w = PdfWriter(); w.append(str(G/'cover.pdf')); w.add_page(back); w.write(str(G/'covers.pdf')); print('covers.pdf:', len(w.pages), 'pages')
