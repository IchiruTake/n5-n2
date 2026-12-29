"""Print release/html/Vocabulary N5-N4.html to A4 (Chrome through Playwright) and put the cover in front and the back cover at the end. -> build/vocabulary/book.pdf (unsigned)"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parents[1]/'common'))
from paths import HTML, OUT, COVER, CHROME, ICON as ICON_DIR
from pathlib import Path
from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter
H = OUT['V']; CV = COVER/'vocabulary'
ICON = (ICON_DIR/'icon-vocabulary.svg').read_text(encoding='utf-8').replace('<svg ', '<svg style="width:11px;height:11px;vertical-align:-2.5px;margin-right:5px" ')
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME); pg = b.new_page(); pg.goto(HTML['V'].as_uri(), wait_until='load'); pg.wait_for_timeout(1500); pg.evaluate('fillKanji()')
    pg.pdf(path=str(H/'body.pdf'), prefer_css_page_size=True, print_background=True, outline=True, tagged=False, display_header_footer=True, header_template='<span></span>',
        footer_template='<div style="font-size:7px;width:100%;text-align:center;color:#777;font-family:sans-serif;-webkit-print-color-adjust:exact">' + ICON + 'Irodori &amp; Genki N5–N4 Vocabulary · <span class="pageNumber"></span> / <span class="totalPages"></span></div>')
    b.close()
w = PdfWriter(clone_from=str(H/'body.pdf'))
w.insert_page(PdfReader(str(CV/'cover.pdf')).pages[0], 0)
w.add_page(PdfReader(str(CV/'back-cover.pdf')).pages[0])
w.add_metadata({'/Title': 'Irodori & Genki N5-N4 Vocabulary Book', '/Author': 'Pham Hoang Minh (Ichiru Take); Claude (Anthropic)'}); w.write(str(H/'book.pdf')); print(len(w.pages), 'pages')
