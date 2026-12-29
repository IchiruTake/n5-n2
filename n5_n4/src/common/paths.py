"""Folders of n5_n4, used by every script. Generated working files go to build/ (ignored by Git), finished books to release/ in the root of the repository, which is also the website."""
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
ASSETS, KNOWLEDGE, SRC, BUILD = (BASE/x for x in ('assets', 'knowledge', 'src', 'build')); RELEASE = BASE.parent/'release'
SHARED, ICON, FONT, COVER, TEMPLATE = KNOWLEDGE/'shared', ASSETS/'icon', ASSETS/'font', ASSETS/'cover', ASSETS/'template'
PAGES, PDFS = RELEASE/'html', RELEASE/'pdf'
HTML = {'G': PAGES/'Grammar N5-N4.html', 'V': PAGES/'Vocabulary N5-N4.html'}
OUT = {'G': BUILD/'grammar', 'V': BUILD/'vocabulary'}
CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe'
for _p in (*OUT.values(), PAGES, PDFS): _p.mkdir(parents=True, exist_ok=True)
