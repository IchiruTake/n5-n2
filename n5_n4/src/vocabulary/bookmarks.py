"""Add PDF bookmarks from the links of the printed contents pages."""
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parents[1]/'common'))
from paths import OUT
import re, pymupdf
from pathlib import Path
P = OUT['V']/'book.pdf'; d = pymupdf.open(P); toc = []
for n in range(1, 5):
    for l in d[n].get_links():
        if l['kind'] not in (pymupdf.LINK_GOTO, pymupdf.LINK_NAMED) or l.get('page', -1) < 0: continue
        t = ' '.join(d[n].get_textbox(l['from'] + (-1, 1, 1, -1)).split())
        if t in ('Disclaimer and thank you', 'Thank you, and a last note') or re.match(r'\d+\. ', t): toc.append([1, t, l['page']+1])
        elif re.match(r'\d+\.\d+ |Good to Know|Disclaimer$|Thank you$|References$|Authors$', t) and toc: toc.append([2, t, l['page']+1])
if toc: d.set_toc(toc); d.save(str(P)+'.tmp', garbage=3, deflate=True); d.close(); Path(str(P)+'.tmp').replace(P)
print(len(toc), 'bookmarks', [t for t in toc if t[0] == 1])
