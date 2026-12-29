"""Fonts of the web pages. The pages ask Google Fonts first; if that fails, the browser takes the copy in release/html/fonts/.
python src/common/fonts.py             make the copy new: pull the fonts from Google Fonts, or use assets/font/ if the pull fails
python src/common/fonts.py --offline   use assets/font/ only
-> release/html/fonts/*.woff2 (only the characters of the books) and assets/template/site/fonts.css. Run it after new characters came into the books, then build the pages again."""
import io, sys, urllib.request
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parents[0]))
from paths import FONT, PAGES, RELEASE, TEMPLATE
FACES = [('Zen Kaku Gothic New', 400, 'zenkakugothicnew/ZenKakuGothicNew-Regular'), ('Zen Kaku Gothic New', 500, 'zenkakugothicnew/ZenKakuGothicNew-Medium'),
         ('Zen Kaku Gothic New', 700, 'zenkakugothicnew/ZenKakuGothicNew-Bold'), ('Zen Maru Gothic', 700, 'zenmarugothic/ZenMaruGothic-Bold')]
CSS = TEMPLATE/'site/fonts.css'; LINK = '<link rel="preconnect" href="https://fonts.googleapis.com">'
def face(page, where=''):
    """Put the fallback before the Google link: of two rules for the same font the later one wins, and the earlier one is used when the later one cannot be loaded."""
    assert page.count(LINK) == 1; return page.replace(LINK, '<style>\n' + CSS.read_text(encoding='utf-8').replace('url(fonts/', f'url({where}fonts/') + '</style>\n' + LINK)
def ranges(use, have):
    """Short list of ranges that holds every used character of the font and no used character that the font does not have (it would be downloaded for nothing)."""
    out = []
    for c in sorted(use):
        if c not in have: out.append(None)
        elif out and out[-1]: out[-1][1] = c
        else: out.append([c, c])
    return ','.join(f'U+{a:X}' + (f'-{b:X}' if b > a else '') for a, b in filter(None, out))
def pull(path):
    with urllib.request.urlopen(f'https://raw.githubusercontent.com/google/fonts/main/ofl/{path}.ttf', timeout=30) as r: return r.read()
def main(offline):
    from fontTools import subset
    from fontTools.ttLib import TTFont
    out = PAGES/'fonts'; out.mkdir(exist_ok=True)
    use = {ord(c) for p in RELEASE.rglob('*.html') for c in p.read_text(encoding='utf-8')} | set(range(0x20, 0x7f)); css = []
    for fam, w, path in FACES:
        name = f"{fam.lower().replace(' ', '-')}-{w}"; src = 'Google Fonts'
        try:
            if offline: raise OSError('offline')
            f = TTFont(io.BytesIO(pull(path)), recalcTimestamp=False)
        except Exception as e: src = f'assets/font ({e})'; f = TTFont(FONT/f"{fam.lower().replace(' ', '-')}-japanese-{w}-normal.woff2", recalcTimestamp=False)
        have = set(f.getBestCmap()); o = subset.Options(); o.flavor = 'woff2'; o.name_IDs = ['*']; o.notdef_outline = True; o.layout_features = ['*']
        s = subset.Subsetter(o); s.populate(unicodes=use & have); s.subset(f); f.flavor = 'woff2'; f.save(out/f'{name}.woff2')
        css.append(f"@font-face{{font-family:'{fam}';font-weight:{w};font-display:swap;src:url(fonts/{name}.woff2) format('woff2');unicode-range:{ranges(use, have)}}}\n")
        print(name, len(use & have), 'characters', (out/f'{name}.woff2').stat().st_size // 1024, 'KB from', src)
    CSS.write_text('/* fallback when Google Fonts cannot be reached (src/common/fonts.py) */\n' + ''.join(css), encoding='utf-8', newline='\n')
if __name__ == '__main__': main('--offline' in sys.argv)
