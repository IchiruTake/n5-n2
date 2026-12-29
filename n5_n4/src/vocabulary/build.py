#!/usr/bin/env python3
"""Build the vocabulary book: knowledge/vocabulary -> release/html/Vocabulary N5-N4.html. Reuses the furigana engine of the Grammar book (jp.py, romaji.py)."""
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parents[1]/'common'))
from paths import HTML, TEMPLATE
import re, json, glob, html, collections, os, sys
import markdown
from bs4 import BeautifulSoup
import jp as B, romaji as R, conj as C, kread
B._RO = R
_al = B.align
_rom = R.romaji
RFIX = [(r'ku (nai|nakatta)\b', r'ku\1'), (r'(\w) gatsu\b', r'\1gatsu'), (r'\b([Ss])hinkansende\b', r'\1hinkansen de'), (r'gakkou(wa|ni)\b', r'gakkou \1'), (r'\b([Oo]nna|[Oo]toko)nohito\b', r'\1 no hito'), (r'\b([Mm])ou(sukoshi|hitotsu|ichido)\b', r'\1ou \2'), (r"\b([Kk])onnichiha\b", r"\1onnichiwa"), (r"\b([Kk])onbanha\b", r"\1onbanwa"), (r"\b([Oo])kage-samade\b", r"\1kagesama de"), (r"\b([Oo])genkide\b", r"\1genki de"), (r"\b([Yy])ou koso\b", r"\1oukoso"), (r"\b([Aa])no u\b", r"\1nou"), (r"\b([Dd])ou mo\b", r"\1oumo"), (r"san'yade\b", "san'ya de"), (r"([Nn])ihon go\b", r"\1ihongo")]
def romaji(*a, **k):
    r = _rom(*a, **k)
    for p, q in RFIX: r = re.sub(p, q, r)
    r = re.sub(r'っ\s*ch', 'tch', r); r = re.sub(r'っ\s*([a-z])', r'\1\1', r)
    return r
R.romaji = romaji
def align(w, k):
    # never put a reading over kana
    return re.sub(r'<ruby>([ぁ-ヿー]+)<rp>\(</rp><rt>[^<]*</rt><rp>\)</rp></ruby>', r'\1', _al(w, k))
B.align = align
ROOT, HERE, WORK = B.ROOT, B.HERE, B.WORK
esc = html.escape
TYPES = {'n':'noun','adv':'adverb','exp':'phrase','conj':'link','pro':'pronoun','ctr':'counter','suf':'ending','q':'question','adn':'before noun'}
def badge(T):
    if T[0] == '1': return '<span class="ty v1">Godan</span>'
    if T[0] == '2': return '<span class="ty v2">Ichidan</span>'
    if T[0] == '3': return '<span class="ty v3">Irregular</span>'
    if T == 'i': return '<span class="ty ai">い-adj</span>'
    if T == 'na': return '<span class="ty an">な-adj</span>'
    return f'<span class="ty">{TYPES[T]}</span>'
isv = lambda T: T[0] in '123'
isa = lambda T: T in ('i', 'na')
err = []

# ---------------------------------------------------------------- romaji helpers
PART = re.compile('^(気分が|具合が|都合が|せきが|音が|熱が|鍵を|お風呂に|電話を|気を|気に|気が|役に|写真を|傘を|風邪を|のどが|お腹が|背が|頭が|仲が|ご覧に)(.+)$')
PK = {'気分が':'きぶん が','具合が':'ぐあい が','都合が':'つごう が','せきが':'せき が','音が':'おと が','熱が':'ねつ が','鍵を':'かぎ を','お風呂に':'おふろ に','電話を':'でんわ を','気を':'き を','気に':'き に','気が':'き が','役に':'やく に','写真を':'しゃしん を','傘を':'かさ を','風邪を':'かぜ を','のどが':'のど が','お腹が':'おなか が','背が':'せ が','頭が':'あたま が','仲が':'なか が','ご覧に':'ごらん に'}
def k2r(k):
    if 'を' in k and k != 'を': return ' o '.join(k2r(x) if x else '' for x in k.split('を')).strip()
    r = re.sub(r"n'(?=[^aiueoy])", 'n', R.kana2romaji(k))
    return R.compounds(re.sub(r"n'$", 'n', r))
STEM = {}
def spaced(w, k):
    st = STEM.get(w)
    if st and k.startswith(st): return st.replace('を', ' を') + ' ' + k[len(st):]
    m = PART.match(w)
    if m:
        p = PK[m.group(1)]
        return p + ' ' + k[len(p.replace(' ', '')):]
    return k
KRO = [(r'\b(otoko|onna)no(hito|ko)\b', r'\1 no \2'), (r'\b(motte|tsurete)(iku|kuru)\b', r'\1 \2'), (r'\bmukaeniiku\b', 'mukae ni iku'), (r'\b(sono|kono)(hi|ko|mae|aida)\b', r'\1 \2')]
def kro(w, k):
    out = []
    for c in spaced(w, k).split(' '): out.append('o' if c == 'を' else k2r(c))
    out = ' '.join(out)
    for p, q in KRO: out = re.sub(p, q, out)
    return R.compounds(out)
def h2ro(h):
    h = re.sub(r'</?strong>', '', h)
    segs = []
    for m in R._RUBY.finditer(h):
        if m.group(1) is not None: segs.append((html.unescape(m.group(1)), m.group(2)))
        elif m.group(3) is not None: segs += [(ch, None) for ch in html.unescape(m.group(3))]
        else: segs.append((' ', None))
    return R.romaji('', segs)

# ---------------------------------------------------------------- parse
CNT = json.load(open(f'{ROOT}/data/counters.json', encoding='utf-8'))
_cre = re.compile('(?<![一二三四五六七八九十百千何])(' + '|'.join(sorted(CNT, key=len, reverse=True)) + ')(?![《一-鿿])')
def counters(t):
    """number + counter pairs with irregular readings (data/counters.json) get an explicit reading"""
    return _cre.sub(lambda m: m[1] + '《' + CNT[m[1]] + '》', t)
class W: pass
WORDS, SEEN = [], {}
def parse_word(l, unit, sec):
    f = [x.strip() for x in l.split('|')]
    if len(f) != 7: err.append(f'fields {len(f)}: {l}'); return None
    w = W(); w.w, w.k, w.T, w.L, w.en, w.jp, w.ex = f
    w.jp = counters(w.jp)
    w.k = w.k or w.w; w.unit, w.sec = unit, sec; w.src = {}
    key = (w.w, w.k)
    if key in SEEN and w.w not in ('練習','つける','送る','危険','そば','大変','月','日'): err.append(f'duplicate {key} in {SEEN[key].sec} and {sec}')
    SEEN.setdefault(key, w)
    if w.T[0] == '3' and w.w.endswith('する') and len(w.w) > 2 and not w.w.endswith('がする'): STEM[w.w] = w.k[:-2]
    w.id = f'w{len(WORDS)+1}'; WORDS.append(w)
    w.f = C.verb(w.w, w.k, w.T) if isv(w.T) else C.adj(w.w, w.k, w.T) if isa(w.T) else {}
    return w

def variants(w):
    """surface/kana pairs of all inflected shapes that may appear in the example"""
    c = {(w.w.strip('〜'), w.k.strip('〜'))}
    if isv(w.T):
        for n, v in w.f.items():
            if not v: continue
            s, sk, t, tk = v; c.add((s+t, sk+tk))
            if n == 'ます':
                for e in ('まし','ませ','たい','たく','すぎ','なが'): c.add((s+t[:-2]+e, sk+tk[:-2]+e))
            if n == 'ない': c.add((s+t[:-1]+'く', sk+tk[:-1]+'く')); c.add((s+t[:-1]+'か', sk+tk[:-1]+'か'))
            if n in ('can', 'passive', 'causative'):
                for e in ('ます','ませ','まし','て','た','ない'): c.add((s+t[:-1]+e, sk+tk[:-1]+e))
    if isa(w.T):
        for v in w.f.values(): c.add((v[0]+v[2], v[1]+v[3]))
        if w.T == 'na': c.add((w.w, w.k))
    return sorted(c, key=lambda x: -len(x[0]))
def example(w):
    jp = re.sub('([ぁ-んァ-ヶー])《[^》]*》', r'\1', w.jp)
    for s, k in variants(w):
        flat = re.sub('《[^》]*》', '', jp)
        i = flat.find(s)
        if i < 0 or not s: continue
        # position in annotated string
        a = 0; n = 0
        while n < i or jp[a] == '《':
            if jp[a] == '《': a = jp.index('》', a) + 1; continue
            a += 1; n += 1
        b = a; n = 0
        while n < len(s):
            if jp[b] == '《': b = jp.index('》', b) + 1; continue
            b += 1; n += 1
        while b < len(jp) and jp[b] == '《': b = jp.index('》', b) + 1
        if isv(w.T):
            m = re.match('[ぁ-ん]+', jp[b:])
            if m:
                t = re.sub('(から|ので|けど|かもしれません|と|が|ね|よ|か)$', '', m.group())
                s += t; k += t; b += len(t)
        L, Rr = jp[:a], jp[b:]
        sp = lambda t: t.replace(' ', B.SPACER)
        h = ''; B.CUT[:] = [k]
        if L: h += B.process_text(L, '', s)
        # spacer lost at the cut
        if L.endswith(' ') and not h.endswith(B.SPACER): h = h.rstrip() + B.SPACER
        h += '<strong>' + B.align(s, k) + '</strong>'
        r = B.process_text(Rr, s, '') if Rr else ''
        B.CUT.clear()
        if Rr.startswith(' ') and not r.startswith(B.SPACER): r = B.SPACER + r.lstrip()
        return h + r
    err.append(f'example lacks word: {w.w} | {w.jp}')
    return B.process_text(jp)

# ---------------------------------------------------------------- source index
S2L = str.maketrans('ぁぃぅぇぉっゃゅょゎァィゥェォッャュョ', 'あいうえおつやゆよわアイウエオツヤユヨ')
def nk(s): return re.sub('[\\s（）()〜～~、。！？!?・,.\\-]', '', s).translate(S2L)
IR = json.load(open(f'{ROOT}/data/irodori.json', encoding='utf-8'))
GEN = []; GL = []
for l in open(f'{ROOT}/data/genki.tsv', encoding='utf-8'):
    h, L, _ = l.rstrip('\n').split('\t')
    h = re.sub('(?<=[ぁ-ヿ])h', 'ん', h).replace('ニ', 'ニ')
    GEN.append([h, [int(x) for x in L.split(',') if x != ''], nk(h), False])
GFIX = json.load(open(f'{ROOT}/data/genki_fix.json', encoding='utf-8')) if os.path.exists(f'{ROOT}/data/genki_fix.json') else {}

IFIX = json.load(open(f'{ROOT}/data/irodori_fix.json', encoding='utf-8'))
NOL = 99  # in the Genki index, but the scan does not show the lesson
def link_sources():
    surf, kan = collections.defaultdict(list), collections.defaultdict(list)
    for w in WORDS:
        s, k = w.w.strip('〜'), w.k.strip('〜')
        al = {(s, k)}
        if w.T[0] == '3' and w.T != '3k' and len(s) > 2: al.add((s[:-2], k[:-2]))
        if s[0] in 'おご' and len(s) > 2: al.add((s[1:], k[1:]))
        elif len(s) > 1: al.add(('お'+s, 'お'+k))
        if w.T == 'exp': al |= {(re.sub('(ございます|なさい|でした|ました)$', '', s), re.sub('(ございます|なさい|でした|ました)$', '', k))}
        if isv(w.T):
            for v in [x for n, x in w.f.items() if n not in ('can','passive','causative')]:
                if v: al.add((v[0]+v[2], v[1]+v[3]))
            m = w.f['ます']; b, bk = m[0]+m[2][:-2], m[1]+m[3][:-2]
            for e in ('ました','ません','ましょう','てください'): al.add((b+e, bk+e))
            t = w.f['て']; al.add((t[0]+t[2]+'ください', t[1]+t[3]+'ください')); al.add((t[0]+t[2]+'います', t[1]+t[3]+'います')); al.add((t[0]+t[2]+'いる', t[1]+t[3]+'いる'))
        if isa(w.T):
            for v in w.f.values(): al.add((v[0]+v[2], v[1]+v[3]))
            al.add((s+'です', k+'です'))
        for a, b in al:
            surf[a].append(w); kan[b].append(w)
    used = set()
    for key, u in IR.items():
        kana_only = not B.has_kanji.search(key)
        c = list(surf.get(key, []))
        if not c: c = [w for w in kan.get(u['rd'].strip('～'), []) if kana_only or not B.has_kanji.search(w.w)]
        if not c and '友だち' == key: c = surf['友達']
        if kana_only and not c: c = kan.get(key, [])
        if len(c) > 1 and u['g']: c = [w for w in c if w.T[0] == u['g']] or c
        if c:
            used.add(key)
            for w in c[:1] if not kana_only else c[:1]:
                if u['g'] and isv(w.T) and w.T[0] != u['g']: err.append(f'verb group differs from Irodori: {w.w} {w.T} vs [{u["g"]}]')
                for s in u['src']:
                    b, n = re.match(r'(S|E1|E2)-?(\d+)', s).groups(); w.src.setdefault(b, []).append(int(n))
    # Genki links are computed once (slow) and kept in data/genki_links.json; delete that file to recompute
    LINKS = f'{ROOT}/data/genki_links.json'
    if os.path.exists(LINKS):
        lk = json.load(open(LINKS, encoding='utf-8'))
        for w in WORDS:
            if f'{w.w}|{w.k}' in lk: w.src['G'] = lk[f'{w.w}|{w.k}']
    else:
        # Genki (OCR text): every row goes to the one best word, scored by kana likeness, kanji and English gloss
        from difflib import SequenceMatcher
        DK = str.maketrans('がぎぐげござじずぜぞだぢづでどばびぶべぼぱぴぷぺぽガギグゲゴザジズゼゾダヂヅデドバビブベボパピプペポ', 'かきくけこさしすせそたちつてとはひふへほはひふへほカキクケコサシスセソタチツテトハヒフヘホハヒフヘホ')
        fz = lambda t: nk(t).translate(DK)
        STOP = {'the','and','for','one','something','someone','with','from','that','this','polite','more','not','your','you','person','thing','very','get','have','make'}
        cand = []
        for w in WORDS:
            ks = {w.k.strip('〜')}
            if w.T[0] == '3' and len(w.k) > 2: ks.add(w.k[:-2])
            if w.T in ('n', 'exp', 'na'): ks |= {'お'+w.k} | ({w.k[1:]} if w.k[0] in 'おご' and len(w.k) > 2 else set())
            if w.T == 'exp': ks.add(re.sub('(ございます|なさい|でした)$', '', w.k))
            toks = {t for t in re.findall('[a-z]{3,}', w.en.lower()) if t not in STOP}
            cand.append((w, [(fz(k), k == w.k.strip('〜')) for k in ks if fz(k)], set(re.findall('[一-鿿々]', w.w)), toks))
        for g in GEN:
            txt = g[0].replace('力', '力'); m = re.match('[〜~～お（）()ぁ-ヿー力口卜工二—\\s]+', txt); lead = m.group() if m else ''
            if re.search('[ァ-ヿ]', lead): lead = lead.translate(str.maketrans('力口卜工二—', 'カロトエニー'))
            else: lead = re.split('[力口卜工二]', lead)[0]
            lead = re.sub('[(（]な[)）]?', '', lead); lead = fz(lead); gk = set(re.findall('[一-鿿々]', g[0])); low = re.sub('[^a-z]', '', g[0].lower())
            best = (0, None)
            for w, ks, kj, toks in cand:
                r = 0
                for k, own in ks:
                    q = SequenceMatcher(None, lead, k).ratio() if lead else 0
                    if q < 0.55: continue
                    r = max(r, q * 4 + (0.3 if own else 0))
                hit = kj & gk
                gl = any(t in low for t in toks)
                if not r and not (kj and kj <= gk and gl and len(lead) <= len(nk(w.k)) + 1): continue
                if r < 4 and not gl: continue
                if kj and gk and not hit and not (r >= 4 and gl): continue
                if kj and not gk and not gl: continue
                sc = r + (2 if kj and kj <= gk else 1 if hit else 0) + (2.5 if gl else 0)
                if not kj and gk and not gl: continue
                if sc >= 4 and sc > best[0]: best = (sc, w)
            if best[1]:
                g[3] = True; GL.append((best[1].w, g[0], g[1]))
                for w in WORDS:
                    if (w.w, w.k) == (best[1].w, best[1].k): w.src.setdefault('G', []); w.src['G'] += g[1]
        json.dump({f'{w.w}|{w.k}': sorted(set(w.src['G'])) for w in WORDS if w.src.get('G')}, open(LINKS, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        open(f'{WORK}/genki_match.tsv', 'w', encoding='utf-8').write('\n'.join(f'{a}\t{b}\t{c}' for a, b, c in GL))
        open(f'{WORK}/genki_left.tsv', 'w', encoding='utf-8').write('\n'.join(f'{g[0]}\t{",".join(map(str, g[1]))}' for g in GEN if not g[3]))
    for w in WORDS:
        if w.w in GFIX: w.src['G'] = list(GFIX[w.w])
        for b, l in IFIX.get(w.w, {}).items(): w.src[b] = w.src.get(b, []) + l
    by = {(w.w, w.k): w for w in WORDS}
    for w in WORDS:  # a noun and its する verb count as one word: 掃除 / 掃除する
        n = by.get((w.w[:-2], w.k[:-2])) if w.w.endswith('する') and len(w.w) > 2 else None
        for b in ('S', 'E1', 'E2', 'G') if n else ():
            u = set(w.src.get(b, [])) | set(n.src.get(b, []))
            if u: w.src[b], n.src[b] = sorted(u), sorted(u)
    for w in WORDS:
        for b in w.src: w.src[b] = sorted(set(w.src[b]))
        if 'G' in w.src and not w.src['G']: del w.src['G']
    return used

LAB = {'S': 'S', 'E1': 'E1·', 'E2': 'E2·', 'G': 'G'}
def srcs(w):
    out = []
    for b in ('S', 'E1', 'E2', 'G'):
        if w.src.get(b) == [NOL]: out.append('<a href="#s29-4">G</a>')
        elif w.src.get(b): out.append(f'<a href="#idx-{b}-{w.src[b][0]}">{LAB[b]}{w.src[b][0]}</a>')
    return ' '.join(out) or '<span class="xt">Extra</span>'

# ---------------------------------------------------------------- render
def headword(w):
    if w.w[0] == '〜' or w.w[-1] == '〜': return B.align(w.w.strip('〜'), w.k.strip('〜')).join(('〜', '') if w.w[0] == '〜' else ('', '〜'))
    return B.align(w.w, w.k)
def form(w, v, ro=True, rub=True):
    if v is None: return '<i class="no">—</i>'
    s, sk, t, tk = v
    h = (B.align(s, sk) if s else '')
    th = B.align(t, tk) if t else ''
    if B.has_kanji.search(t) and t[0] != tk[0]:
        pass
    if w.T == 'na' and ro:      # hima na, hima ja nai, hima datta, hima de
        end = re.sub(r'^ja(?=na)', 'ja ', k2r((sk + tk)[len(w.k):])) if (sk + tk).startswith(w.k) else None
        if end is not None: return f'<span class="cf">{h}<strong>{th}</strong></span><span class="ro">{esc((k2r(w.k) + " " + end).strip())}</span>'
    r = f'<span class="ro">{esc(kro(w.w, sk + tk) if PART.match(w.w) or w.w in STEM else k2r(sk + tk))}</span>' if ro else ''
    return f'<span class="cf">{h}<strong>{th}</strong></span>{r}'
VS = [('ます','ます polite'),('ない','ない don’t'),('て','て and / please'),('た','た did'),('can','can do'),("let's",'let’s')]
AS_I = [('+ noun','+ noun'),('not','not'),('was','was'),("wasn't",'wasn’t'),('and','て and'),('adverb','adverb')]
def strip(w):
    items = VS if isv(w.T) else AS_I
    return ''.join(f'<span class="c"><small>{esc(lb)}</small>{form(w, w.f[n])}</span>' for n, lb in items)
def table(title, ws):
    o = [f'<h4 class="vh">{esc(title)} <small>{len(ws)} words</small></h4><div class="tw"><table class="vt"><thead><tr><th>Word</th><th>Meaning</th><th>Example</th><th>Level · kanji</th></tr></thead><tbody>']
    for w in ws:
        ex = example(w); hw = headword(w)
        ro = h2ro(hw) if w.T == 'exp' and w.w not in RO_FIX else RO_FIX.get(w.w) or kro(w.w.strip('〜'), w.k.strip('〜'))
        FIND.append([w.id, w.w, w.k, ro, w.en, w.L, w.T if w.T in ('i', 'na') else w.T[0] if isv(w.T) else '', w.unit, ' '.join(allforms(w))])
        o.append(f'<tr id="{w.id}" class="l{w.L}{" hs" if w.f else ""}"><td class="wd" data-l=""><span class="hw{" h" + str(min(len(w.w), 8)) if len(w.w) > 5 else ""}" tabindex="0" role="button">{hw}</span><span class="ro">{esc(ro)}</span></td>'
                 f'<td class="mn" data-l="Meaning">{badge(w.T)} <span class="en">{esc(w.en)}</span></td>'
                 f'<td class="xm" data-l="Example"><div class="xw"><span class="jp">{ex}</span><span class="ro">{esc(h2ro(ex))}</span><span class="en">{esc(w.ex)}</span></div></td>'
                 f'<td class="lb" data-l="Level · book"><span class="lv n{w.L}">N{w.L}</span>{chips(w.w)}<span class="sr">{srcs(w)}</span>{f"""<span class="wi wr" title="usefulness rank">R{w.rank}</span>""" if w.rank else ""}</td></tr>')
        if w.f: o.append(f'<tr class="cj l{w.L}"><td colspan="4" data-l=""><div class="cs">{strip(w)}</div></td></tr>')
    o.append('</tbody></table></div>')
    return ''.join(o)
RO_FIX = {}
FIND = []  # search data: id, word, reading, romaji, meaning, level (x = good to know), type, unit, conjugated forms
def allforms(w):
    out = []
    for n, v in (w.f or {}).items():
        if not v: continue
        for a, b in {(v[0] + v[2], v[1] + v[3])} | ({(v[0] + v[2][:-2] + e, v[1] + v[3][:-2] + e) for e in ('ました', 'ません', 'たい')} if n == 'ます' else {(v[0] + v[2] + e, v[1] + v[3] + e) for e in ('いる', 'います')} if n == 'て' and isv(w.T) else set()):
            for x in (a, b):
                x = re.sub('[〜\\s]', '', x)
                if x not in out: out.append(x)
    return sorted(out, key=lambda x: (len(x), x))

# ---------------------------------------------------------------- extras ("good to know")
LT = {'S':[3,3,4,4,7,7,8,14,6,14,17,17,10,9,11,11,17,10],'E1':[4,17,18,18,9,9,9,17,15,15,7,7,14,14,16,16,4,17],'E2':[18,19,7,7,10,10,17,17,17,17,11,11,9,13,22,22,14,14]}
X = json.load(open(f'{ROOT}/data/extra_rules.json', encoding='utf-8')) if os.path.exists(f'{ROOT}/data/extra_rules.json') else {'drop':[], 'move':{}, 'en':{}, 'add':[]}
def extras(used):
    ex = collections.defaultdict(list)
    dropped = []
    for key, u in IR.items():
        if key in used: continue
        if key in X['drop'] or '【' in key or re.fullmatch(r'[\d,，]+.{0,4}|.*(人|時|分|日|円|個|階|月|年|か月|番|つ目)', key) and re.match(r'\d', key) or not (u['en'] or key in X['en']):
            dropped.append(key); continue
        b, n = re.match(r'(S|E1|E2)-?(\d+)', u['src'][0]).groups()
        t = X['move'].get(key, LT[b][int(n)-1])
        en = X['en'].get(key) or re.sub(r'\s*\((polite expression|e\.g\.|expresses|used|a casual|said|indicates|an informal|a very casual|for inquiries).*?\)', '', u['en']).strip(' .')
        ex[int(t)].append((u['w'].strip('～'), u['rd'], en, LAB[b]+n, f'idx-{b}-{n}', u['g']))
    for t, w, k, en, L in X['add']:
        ex[t].append((w, k or w, en, f'G{L}' if L else 'Extra', f'idx-G-{L}' if L else '', ''))
    # curated: duplicates, inflected forms of core words and words moved to the core tables (data/extra_drop.json, 'unit:word')
    nx = lambda t: re.sub('[\\s〜～、。！？!?…・]', '', re.sub('[（(].*?[）)]', '', t).split('／')[0])
    cur = {(int(a), nx(b)) for a, b in (x.split(':', 1) for x in json.load(open(f'{ROOT}/data/extra_drop.json', encoding='utf-8')))}; hit = set()
    core = {nx(w.w) for w in WORDS}; seen = {}
    for u in sorted(ex):
        keep = []
        for it in ex[u]:
            k = nx(it[0])
            if (u, k) in cur: hit.add((u, k)); continue
            if k in core: err.append(f'extra is already a core word: {u}:{it[0]}')
            if k in seen and k not in ('ダブル', 'トレーナー'): err.append(f'extra listed twice: {seen[k]} and {u}:{it[0]}')
            seen[k] = f'{u}:{it[0]}'; keep.append(it)
        ex[u] = keep
    for x in sorted(cur - hit): NOHIT.append(x)
    return ex, dropped
NOHIT = []
def extra_table(items, unit):
    phr = [i for i in items if re.search('(ます|ました|です|ください|ません|でした|ましょう|ですか|ますか|よ|ね|か|けど|でしょう)$', i[0]) and len(i[0]) > 4]
    wd = [i for i in items if i not in phr]
    def tb(name, its):
        if not its: return ''
        o = f'<h4 class="vh x">{name} <small>{len(its)} items</small></h4><div class="xg">'
        for w, k, en, s, a, g in its:
            base = re.sub('[（(].*?[）)]', '', w).split('／')[0]
            kk = k.replace('・', '')
            hw = B.align(base, kk) if B.has_kanji.search(base) and re.fullmatch('[ぁ-ヿー、。！？ A-Za-z0-9]+', kk) else esc(base) if not B.has_kanji.search(base) else B.process_text(base)
            r = h2ro(hw); tk = r.lower().strip('.?!').split()
            PT = {'o','ga','ni','no','wa','de','to','desu','ka','ne','mo'}
            if re.fullmatch('[ぁ-ヿー]+', kk) and its is wd and not (set(tk[1:]) & PT and all(len(x) > 2 or x in PT for x in tk)):
                r = k2r(kk[:-2]) + ' suru' if kk.endswith('する') and len(kk) > 3 else k2r(kk)
            if its is wd: r = r[:1].lower() + r[1:]
            gb = f' <span class="ty v{g}">{["","Godan","Ichidan","Irregular"][int(g)]}</span>' if g else ''
            sx = f'<a href="#{a}">{s}</a>' if a else f'<span class="xt">{s}</span>'
            FIND.append([f'x{unit}-{len(FIND)}', w, k, r, en, 'x', g or '', unit, ''])
            o += f'<div class="xi" id="{FIND[-1][0]}"><span class="hw">{hw}</span>{gb}<span class="ro">{esc(r)}</span><span class="en">{esc(en)}</span><span class="sr">{sx}{chips(w)}</span></div>'
        return o + '</div>'
    return tb('Words', wd) + tb('Phrases you may hear or read', phr)

# ---------------------------------------------------------------- generated units
def masters():
    vs = [w for w in WORDS if isv(w.T)]; o = []
    seen = set(); vs = [w for w in vs if not ((w.w, w.k) in seen or seen.add((w.w, w.k)))]
    o += ['', f'## <span class="num">27.</span> Verb tables: every verb, every form {{#u27}}', '', f'<p class="lead">All {len(vs)} verbs of this book, grouped by type and by last kana, because verbs with the same ending change in exactly the same way. The coloured part is what differs from the dictionary form. Use the tables to check yourself: cover a column and say the form aloud.</p>', '']
    groups = [(f'Godan verbs in 〜{e}', lambda w, e=e: w.T[0] == '1' and w.k[-1] == e) for e in 'うつるむぶぬくぐす'] + [('Ichidan verbs, 〜iru', lambda w: w.T[0] == '2' and C.G and w.k[-2] in 'いきぎしじちにびみり'), ('Ichidan verbs, 〜eru', lambda w: w.T[0] == '2' and w.k[-2] not in 'いきぎしじちにびみり'), ('Irregular verbs: 来る and する', lambda w: w.T[0] == '3')]
    cols = ['ます','ない','て','た','can',"let's",'ば','command','passive','causative']
    heads = ['ます','ない','て','た','can','let’s','if (ば)','do it!','passive','make / let']
    n = 0
    for name, test in groups:
        ws = sorted([w for w in vs if test(w)], key=lambda w: (w.L != '5', w.k))
        if not ws: continue
        n += 1
        o += [f'### 27.{n} {name} {{#s27-{n}}}', '', '<div class="tw"><table class="mt"><thead><tr><th>Dictionary</th>' + ''.join(f'<th>{h}</th>' for h in heads) + '</tr></thead><tbody>' + ''.join(
            f'<tr class="l{w.L}"><td data-l=""><a href="#{w.id}">{headword(w)}</a><span class="en">{esc(re.split("[;,]", w.en)[0])}</span></td>' + ''.join(f'<td data-l="{h}">{form(w, w.f[c], ro=False)}</td>' for c, h in zip(cols, heads)) + '</tr>' for w in ws) + '</tbody></table></div>', '']
    ad = [w for w in WORDS if isa(w.T)]; seen = set(); ad = [w for w in ad if not ((w.w, w.k) in seen or seen.add((w.w, w.k)))]
    o += [f'## <span class="num">28.</span> Adjective tables: every adjective, every form {{#u28}}', '', f'<p class="lead">All {len(ad)} adjectives of this book. い-adjectives replace their final い; な-adjectives never change and only add an ending.</p>', '']
    heads = ['+ noun','not','was','wasn’t','and','adverb','if']
    for i, (T, name) in enumerate([('i','い-adjectives'),('na','な-adjectives')], 1):
        ws = sorted([w for w in ad if w.T == T], key=lambda w: (w.L != '5', w.k))
        o += [f'### 28.{i} {name} {{#s28-{i}}}', '', '<div class="tw"><table class="mt"><thead><tr><th>Word</th>' + ''.join(f'<th>{h}</th>' for h in heads) + '</tr></thead><tbody>' + ''.join(
            f'<tr class="l{w.L}"><td data-l=""><a href="#{w.id}">{headword(w)}</a><span class="en">{esc(re.split("[;,]", w.en)[0])}</span></td>' + ''.join(f'<td data-l="{h}">{form(w, w.f[c], ro=False)}</td>' for c, h in zip(C.AF, heads)) + '</tr>' for w in ws) + '</tbody></table></div>', '']
    return '\n'.join(o), len(vs), len(ad)
GT = ['Greetings','New Friends','Shopping','Making a Date','The First Date','A Trip to Okinawa',"A Day in Robert's Life",'Family Picture','Barbecue','Kabuki','Winter Vacation Plans','After the Vacation','Feeling Ill','Looking for a Part-time Job',"Valentine's Day",'A Trip to Nagano','Lost and Found','Grumble and Gossip',"John's Part-time Job",'Meeting the Boss','Mary Goes Shopping','Burglar','Education in Japan','Good-bye']
def index():
    o = ['', '## <span class="num">29.</span> Lesson index: Irodori and Genki {#u29}', '', '<p class="lead">Studying with a textbook? Find your lesson and see every core word of this book that it uses. Click a word to jump to its entry. Words are listed in each lesson where they appear, so you can also see what is being repeated.</p>', '']
    for i, (b, name) in enumerate([('S','Irodori Starter (A1)'),('E1','Irodori Elementary 1 (A2)'),('E2','Irodori Elementary 2 (A2)'),('G','Genki I and II, 3rd edition')], 1):
        o += [f'### 29.{i} {name} {{#s29-{i}}}', '', '<div class="idx">']
        for n in (range(1, 19) if b != 'G' else range(0, 24)):
            ws = [w for w in WORDS if n in w.src.get(b, [])]
            new = [w for w in ws if w.src[b][0] == n]; old = [w for w in ws if w.src[b][0] != n]
            t = GT[n] if b == 'G' else B.LES.get(f'{b}-{n}', {}).get('title', '')
            lk = lambda x: ' · '.join(f'<a href="#{w.id}">{headword(w)}</a>' for w in x)
            o.append(f'<div class="les" id="idx-{b}-{n}"><div class="lh">{("Genki " + ("I" if n < 13 else "II") + "<br>") if b == "G" else ""}{"Lesson " + str(n) if n or b != "G" else "Greetings"}</div><div><div class="lt">{t}</div><div class="wl">{lk(new)}</div>' + (f'<div class="wl old"><b>Again:</b> {lk(old)}</div>' if old else '') + '</div></div>')
        o += ['</div>', '']
    return '\n'.join(o)

def compare():
    """29.5: which core words Irodori and Genki share; text in data/compare.md, numbers from w.src"""
    ir = lambda w: any(w.src.get(b) for b in ('S', 'E1', 'E2')); ge = lambda w: bool(w.src.get('G'))
    G4 = {'both': [w for w in WORDS if ir(w) and ge(w)], 'iro': [w for w in WORDS if ir(w) and not ge(w)], 'gen': [w for w in WORDS if ge(w) and not ir(w)], 'none': [w for w in WORDS if not ir(w) and not ge(w)]}
    n = lambda k, l='543': sum(1 for w in G4[k] if w.L in l); pc = lambda a, b: f'{round(100 * a / b)}%'
    row = lambda name, k: f'| {name} | ' + ' | '.join(f'{n(k, l)}' for l in '543') + f' | **{n(k):,}** |'
    share = ['| Core words | N5 | N4 | N3 | Together |', '|---|---|---|---|---|', row('In both', 'both'), row('Only in Irodori', 'iro'), row('Only in Genki', 'gen'), row('In neither (**Extra**)', 'none')]
    two = ['| Question | N5 | N4 | N3 | Together |', '|---|---|---|---|---|']
    for q, k in (('How much of Genki is also in Irodori?', 'gen'), ('How much of Irodori is also in Genki?', 'iro')):
        two.append(f'| {q} | ' + ' | '.join(pc(n('both', l), n('both', l) + n(k, l)) for l in '543') + f' | **{pc(n("both"), n("both") + n(k))}** |')
    def lists(k):
        o = ['<div class="idx">']
        for u in sorted({w.unit for w in G4[k]}):
            ws = sorted([w for w in G4[k] if w.unit == u], key=lambda w: -int(w.L)); o.append(f'<div class="les"><div class="lh"><a href="#u{u}">Unit {u}</a></div><div><div class="wl">' + ' · '.join(f'<a href="#{w.id}">{headword(w)}</a> <span class="cg">{esc(re.split("[;,(]", w.en)[0].strip() or w.en)}</span>' for w in ws) + '</div></div></div>')
        return '\n'.join(o + ['</div>', ''])
    t = open(f'{ROOT}/data/compare.md', encoding='utf-8').read()
    for a, v in {'share': '\n'.join(share), 'two': '\n'.join(two), 'ng': f'{n("both") + n("gen"):,}', 'ni': f'{n("both") + n("iro"):,}', 'g%': pc(n('both'), n('both') + n('gen')), 'i%': pc(n('both'), n('both') + n('iro')),
                 'gen': n('gen'), 'gen5': n('gen', '5'), 'iro': n('iro'), 'iro5': n('iro', '5'), 'none': n('none'), 'LG': lists('gen'), 'LI': lists('iro')}.items(): t = t.replace('{{CMP:%s}}' % a, str(v))
    assert '{{CMP' not in t
    return '\n' + t + '\n'

# ---------------------------------------------------------------- usefulness ranking (Kanshudo level, iKnow Core 6000 place)
USE = json.load(open(f'{ROOT}/data/usefulness.json', encoding='utf-8')); KMID = {1: 250, 2: 1000, 3: 2250, 4: 4000, 5: 7500}
CL = lambda c: (int(c) - 1) // 1000 + 1  # iKnow place -> level C1-C6, 1,000 words each
def usefulness():
    """sets w.K, w.C (0 = not in the list), w.us = middle place, w.rank. A list that lacks the word counts as twice the other place."""
    for w in WORDS:
        w.K, w.C = USE.get(f'{w.w}|{w.k}', (0, 0)); a = KMID.get(w.K); w.rank = 0
        w.us = (((a or 2 * w.C) * (w.C or 2 * a)) ** .5) if a or w.C else None
    for n, w in enumerate(sorted((w for w in WORDS if w.us), key=lambda w: (w.us, w.L != '5', w.C or 9999, int(w.id[1:]))), 1): w.rank = n
def ranking():
    R = sorted((w for w in WORDS if w.rank), key=lambda w: w.rank); no = [w for w in WORDS if not w.rank]; cov = json.load(open(f'{ROOT}/data/coverage.json'))
    T = [('★★★', 'middle place up to 1,000', [w for w in R if w.us <= 1000]), ('★★', '1,001–2,500', [w for w in R if 1000 < w.us <= 2500]), ('★', 'after 2,500', [w for w in R if w.us > 2500])]
    def it(w): return f'<a class="ri l{w.L}" href="#{w.id}"><b>{w.rank or "–"}</b><span class="rw">{headword(w)}</span><span class="rm">{esc(re.split("[;,(]", w.en)[0].strip() or w.en)}</span><small>{f"K{w.K}" if w.K else ""}{f" C{CL(w.C)}" if w.C else ""}</small></a>'
    def grid(ws): return hold('<div class="rl">' + ''.join(it(w) for w in ws) + '</div>')
    c = lambda ws, l: sum(w.L == l for w in ws)
    o = ['', '## <span class="num">31.</span> Which words first? The usefulness ranking {#u31}', '', '<p class="lead">Two well-known lists of the most useful Japanese words, compared with the core words of this book. Use it to decide what to learn first, and what can wait.</p>', '',
         '### 31.1 How the ranking works {#s31-1}', '', 'goal: Know what a rank tells you, and when not to trust it.', '',
         '| Mark | List | What it means |', '|---|---|---|',
         '| **K1–K5** | [Kanshudo usefulness 2021](https://www.kanshudo.com/collections/vocab_usefulness2021), about 10,000 words | K1 = the 500 most useful words, K2 = the next 1,000, K3 = the next 1,500, K4 = the next 2,000, K5 = the next 5,000 |',
         '| **C1–C6** | [iKnow! Japanese Core 6000](https://iknow.jp/content/japanese), about 6,000 words | C1 = the first 1,000 words of the course, C2 = the next 1,000, and so on; C6 = the last 930 |', '',
         '**The rank** of a word is its place among the words of this book. It comes from the middle of its two places (the geometric mean: the middle of the level for Kanshudo, the exact place in the course for iKnow). A word that only one list has is placed a little lower.', '',
         '| Group | Middle place | Words | of these N5 | N4 | N3 |', '|---|---|---|---|---|---|'] + [f'| **{a}** | {b} | **{len(ws)}** | {c(ws,"5")} | {c(ws,"4")} | {c(ws,"3")} |' for a, b, ws in T] + [f'| no rank | in neither list, or a set phrase | **{len(no)}** | {c(no,"5")} | {c(no,"4")} | {c(no,"3")} |', '',
         ':::warn A low rank does not mean "skip it"', 'Both lists were made for all learners, not for the JLPT. They leave out most greetings, and they place some small words such as だけ, けど and こんな too low. So the level comes first: learn all {{N5}} words, and use the rank to choose the order inside a level.', ';;;', '',
         '### 31.2 How much of the two lists this book covers {#s31-2}', '', 'goal: See how far these words take you.', '',
         '| Kanshudo | Words | In this book | Share |', '|---|---|---|---|'] + [f'| K{k} | {n:,} | {h} | **{pct(h, n)}** |' for k, (h, n) in cov['K'].items()] + ['',
         '| iKnow Core | Words | In this book | Share |', '|---|---|---|---|'] + [f'| C{k} ({(int(k)-1)*1000+1:,}–{min(int(k)*1000, 5930):,}) | {n:,} | {h} | **{pct(h, n)}** |' for k, (h, n) in cov['C'].items()] + ['',
         'The book covers most of the first level of each list, and much less after that. This is what you want at N5–N4: the later words belong to N3 and above. Many of the missing words at the top are numbers, which are in [Unit 5](#u5) but are not counted as core words.', '']
    for i, (a, b, ws) in enumerate(T, 3): o += [f'### 31.{i} {a} Rank {ws[0].rank:,}–{ws[-1].rank:,} {{#s31-{i}}}', ''] + grid(ws)
    o += ['### 31.6 Words without a rank {#s31-6}', '', 'These are in neither list, or they are set phrases, which such lists do not count. Many are everyday words: compounds, signs and newer words such as スマホ.', ''] + grid(no)
    nx = [l.rstrip('\n').split('\t') for l in open(f'{ROOT}/data/next_words.tsv', encoding='utf-8')]
    o += ['### 31.7 Useful words to add next {#s31-7}', '', f'Both lists put these {len(nx)} words near the top (K1–K2 and C1), but they are not core words of this book. Learn them after N4, or when you meet them.', '', '| Word | Meaning | Place |', '|---|---|---|'] + [f'| {w if w == r else kfuri(w, r)} | {m} | K{k} · C{CL(c_)} |' for w, r, m, k, c_ in nx] + ['']
    return '\n'.join(o), [len(x[2]) for x in T] + [len(no)]
def kfuri(w, r):
    m = re.match('(.*?)([ぁ-ん]*)$', w); e = m.group(2)
    if w == '繰り返す': return '繰《く》り返《かえ》す'
    return f'{m.group(1)}《{r[:len(r)-len(e)] if e else r}》{e}'

def kanji_unit():
    first, lv = {}, {}
    for w in WORDS:
        for c in re.findall('[一-鿿]', w.w):
            q = (c, w.L == '5')
            if q not in first or len(w.w.strip('〜')) < len(first[q].w.strip('〜')): first[q] = w
            if w.L == '5': lv[c] = 1
            lv.setdefault(c, 0)
    o = ['', '## <span class="num">30.</span> Kanji stroke order {#u30}', '', f'<p class="lead">How to write all {len(lv)} kanji of the core words. Follow the numbers: each one stands at the beginning of its stroke. In the web version, click any kanji, here or anywhere in the book, to see it large and watch it being written.</p>', '',
         'Basic rules: **top before bottom**, **left before right**, **horizontal before vertical** when they cross, and an enclosing frame is **closed last**. Horizontal strokes go left to right, vertical strokes go down.', '']
    for i, (f, name) in enumerate([(1, 'Kanji in N5 words'), (0, 'Kanji in N4 and N3 words')], 1):
        cs = [c for c in lv if lv[c] == f]
        g = ''.join(f'<button type="button" class="kt" data-c="{c}" aria-label="{c}, stroke order"><span class="ks"></span><span class="kw">{headword(first[(c, bool(f))])}</span></button>' for c in cs)
        o += [f'### 30.{i} {name} ({len(cs)}) {{#s30-{i}}}', ''] + hold(f'<div class="kg">{g}</div>')
    return '\n'.join(o)

# ---------------------------------------------------------------- kanji units (Basic Kanji 320): readings, words, map
KAN = json.load(open(f'{ROOT}/data/kanji.json', encoding='utf-8')); KL = {k['c']: k['L'] for k in KAN}
RADS = json.load(open(f'{ROOT}/data/radicals.json'))
def kjs(w): return list(dict.fromkeys(kread.KJ.findall(w)))
def chips(w):
    """the kanji of a word, coloured by level: N5 unit, N4 unit, or beyond the 320"""
    c = kjs(w)
    return '<span class="kcs">' + ''.join(f'<a class="kc k{KL[x]}" href="#k-{x}">{x}</a>' if x in KL else f'<span class="kc kx">{x}</span>' for x in c) + '</span>' if c else ''
def klevel(w):
    c = [KL.get(x, 'x') for x in kjs(w)]
    return 'x' if 'x' in c else '4' if '4' in c else '5' if c else ''
KIND = {'on': 'on', 'kun': 'kun', 'sp': 'special'}
def kinds(w, k): 
    a = kread.align(w, k)
    return [(c, KIND[t]) for c, s, t, r in a] if a else [(c, 'special') for c in kjs(w)]
def fk(r):
    """dictionary writing of a kun reading: い.きる -> い<i>きる</i>"""
    a, _, b = r.replace('-', '').partition('.'); return esc(a) + (f'<i>{esc(b)}</i>' if b else '')
def verb(r, kun):
    """い.り -> い.る, こた.え -> こた.える: a noun made from a verb is shown as the verb"""
    r = r.replace('-', ''); a, _, b = r.partition('.')
    for x in kun:
        p, _, q = x.replace('-', '').partition('.')
        if b and p == a and q and q != b and b in (q[:-1] + kread.MASU.get(q[-1], '?'), q[:-1] if q[-1] == 'る' else '?'): return p + '.' + q
    return r
def rshow(rs, on, cls=''):
    return ' '.join(f'<span class="rd{cls}"><span lang="ja">{esc(r) if on else fk(r)}</span> <span class="ro">{esc(k2r(kread.H(r.replace(".", "").replace("-", ""))))}</span></span>' for r in rs)
def ruby(w, k):
    """furigana from the reading of each kanji, so kana (also katakana) never gets one"""
    a = kread.align(w, k)
    if not a or '々' in w or any(q[2] == 'sp' for q in a): return B.align(w, k)
    out = ''; i = 0
    for m in re.finditer('[一-鿿]+|[^一-鿿]+', w):
        t = m[0]
        if kread.KJ.match(t): out += f'<ruby>{t}<rp>(</rp><rt>{"".join(q[1] for q in a[i:i + len(t)])}</rt><rp>)</rp></ruby>'; i += len(t)
        else: out += t
    return out
KW = {}
def kentry(k, byc):
    c = k['c']; G = {'kun': [], 'on': [], 'sp': []}; used = {'kun': [], 'on': []}; T = kread.T[c]; seen = set()
    CORE = {(w.w, w.k): w for w in WORDS}
    rows = [(a[0], a[1], a[2], CORE.get((a[0], a[1])), False) for a in k['words'] if len(a) < 4]
    rows += [(w.w, w.k, w.en, w, False) for w in sorted(byc.get(c, []), key=lambda w: (len(kjs(w.w)) > 2, w.T == 'exp', -int(w.L), len(w.w)))]
    rows += [(a[0], a[1], a[2], None, True) for a in k['words'] if len(a) > 3 and (a[0], a[1]) not in CORE]; ws = {r[0] for r in rows}
    for w, kn, en, core, ext in rows:
        if (w, kn) in seen or (w.endswith('する') and w[:-2] in ws): continue
        a = [q for q in kread.align(w, kn) or [] if q[0] == c]; t = a[0][2] if a else 'sp'
        if ext and G[t]: continue
        seen.add((w, kn)); G[t].append((w, kn, en, core, ext))
        for q in a:
            if q[2] == 'sp': continue
            r = q[3]
            if q[2] == 'kun':   # of the readings with the same stem take the one whose okurigana is really there
                tail = re.sub('.*?' + c, '', w, count=1); same = [x for x in T['kun'] if x.replace('-', '').partition('.')[0] == r.replace('-', '').partition('.')[0]]
                hit = [x for x in same if '.' in x and tail.startswith(x.partition('.')[2].strip('-'))] or ([x for x in same if '.' not in x] if not re.match('[ぁ-ん]', tail) else [])
                r = max(hit, key=len) if hit else None
                if r is None:
                    if any(x.partition('.')[0].strip('-') == q[3].partition('.')[0].strip('-') for x in used['kun']): continue
                    r = q[3]
                r = verb(r, T['kun'])
            if r in ('きっ',): continue
            if r not in used[q[2]] and not ext and not (q[2] == 'kun' and any(x.replace('.', '') == r.replace('.', '') for x in used['kun'])): used[q[2]].append(r)
    dic = {x.replace('.', '').replace('-', ''): x.replace('-', '') for x in T['kun']}
    more = {'on': [r for r in k['on'] if r not in used['on']], 'kun': [x for x in dict.fromkeys(verb(dic[r], T['kun']) for r in k['kun'] if r in dic) if x.replace('.', '') not in [y.replace('.', '') for y in used['kun']]][:5]}
    def row(x):
        w, kn, en, core, ext = x
        hw = headword(core) if core else ruby(w.strip('〜'), kn.strip('〜'))
        if not core: hw = ('〜' if w[0] == '〜' else '') + hw
        ro = (h2ro(hw) if core and core.T == 'exp' else kro(w.strip('〜'), kn.strip('〜')) if not w.endswith('する') or core else k2r(kn[:-2]) + ' suru')
        if not core: KW[(w, kn)] = 1
        gl = re.sub(r'\s*\([^)]{18,}\)', '', en) if core else en
        gl = gl if len(gl) < 34 else re.split('[;,]', gl)[0]
        h = f'<a href="#{core.id}">{hw}</a>' if core else f'<span>{hw}</span>'
        return f'<li{" class=xe" if ext else ""}>{h} <span class="ro">{esc(ro)}</span> <span class="en">{esc(gl)}</span></li>'
    def col(t, name):
        g = G[t]; ph = [x for x in g if x[3] and x[3].T == 'exp']; g = [x for x in g if x not in ph]; keep, rest = g[:4], g[4:] + ph   # whole phrases only on the last line
        o = f'<div class="kv {t}"><p class="kl"><b>{name}</b> {rshow(used[t], t == "on") or ("" if more[t] else "—")}{rshow(more[t], t == "on", " rm")}</p>'
        if keep: o += '<ul>' + ''.join(row(x) for x in keep) + '</ul>'
        for x in rest:
            if not x[3]: KW[(x[0], x[1])] = 1
        if rest: o += '<p class="km2">+ ' + '、 '.join(f'<a href="#{x[3].id}">{headword(x[3])}</a>' if x[3] else ruby(x[0], x[1]) for x in rest) + '</p>'
        return o + '</div>'
    rk, rc, rn, rm = k['rad']
    pic = (f'<svg viewBox="0 0 200 200" aria-hidden="true"><use href="#r-{rk}-0"/></svg><i>→</i><svg viewBox="0 0 200 200" aria-hidden="true"><use href="#r-{rk}-1"/></svg><i>→</i>' if rk else '') + f'<b lang="ja">{rc}</b>'
    FIND.append([f'k-{c}', c, c, '', k['en'], k['L'], 'k', 12 if k['L'] == '5' else 26, ' '.join(dict.fromkeys([r.replace('.', '') for r in used['kun'] + more['kun']] + [kread.H(r) for r in used['on'] + more['on']]))])
    k['used'], k['more'], k['G'] = used, more, G
    n = STK[c]
    return (f'<article class="ke" id="k-{c}"><div class="kc1"><button type="button" class="kt" data-c="{c}" aria-label="{c}, stroke order"><span class="ks"></span><span class="kw">{c}</span></button></div>'
            f'<div class="kh"><b class="kn1">{k["no"]}</b> <b class="kmn">{esc(k["en"])}</b> <span class="lv n{k["L"]}">N{k["L"]}</span><span class="kf">{n} stroke{"s" if n > 1 else ""} · newspaper rank {k["freq"]:,}</span></div>'
            f'<div class="kp"><span class="pc">{pic}</span><span class="pt">radical {rc} <span class="ro">{esc(k2r(rn))}</span> {esc(rm)}</span></div>'
            f'<div class="kvs">{col("kun", "Kun")}{col("on", "On")}</div>' + (f'<ul class="kvx"><li class="kvl">Special reading</li>{"".join(row(x) for x in G["sp"][:3])}</ul>' if G['sp'] else '') + '</article>')
STK = {c: len(v[0]) for c, v in json.load(open(f'{ROOT}/data/strokes.json', encoding='utf-8')).items()}
def pct(a, b): return f'{round(a / b * 100)} %'
def kstats():
    """how often the quick reading rule holds in the core words of this book"""
    S = dict(A=0, AK=0, B=0, BO=0, C=0, CK=0); X = dict(kk=[], ko=[], ok=[], c=[], a=[])
    for w in WORDS:
        s = w.w.strip('〜'); a = kread.align(w.w, w.k); ks = kread.KJ.findall(s)
        if w.T == 'exp' or '〜' in w.w or not ks: continue
        ts = [q[2] for q in a] if a else ['sp']
        if re.fullmatch('[一-鿿][ぁ-ん]+', s) and w.T[0] != '3': S['A'] += 1; S['AK'] += ts == ['kun']; ts != ['kun'] and X['a'].append(w)
        elif re.fullmatch('[一-鿿]', s): S['C'] += 1; S['CK'] += ts == ['kun']; ts != ['kun'] and X['c'].append(w)
        elif re.fullmatch('[一-鿿々]{2,}(する)?', s):
            S['B'] += 1; S['BO'] += set(ts) == {'on'}
            if set(ts) == {'kun'}: X['kk'].append(w)
            elif ts == ['kun', 'on']: X['ko'].append(w)
            elif ts == ['on', 'kun']: X['ok'].append(w)
            elif 'sp' in ts: X.setdefault('sp', []).append(w)
    # more rules of 12.1; counted per word, or per kanji in a word (Q)
    R = collections.defaultdict(lambda: [0, 0])
    def t(k, ok): R[k][0] += bool(ok); R[k][1] += 1
    dak = 'がぎぐげござじずぜぞだぢづでどばびぶべぼ'; done = set()
    for w in WORDS:
        s = re.sub('する$', '', w.w.strip('〜')); a = kread.align(w.w, w.k)
        if w.T == 'exp' or not kread.KJ.search(s) or s in done: continue
        done.add(s); ts = {q[2] for q in a} if a else {'sp'}
        # the four cases of the Kanshudo guide
        if re.search('[ぁ-ん]', s): t('K1', ts == {'kun'})
        elif re.fullmatch('[一-鿿々]{2,}', s): t('K2', ts == {'on'}); t('K4', ts in ({'kun'}, {'kun', 'on'})); t('K6', 'sp' in ts)
        if re.fullmatch('[一-鿿]+[ぁ-ん]+[一-鿿]+[ぁ-ん]*', s) and not re.search('[をがにごの]', s): t('IN', ts == {'kun'})
        if re.fullmatch('[一-鿿々]{3,}', s): t('TRI', ts == {'on'})
        if re.fullmatch('[一-鿿々]{2,}する', w.w): t('SURU', ts == {'on'})
        for q in a or []:
            if q[2] == 'sp': continue
            if q[1][-1] == 'ん' or re.search('[ゃゅょ]', q[1]): t('SND', q[2] == 'on')
            if len(re.sub('[ゃゅょ]', '', q[1])) > 2: t('LONG', q[2] == 'kun')
        for q, r in zip(a or [], (a or [])[1:]):
            if q[0] + r[0] not in s or 'sp' in (q[2], r[2]): continue
            b = kread.H(r[3]).replace('-', '').split('.')[0]
            if b[0] not in kread.DAK: continue
            if r[2] == 'on': t('RON', r[1][0] in dak)
            elif not re.search(f'[{dak}]', b[1:]): t('RKUN', r[1][0] in dak)
    S['R'] = R
    return S, X
def wl(ws): return '<div class="wl">' + ' · '.join(f'<a href="#{w.id}">{headword(w)}</a>' for w in ws) + '</div>'
def kanji_units():
    byc = collections.defaultdict(list)
    for w in WORDS:
        for c in kjs(w.w): byc[c].append(w)
    sec = {}
    for lv, u, n0 in (('5', 12, 3), ('4', 26, 2)):
        ks = [k for k in KAN if k['L'] == lv]; o = []
        for i in range(0, len(ks), 20):
            p = ks[i:i + 20]; o += [f'### {u}.{n0 + i // 20} Kanji {p[0]["no"]}–{p[-1]["no"]}: <span class="nofuri">{" ".join(k["c"] for k in p[:5])} …</span> {{#s{u}-{n0 + i // 20}}}', ''] + hold('<div class="kes">' + ''.join(kentry(k, byc) for k in p) + '</div>')
        sec[lv] = '\n'.join(o)
    S, X = kstats()
    st = dict(RA=pct(S['AK'], S['A']), RAN=S['A'], RB=pct(S['BO'], S['B']), RBN=S['B'], RC=pct(S['CK'], S['C']), RCN=S['C'], K5=120, K4=200, KNEW=len(KW), KLIST=len(KW) + len({w.id for k in KAN for g in k['G'].values() for w in [x[3] for x in g] if w}), KSUM=sum(len(g) for k in KAN for g in k['G'].values()))
    for k, (a, b) in S['R'].items(): st['R' + k], st['R' + k + 'N'], st['R' + k + 'C'] = pct(a, b), b, a
    lists = {'XKK': wl(X['kk']), 'XMIX': wl(X['ko'] + X['ok']), 'XC': wl(X['c']), 'XSP': wl(X.get('sp', []))}
    # map of the word list
    T = ['<div class="tw"><table class="kmap"><thead><tr><th>Unit</th><th>Core words</th><th>kana only</th><th>N5 kanji only</th><th>also N4 kanji</th><th>a kanji beyond the 320</th><th>readable after Unit 26</th></tr></thead><tbody>']; tot = collections.Counter()
    def r(name, c):
        n = sum(c.values()); return f'<tr><td>{name}</td>' + ''.join(f'<td>{x}</td>' for x in (n, c[''], c['5'], c['4'], c['x'], pct(n - c['x'], n))) + '</tr>'
    TT = {}
    for u in range(3, 26):
        c = collections.Counter(klevel(w.w) for w in WORDS if w.unit == u)
        if c: tot += c; T.append(r(f'<a href="#u{u}">{u}</a> @@T{u}@@', c))
    T.append(r('<b>All core words</b>', tot).replace('<td>', '<td><b>').replace('</td>', '</b></td>').replace('<b><b>', '<b>').replace('</b></b>', '</b>') + '</tbody></table></div>')
    l5 = collections.Counter(klevel(w.w) for w in WORDS if w.L == '5'); l4 = collections.Counter(klevel(w.w) for w in WORDS if w.L == '4')
    st.update(M0=tot[''], M5=tot['5'], M4=tot['4'], MX=tot['x'], P5=pct(l5[''] + l5['5'], sum(l5.values())), P54=pct(sum(l5.values()) - l5['x'], sum(l5.values())), P44=pct(sum(l4.values()) - l4['x'], sum(l4.values())), PA5=pct(tot[''] + tot['5'], sum(tot.values())), PA4=pct(sum(tot.values()) - tot['x'], sum(tot.values())))
    top = sorted(((len(v), c) for c, v in byc.items() if c in KL), key=lambda x: (-x[0], KL[x[1]] == '4'))[:30]
    bey = sorted(((len(v), c) for c, v in byc.items() if c not in KL), key=lambda x: (-x[0], STK.get(x[1], 0)))
    st['KBEY'] = len(bey); st['KTOP'] = len({w.id for n, c in top for w in byc[c]})
    lists['MTOP'] = '<div class="wl kt2">' + ' · '.join(f'<a class="kc k{KL[c]}" href="#k-{c}">{c}</a> {n}' for n, c in top) + '</div>'
    lists['MBEY'] = '<div class="mb">' + ''.join(f'<div class="wl"><span class="kc kx">{c}</span> {" · ".join(f"""<a href="#{w.id}">{headword(w)}</a>""" for w in byc[c])}</div>' for n, c in bey if n >= 3) + '</div>'
    lists['MUP'] = wl([w for w in WORDS if w.L == '5' and klevel(w.w) == '4']); lists['MAP'] = ''.join(T)
    st['MUPN'] = sum(1 for w in WORDS if w.L == '5' and klevel(w.w) == '4'); st['MBEYN'] = sum(1 for n, c in bey if n >= 3)
    st['P45'] = pct(l4[''] + l4['5'], sum(l4.values())); st['J5'] = sum(1 for k in KAN if k['L'] == '5' and k['jlpt'] == 'N5')
    return sec, st, lists
def radical_defs():
    return '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>' + ''.join(f'<path id="r-{k}-{i}" d="{d}"/>' for k, v in RADS.items() for i, d in enumerate(v)) + '</defs></svg>'

# ---------------------------------------------------------------- hours for the study plan (about 25 new words an hour, incl. review)
KH = {12: 12, 26: 20}  # 10 kanji an hour
def study(units, titles, fixed):
    rows = ['| Unit | Core words | Word no. | N5 | N4 | N3 | Hours | Days at 1 h/day |', '|---|---|---|---|---|---|---|---|']; tot = 0; sumw = 0
    for u in units:
        if u in (12, 26): rows.append(f'| [{u}](#u{u}) {titles[u]} | {120 if u == 12 else 200} kanji | — | — | — | — | {KH[u]} h | {KH[u]} |'); continue
        ids = [int(w.id[1:]) for w in WORDS if w.unit == u]
        c = collections.Counter(w.L for w in WORDS if w.unit == u); n = sum(c.values())
        h = fixed.get(u) or max(2, round(n / 14)); tot += h; sumw += n
        rows.append(f'| [{u}](#u{u}) {titles[u]} | {n or "—"} | {f'{ids[0]}–{ids[-1]}' if ids else '—'} | {c["5"] or "—"} | {c["4"] or "—"} | {c["3"] or "—"} | {h} h | {h} |')
    c = collections.Counter(w.L for w in WORDS)
    rows.append(f'| **Words and forms** | **{sumw}** | 1–{sumw} | **{c["5"]}** | **{c["4"]}** | **{c["3"]}** | **{tot} h** | **{tot} days** (about {round(tot/7)} weeks) |')
    a = tot + sum(KH.values()); rows.append(f'| **With both kanji units** | **{sumw}** + 320 kanji | | | | | **{a} h** | **{a} days** (about {round(a/7)} weeks) |')
    return '\n'.join(rows), tot

PH = {}
def hold(h):
    k = f'@@H{len(PH)}@@'; PH[k] = h; return ['', f'<div class="hold">{k}</div>', '']
def build():
    files = sorted(glob.glob(f'{ROOT}/content/*.md'))
    src = '\n\n'.join(open(f, encoding='utf-8').read() for f in files)
    lines = src.split('\n'); blocks = {}; unit = sec = None; i = 0; out = []
    while i < len(lines):
        l = lines[i]
        m = re.match(r'## <span class="num">(\d+)', l)
        if m: unit = int(m.group(1))
        m = re.match(r'### ([\d.]+) ', l)
        if m: sec = m.group(1)
        if l.startswith(':::v '):
            ws = []; i += 1
            while lines[i].strip() != ';;;':
                if lines[i].strip():
                    w = parse_word(lines[i], unit, sec)
                    if w: ws.append(w)
                i += 1
            k = f'@@V{len(blocks)}@@'; blocks[k] = (l[5:].strip(), ws); out += ['', k, '']
        elif l.startswith(':::extra'):
            i += 1; k = f'@@X{unit}@@'; out += ['', k, '']
        else: out.append(l)
        i += 1
    out = [counters(l) for l in out]
    used = link_sources()
    ex, dropped = extras(used)
    src = '\n'.join(out)
    titles = {int(m.group(1)): m.group(2).split(':')[0] for m in re.finditer(r'^## <span class="num">(\d+)\.</span>\s*(.*?)\s*\{#', src, re.M)}
    mast, nv, na = masters()
    plan, hours = study(range(1, 27), titles, {1: 6, 2: 4})
    nx = sum(len(v) for v in ex.values()); cnt = collections.Counter(w.L for w in WORDS)
    allsrc = {b: sum(1 for w in WORDS if w.src.get(b)) for b in ('S','E1','E2','G')}
    sec, kst, klists = kanji_units()
    stats = dict(CORE=len(WORDS), N5=cnt['5'], N4=cnt['4'], N3=cnt['3'], EXTRA=nx, VERBS=nv, ADJS=na, HOURS=hours, WEEKS=round(hours/7), ADDED=sum(1 for w in WORDS if not w.src), IRO=len(IR), GENKI=len(GEN), SS=allsrc['S'], SE1=allsrc['E1'], SE2=allsrc['E2'], SG=allsrc['G'])
    # hours saved: every route is counted at the same pace (14 entries an hour), see foreword 0.8
    P = 14; r5 = lambda x: int(5 * round(x / 5))
    ci = sum(1 for w in WORDS if any(w.src.get(b) for b in ('S','E1','E2'))); cg = allsrc['G']; both = sum(1 for w in WORDS if w.src.get('G') and any(w.src.get(b) for b in ('S','E1','E2')))
    gx = sum(1 for v in ex.values() for i in v if i[3][0] == 'G'); uni = len(IR) + (cg - both) + gx; none = len(WORDS) - ci - cg + both
    TI = (len(IR) + len(WORDS) - ci) / P; TG = (len(GEN) + len(WORDS) - cg) / P; TB = (uni + none) / P
    stats.update(IGAP=len(WORDS)-ci, GGAP=len(WORDS)-cg, UNI=uni, BGAP=none, TI=round(TI), TG=round(TG), TB=round(TB), SAVI=r5(TI-hours), SAVG=r5(TG-hours), SAVB=r5(TB-hours), REP=sum(1 for u in IR.values() if len(u['src']) > 1), PI=round((TI-hours)/TI*100), PG=round((TG-hours)/TG*100), PB=round((TB-hours)/TB*100), BOTH=both)
    stats.update(kst); stats['K320'] = 320; stats['ALLH'] = hours + sum(KH.values()); stats['KHOURS'] = sum(KH.values())
    # 0.3: what each source contributes
    ne = lambda b: sum(1 for u in IR.values() if any(re.match(b + r'-?\d', s) and (b != 'S' or s[0] == 'S') for s in u['src']))
    gk = collections.Counter({'S': 'S', 'E1': 'E1', 'E2': 'E2', 'G': 'G'}.get(re.sub(r'·?\d+$', '', i[3]), 'X') for v in ex.values() for i in v)
    for b in ('S', 'E1', 'E2', 'G', 'X'):
        ws = [w for w in WORDS if (w.src.get(b) if b != 'X' else not w.src)]; c = collections.Counter(w.L for w in ws)
        stats.update({(f'T{b}' if b != 'G' else 'TG_'): len(ws), f'T{b}5': c['5'], f'T{b}4': c['4'], f'T{b}3': c['3'], f'T{b}X': gk[b]})
        if b in ('S', 'E1', 'E2'): stats[f'T{b}N'] = ne(b)
    stats['ALLW'] = len(WORDS) + nx + kst['KNEW']
    json.dump(stats, open(f'{WORK}/stats.json', 'w'))
    src = src.replace('{{KANJI5}}', sec['5']).replace('{{KANJI4}}', sec['4'])
    for k, v in klists.items(): src = src.replace('{{L=%s}}' % k, '\n'.join(hold(re.sub('@@T(\\d+)@@', lambda m: esc(re.sub('《[^》]*》', '', titles[int(m[1])])), v))))
    usefulness(); rk, rn = ranking(); stats.update(RK3=rn[0], RK2_=rn[1], RK1_=rn[2], RK0=rn[3], RKALL=sum(rn[:3]))
    src += mast + index() + compare() + kanji_unit() + rk
    src = src.replace('{{STUDYPLAN}}', plan)
    for k, v in stats.items(): src = src.replace('{{=%s}}' % k, f'{v:,}' if isinstance(v, int) else v)
    # protect raw html blocks from markdown
    def keep(m): return '\n'.join(hold(m.group(0)))
    src = re.sub(r'<div class="tw"><table.*?</table></div>|<div class="idx">.*?\n</div>\n', keep, src, flags=re.S)
    src = B.mark_spaces(src)
    B.UNIT_HOURS = {}
    src = B.preprocess(src)
    for k, v in {'V1': badge('1'), 'V2': badge('2'), 'V3': badge('3'), 'AI': badge('i'), 'AN': badge('na'), **B.LV}.items(): src = src.replace('{{' + k + '}}', v)
    body = markdown.markdown(src, extensions=['tables', 'attr_list', 'md_in_html'])
    soup = BeautifulSoup(body, 'html.parser')
    for t in soup.find_all('table'):
        hdr = [re.sub('《[^》]*》', '', th.get_text(' ', strip=True)) for th in t.find_all('th')]
        for tr in t.find_all('tr'):
            for k, td in enumerate(tr.find_all('td')):
                if k < len(hdr): td['data-l'] = hdr[k]
        t.wrap(soup.new_tag('div', attrs={'class': 'tw'}))
    for td in soup.find_all('td'):
        if re.fullmatch(r'[\d,–+ %h]+', td.get_text().strip()): td['class'] = 'nw'
        raw = td.get_text(); txt = re.sub('《[^》]*》', '', re.split(r'\s+—\s+', raw)[0])
        jpn = len(re.findall('[\u3040-\u30ff\u4e00-\u9fff]', txt)); lat = len(re.findall('[A-Za-z]', re.sub('Godan|Ichidan|Irregular', '', txt)))
        if jpn >= 1 and jpn > lat:
            r = B.ro(re.sub('Godan|Ichidan|Irregular', '', re.split(r'\s+—\s+', raw)[0]).strip().replace(' / ', '／').replace(', ', '、'))
            kc = re.sub('《[^》]*》', '', raw).strip()
            if re.fullmatch('[ぁ-ヿー]+', kc) and len(kc) < 10 and kc[-1] != 'は': td['class'] = 'kn'; r = f'<span class="ro nofuri">{k2r(kc)}</span>'
            if td.find('span', class_='nofuri') and not td.find('span', class_='nofuri').next_sibling: r = ''
            r = re.sub(r'\s*([+→])\s*', r' \1 ', r or '').replace(' ;', ';')
            if r: td.append(BeautifulSoup(r, 'html.parser'))
    for st in soup.find_all('strong'):
        if re.search('[ぁ-ヿ一-鿿]', st.get_text()) and not re.search('[A-Za-z]', st.get_text()): st['class'] = 'jc'
    nodes = [n for n in soup.find_all(string=True) if not any(p.name in ('rt','rp','ruby','code') or 'nofuri' in (p.get('class') or []) for p in n.parents if p.name)]
    def blk(n):
        for p in n.parents:
            if p.name in ('p','td','th','li','h2','h3','h4') or (p.name in ('div','span') and set(p.get('class') or []) & {'jp','pat','en','bt'}): return id(p)
    tx = [str(n) for n in nodes]; bl = [blk(n) for n in nodes]
    for k, n in enumerate(nodes):
        s = tx[k]
        if '@@' in s or not (B.has_kanji.search(s) or '\u2063' in s or re.search('[' + B.JPCH + '] [' + B.JPCH + ']', s)): continue
        L = tx[k-1] if k and bl[k-1] == bl[k] and bl[k] else ''; Rr = tx[k+1] if k+1 < len(nodes) and bl[k+1] == bl[k] and bl[k] else ''
        n.replace_with(BeautifulSoup(B.process_text(s, L, Rr), 'html.parser'))
    toc = []
    for h in soup.find_all(['h2', 'h3']):
        if h.get('id'): toc.append((h.name, h['id'], re.sub(r'\s+', ' ', ''.join(x for x in h.find_all(string=True) if not any(p.name in ('rt','rp') for p in x.parents))).strip()))
    page = str(soup)
    for k, (t, ws) in blocks.items(): page = re.sub(r'<p>\s*' + k + r'\s*</p>', lambda m: table(t, ws), page)
    for u in range(1, 27):
        k = f'@@X{u}@@'
        h = ''
        if ex.get(u):
            h = (f'<section class="extra" id="x{u}"><h3 id="s{u}-x">Good to Know</h3>' + extra_table(ex[u], u) + '</section>')
        page = re.sub(r'<p>\s*' + k + r'\s*</p>', lambda m: h, page)
    for k, v in PH.items(): page = page.replace(f'<div class="hold">{k}</div>', v)
    # chunks that the browser may skip while they are off screen (heights measured by sizes.py)
    sz = json.load(open(f'{HERE}/sizes.json')) if os.path.exists(f'{HERE}/sizes.json') else {}; XS = []; cn = collections.Counter(); miss = []
    page = re.sub(r'<section class="extra".*?</section>', lambda m: XS.append(m.group(0)) or f'<h3 >@@E{len(XS)-1}@@', page, flags=re.S); hid = ['']
    def chunk(h):
        if not re.sub(r'\s', '', h): return h
        for a in ('div', 'table', 'section'): 
            if h.count('<' + a + ' ') + h.count('<' + a + '>') != h.count(f'</{a}>'): err.append(f'unbalanced chunk after {hid[0]}')
        cn[hid[0]] += 1; k = f'{hid[0]}/{cn[hid[0]]}'
        if k not in sz: miss.append(k)
        a, b = sz.get(k) or (max(60, h.count('<tr') * 85), max(60, h.count('<tr') * 170))
        return f'<div class="cv" data-k="{k}" style="--h:{a};--m:{b}">{h}</div>'
    out = []
    for p in re.split(r'(?=<h[234][ >])', page):
        m = re.match(r'<h3 >@@E(\d+)@@', p)
        if m: x = XS[int(m.group(1))]; hid[0] = re.search('id="(.*?)"', x).group(1); out.append(chunk(x) + chunk(p[m.end():])); continue
        m = re.match(r'(<h([234])[ >].*?</h\2>)(.*)', p, re.S)
        if not m: out.append(p); continue
        i = re.search(r'^<h\d[^>]* id="([^"]+)"', m.group(1))
        if i: hid[0] = i.group(1)
        out.append(m.group(1) + chunk(m.group(3)))
    page = ''.join(out)
    print('chunks:', sum(cn.values()), '| without measured height (run sizes.py, then build again):', len(miss))
    # sidebar and printed contents
    items = []
    for lvl, i, t in toc:
        if lvl == 'h2' and items and items[-1][2]:
            u = re.sub(r'\D', '', items[-1][1])
            if u and ex.get(int(u)) and int(u) < 27: items[-1][2].append((f's{u}-x', 'Good to Know'))
        if lvl == 'h2': items.append((t, i, []))
        else: items[-1][2].append((i, t))
    sb = full = ''
    for t, i, sub in items:
        m = re.match(r'(\d+)\.\s*(.*)', t)
        sb += f'<details><summary><span class="n">{m.group(1)}</span><a href="#{i}">{esc(m.group(2))}</a></summary><ul>' + ''.join(f'<li><a href="#{a}">{esc(b)}</a></li>' for a, b in sub) + '</ul></details>'
        full += f'<li><a href="#{i}">{esc(t)}</a><ul>' + ''.join(f'<li><a href="#{a}">{esc(b)}</a></li>' for a, b in sub) + '</ul></li>'
    tpl = open(TEMPLATE/'vocabulary/template.html', encoding='utf-8').read()
    for k, v in stats.items(): tpl = tpl.replace('{{=%s}}' % k, f'{v:,}' if isinstance(v, int) else v)
    kd = open(f'{ROOT}/data/strokes.json', encoding='utf-8').read()
    lack = set(re.findall('[ぁ-んァ-ヶー一-鿿々]', re.sub('<[^>]+>', '', page))) - set(json.loads(kd))
    if lack: err.append('no stroke order (run strokes.py): ' + ''.join(sorted(lack)))
    tpl = tpl.replace('<!--STROKES-->', kd).replace('<!--SEARCH-->', json.dumps(FIND, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
    page = tpl.replace('<!--SIDEBAR-->', sb).replace('<!--TOC-->', f'<ol class="toc">{full}</ol>').replace('<!--BODY-->', radical_defs() + page)
    import fonts, notes, pager, secure; page = secure.add(fonts.face(pager.add(notes.add(page, 'V'), 'V')))
    open(HTML['V'], 'w', encoding='utf-8', newline='\n').write(page)
    # ---- reports
    with open(f'{WORK}/review.tsv', 'w', encoding='utf-8') as f:
        for (s, r), n in sorted(B.review.items()): f.write(f'{s}\t{r}\t{n}\t{B.review_ctx[(s, r)]}\n')
    with open(f'{WORK}/extra_list.txt', 'w', encoding='utf-8') as f:
        for u in sorted(ex): f.write(f'## {u}\n' + '|'.join(f'{a[0]}={a[2][:28]}' for a in ex[u]) + '\n')
        f.write('## dropped\n' + '|'.join(dropped))
    ids = set(re.findall(r'id="([^"]+)"', page)); bad = {h for h in re.findall(r'href="#([^"]+)"', page) if h not in ids and '$' not in h}
    print('leftover markup:', re.findall(r'@@\w+@@|\{\{[^}]*\}\}|;;;|:::|《', page)[:10], '| missing anchors:', sorted(bad)[:15])
    print('unused drops:', NOHIT)
    print('problems:', len(err)); print('\n'.join(err[:60])); print(stats, len(page))
    open(f'{WORK}/no_genki.txt','w',encoding='utf-8').write(' '.join(w.w for w in WORDS if w.L=='5' and 'G' not in w.src))
    # word index for flashcards / spreadsheets
    import csv
    with open(f'{ROOT}/Word list.csv', 'w', encoding='utf-8-sig', newline='') as f:
        c = csv.writer(f); c.writerow(['No.','Word','Reading','Type','Level (estimate)','Meaning','Example','Example (English)','Unit','Irodori Starter','Irodori Elementary 1','Irodori Elementary 2','Genki (0 = greetings)','ます','ない','て','た','can','Kanji N5','Kanji N4','Kanji beyond the 320','Hardest kanji level','Reading type of each kanji','Usefulness rank in this book','Kanshudo level (1 = top 500)','iKnow Core 6000 level (1 = first 1,000)'])
        for w in WORDS:
            ty = {'1':'Godan','2':'Ichidan','3':'Irregular'}.get(w.T[0]) or {'i':'い-adjective','na':'な-adjective'}.get(w.T) or TYPES[w.T]
            fm = [''.join((w.f[n][0], w.f[n][2])) if isv(w.T) and w.f[n] else '' for n in ('ます','ない','て','た','can')]
            kj = {l: ''.join(x for x in kjs(w.w) if KL.get(x, 'x') == l) for l in '54x'}
            c.writerow([w.id[1:], w.w, w.k, ty, 'N'+w.L, w.en, re.sub('《[^》]*》| ', '', w.jp), w.ex, w.unit] + [' '.join('?' if x == NOL else str(x) for x in w.src.get(b, [])) for b in ('S','E1','E2','G')] + fm + [kj['5'], kj['4'], kj['x'], {'': 'kana only', '5': 'N5', '4': 'N4', 'x': 'beyond'}[klevel(w.w)], ' '.join(f'{a}:{b}' for a, b in kinds(w.w, w.k)), w.rank or '', w.K or '', CL(w.C) if w.C else ''])
    with open(f'{ROOT}/Kanji list.csv', 'w', encoding='utf-8-sig', newline='') as f:
        c = csv.writer(f); c.writerow(['No.','Kanji','Level (Basic Kanji)','JLPT level on jisho.org','Meaning','Strokes','Newspaper frequency rank','On','Kun','Other on','Other kun','Radical','Radical name','Radical meaning','Words with the kun reading','Words with the on reading','Words with a special reading'])
        for k in KAN:
            g = lambda t: '、'.join(f'{x[0]}（{x[1]}）' for x in k['G'][t])
            c.writerow([k['no'], k['c'], 'N' + k['L'], k['jlpt'], k['en'], STK[k['c']], k['freq'], '、'.join(k['used']['on']), '、'.join(k['used']['kun']), '、'.join(k['more']['on']), '、'.join(k['more']['kun']), k['rad'][1], k['rad'][2], k['rad'][3], g('kun'), g('on'), g('sp')])
if __name__ == '__main__': build()
