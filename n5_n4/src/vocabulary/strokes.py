"""Collect the stroke order of every character used in the book from KanjiVG -> data/strokes.json
usage: python strokes.py                      (run after build.py; downloads only the characters that are still missing)
       python strokes.py <kanjivg-main.zip>   (rebuilds the whole file from the archive)
KanjiVG, (c) Ulrich Apel, CC BY-SA 3.0, https://kanjivg.tagaini.net"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parents[1]/'common'))
from paths import HTML, KNOWLEDGE
import re, sys, json, zipfile
from pathlib import Path
H = KNOWLEDGE/'vocabulary'; old = {} if len(sys.argv) > 1 else json.loads((H/'data/strokes.json').read_text(encoding='utf-8'))
if len(sys.argv) > 1: z = zipfile.ZipFile(sys.argv[1]); names = set(z.namelist()); get = lambda n: z.read(n).decode() if n in names else None
else:
    import urllib.request
    def get(n):
        try: return urllib.request.urlopen('https://raw.githubusercontent.com/KanjiVG/kanjivg/master/' + n, timeout=30).read().decode()
        except Exception: return None
s = HTML['V'].read_text(encoding='utf-8'); s = s[s.index('<main'):]; s = re.sub(r'<script.*?</script>', '', s, flags=re.S)
ch = sorted(set(re.findall('[ぁ-んァ-ヶー一-鿿々]', re.sub('<[^>]+>', '', s)))); out = old; miss = []
num = lambda m: re.sub(r'^(-?)0\.', r'\1.', f'{float(m[0]):.1f}'.rstrip('0').rstrip('.')) if '.' in m[0] else m[0]
for c in ch:
    if c in old: continue
    n = f'kanji/{ord(c):05x}.svg'
    t = get(n)
    if not t: miss.append(c); continue
    d = [re.sub(r'\s+', ' ', re.sub(r'\d*\.\d+', num, p)) for p in re.findall(r'<path id="[^"]*"[^>]* d="([^"]+)"', t)]
    xy = [f'{float(a):.0f},{float(b):.0f}' for a, b in re.findall(r'matrix\(1 0 0 1 ([\d.-]+) ([\d.-]+)\)', t)]
    if not d or len(d) != len(xy): print('check', c, len(d), len(xy))
    out[c] = [d, xy]
(H/'data/strokes.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
print(len(out), 'characters', sum(1 for c in out if c > '一'), 'kanji; missing', miss, (H/'data/strokes.json').stat().st_size)
