"""Vocabulary cover: the Grammar cover artwork (assets/cover/grammar/original) with a teal evening sky and vocabulary text.
usage: python make_cover.py [folder with *.woff2 fonts; default assets/font]   -> assets/cover/vocabulary: cover.svg, cover.png (300 dpi), cover.jpg, cover-small.jpg, cover.pdf and the back-cover files"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parents[1]/'common'))
from paths import COVER, FONT, ICON, OUT
import re, sys, json, cover
from pathlib import Path
H = COVER/'vocabulary'; st = json.load(open(OUT['V']/'stats.json'))
s = open(COVER/'grammar/original/irodori-n5-n4-cover-A4.svg', encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert a in s, a[:60]
    s = s.replace(a, b) if n == 0 else s.replace(a, b, n)
# evening-teal sky, so the two volumes are told apart at a glance
sky = re.search(r'<linearGradient id="animeSunsetSky".*?</linearGradient>', s, re.S).group(0)
rep(sky, '''<linearGradient id="animeSunsetSky" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#0F2E3D"/><stop offset="24%" stop-color="#17505C"/><stop offset="48%" stop-color="#3B8A8C"/><stop offset="66%" stop-color="#A9C7AE"/><stop offset="82%" stop-color="#F6D9A0"/><stop offset="100%" stop-color="#FFC98A"/></linearGradient>''')
rep('Romantic Anime Golden-Hour A4 Cover','Anime Evening A4 Cover'); rep('Grammar Book','Vocabulary Book',0)
rep('いろどり日本語文法','いろどり日本語語彙'); rep('font-family="Shippori Mincho, serif">文</text>','font-family="Shippori Mincho, serif">語</text>')
rep('GRAMMAR BOOK','VOCABULARY BOOK'); rep('Starter, Elementary 1 &amp; 2 — Everyday Japanese Through Stories','Starter, Elementary 1 &amp; 2, with Genki I–II')
rep('fill="#B83B2A">文','fill="#B83B2A">語'); rep('fill="#B83B2A">法','fill="#B83B2A">彙')
rep('font-family="Shippori Mincho, serif">文</text>','font-family="Shippori Mincho, serif">語</text>'); rep('font-family="Shippori Mincho, serif">法</text>','font-family="Shippori Mincho, serif">彙</text>')
# word chain -> one verb and its forms
a = s.index('<!-- SHIRITORI'); b = s.index('<!-- Thin divider inside Obi -->')
F = [('む','dictionary form'),('みます','polite'),('まない','don’t'),('んで','and / please'),('んだ','did'),('める','can')]
o = ['<g transform="translate(122, 992)"><text x="0" y="14" fill="url(#goldFoilCE)" font-size="11" font-weight="700" letter-spacing="2.4" font-family="Zen Kaku Gothic New, sans-serif">ONE VERB, EVERY FORM  ·  飲む (nomu) to drink</text><g fill="none" stroke="url(#goldFoilCE)" stroke-width="1.4" stroke-dasharray="3 3" opacity=".82">']
o += [f'<path d="M{x*116+90} 48 Q{x*116+103} 38 {x*116+116} 48"/>' for x in range(5)] + ['</g>']
for i, (t, en) in enumerate(F):
    f = '#C93F34' if i == 0 else '#FFF7EB'; c = '#FFFDF8' if i == 0 else '#2B2421'; h = '#FFE394' if i == 0 else '#C93F34'
    o.append(f'<g transform="translate({i*116},26)"><rect width="90" height="46" rx="10" fill="{f}" fill-opacity=".96" stroke="#DFBC74" stroke-width="1.2"/><text x="45" y="24" text-anchor="middle" fill="{c}" font-size="17" font-weight="800" font-family="Shippori Mincho, serif">飲<tspan fill="{h}">{t}</tspan></text><text x="45" y="39" text-anchor="middle" fill="{"#FFE8EC" if i==0 else "#6E5A52"}" font-size="9" font-weight="600" font-family="Zen Kaku Gothic New, sans-serif">{en}</text></g>')
s = s[:a] + ''.join(o) + '</g>\n' + s[b:]
rep('translate(136, 1104)','translate(150, 1096)')
rep('>108</text>', f'>{st["CORE"]:,}</text>'); rep('SECTIONS · 20 UNITS','CORE WORDS · 320 KANJI')
rep('≈ 49 h', f'≈ {st["SAVI"]} h'); rep('SAVED (~34% FASTER)','SAVED VS IRODORI LISTS')
open(H/'cover.svg','w',encoding='utf-8').write(s)
fd = Path(sys.argv[1]) if len(sys.argv) > 1 else FONT; cover.front(s, H, fd)
# back cover: same layout as the back cover of the Grammar book, in the colours of this volume
Z = 'font-family="Zen Kaku Gothic New, sans-serif"'; M = 'font-family="Zen Maru Gothic, Zen Kaku Gothic New, sans-serif"'; n = lambda x: f'{x:,}'
T = lambda x, y, t, c, z, w=400, f=Z, x2='': f'<text x="{x}" y="{y}" fill="{c}" font-size="{z}" font-weight="{w}" {f} {x2}>{t}</text>'
k = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 595 842"><rect width="595" height="842" fill="#EFECE6"/>', '<rect width="14" height="842" fill="#17505C"/>',
     T(60, 88, 'ABOUT THIS BOOK', '#17505C', 14, 700, x2='letter-spacing="2.5"'), T(60, 138, 'Every word you need.', '#2B2421', 31, 700, M), T(60, 177, 'Every form, every kanji.', '#1E7479', 31, 700, M)]
for i, t in enumerate(['Textbook word lists mix words you need every day with words', 'you meet once. This book sorts the lists of Irodori Starter,', 'Elementary 1 &amp; 2 and Genki I–II into 30 clear units by topic,', 'and keeps the rare words in their own “Good to know” tables.']): k.append(T(60, 226 + i * 24, t, '#5A4D46', 16))
C = [(f'{n(st["CORE"])} core words', f'{n(st["N5"])} N5 · {n(st["N4"])} N4 · {st["N3"]} N3, each with an example sentence', '#1E7479'), ('320 kanji', '120 N5 + 200 N4, with kun and on words, strokes and pictures', '#A3492C'),
     (f'{st["VERBS"]} verbs + {st["ADJS"]} adjectives', 'every form in tables, with the changed part in colour', '#6E4B3D'), (f'≈ {st["SAVI"]} h saved', f'≈ {st["HOURS"]} h of core words vs. ≈ {st["TI"]} h for the full Irodori lists', '#1E7479')]
for i, (a, b2, c) in enumerate(C): k += [f'<rect x="60" y="{326 + i * 90}" width="475" height="76" rx="12" fill="#fff" stroke="#A47864" stroke-opacity=".28"/>', T(82, 359 + i * 90, a, c, 21, 700, M), T(82, 383 + i * 90, b2, '#665850', 14)]
# one kanji, two readings, instead of a barcode
k += ['<g transform="translate(60,708)"><rect width="300" height="76" rx="10" fill="#17505C"/>', T(22, 53, '生', '#FFE394', 42, 700, 'font-family="Shippori Mincho, serif"'), T(84, 32, '生きる  ikiru', '#fff', 15, 700), T(84, 57, '先生  sensei', '#fff', 15, 700), T(212, 32, 'kun · to live', '#CFE6E4', 12.5), T(212, 57, 'on · teacher', '#CFE6E4', 12.5), '</g>',
      '<g transform="translate(474,708)"><rect width="61" height="76" rx="8" fill="#B83B2A"/>', T(30.5, 34, '語', '#FFF7EB', 27, 700, 'font-family="Shippori Mincho, serif" text-anchor="middle"'), T(30.5, 64, '彙', '#FFF7EB', 27, 700, 'font-family="Shippori Mincho, serif" text-anchor="middle"'), '</g>',
      T(60, 812, 'IRODORI &amp; GENKI N5–N4 VOCABULARY BOOK · PARTNER OF THE GRAMMAR BOOK', '#8A7A70', 10.5, 700, x2='letter-spacing="1.2"'), '</svg>']
k.insert(-1, (ICON/'icon-vocabulary.svg').read_text(encoding='utf-8').replace('<svg ', '<svg x="471" y="62" width="64" height="64" '))
(H/'back-cover.svg').write_text('\n'.join(k), encoding='utf-8')
cover.render('\n'.join(k), H, 'back-cover', 1588, fd)
