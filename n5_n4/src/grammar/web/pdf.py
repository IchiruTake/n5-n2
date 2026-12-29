"""Print release/html/Grammar N5-N4.html to A4 and add the front and back cover.  python pdf.py [a PDF whose first and last pages are the covers; default assets/cover/grammar/covers.pdf]  -> build/grammar/book.pdf (unsigned)"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parents[2]/'common'))
from paths import HTML, OUT, COVER, CHROME, ICON as ICON_DIR
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter
H = OUT['G']
ICON = (ICON_DIR/'icon-grammar.svg').read_text(encoding='utf-8').replace('<svg ', '<svg style="width:11px;height:11px;vertical-align:-2.5px;margin-right:5px" ')
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME); pg = b.new_page(); pg.goto(HTML['G'].as_uri(), wait_until='load'); pg.evaluate('document.fonts.ready.then(()=>1)'); pg.wait_for_timeout(1500)
    # dialogues stay in one piece and a little tighter, so that no single line lands alone on a new page
    pg.add_style_tag(content='@media print{.dlg,.goal{break-inside:avoid!important}p,li{orphans:3;widows:3}li{margin-bottom:2pt!important}.dl{padding:2px 0!important}.dl .jp{line-height:1.65!important}.dlg{padding:0 10px 2px!important;margin:6px 0!important}.dh{padding-top:4px!important}}')
    pg.pdf(path=str(H/'body.pdf'), prefer_css_page_size=True, print_background=True, outline=True, tagged=False, display_header_footer=True, header_template='<span></span>',
        footer_template='<div style="font-size:7px;width:100%;margin:0 12mm;display:flex;justify-content:space-between;color:#555;font-family:sans-serif;-webkit-print-color-adjust:exact"><span>' + ICON + 'Irodori N5–N4 Grammar Guide</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>')
    b.close()
w = PdfWriter(clone_from=str(H/'body.pdf')); cv = PdfReader(sys.argv[1] if len(sys.argv) > 1 else COVER/'grammar/covers.pdf').pages; w.insert_page(cv[0], 0); w.add_page(cv[-1])
w.add_metadata({'/Title': 'Irodori N5-N4 Grammar Book', '/Author': 'Pham Hoang Minh (Ichiru Take); Claude (Anthropic)'}); w.write(str(H/'book.pdf')); print(len(w.pages), 'pages')
