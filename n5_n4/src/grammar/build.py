#!/usr/bin/env python3
"""Build the Irodori grammar guide: markdown-ish source -> one HTML page with ruby furigana."""
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parents[1]/'common'))
from paths import KNOWLEDGE, SHARED, OUT, TEMPLATE
import re, json, glob, html, sys, collections
import markdown
from bs4 import BeautifulSoup, NavigableString
import fugashi

import os
ROOT = (KNOWLEDGE/'grammar').as_posix(); WORK = OUT['G'].as_posix()
tagger = fugashi.Tagger()
tagger2 = fugashi.Tagger()   # a second one: a new call spoils the words of the first

KANJI = r'\u4e00-\u9fff\u3400-\u4dbf々〆ヶ'
JPCH = r'\u3040-\u30ff\u4e00-\u9fff\u3400-\u4dbf々〆ヶー、。！？「」『』（）〜…・\ue000-\uf8ff'
has_kanji = re.compile('[' + KANJI + ']')

def kata2hira(s):
    return ''.join(chr(ord(c) - 0x60) if 'ァ' <= c <= 'ヶ' else c for c in s)

# token surface -> reading fixes (applied when the analyzer's choice is wrong for this guide)
WORD_FIX = json.load(open(f'{ROOT}/wordfix.json', encoding='utf-8'))

review = collections.Counter()
ovr_diff = collections.Counter()
review_ctx = {}

def ruby(base, rd):
    return f'<ruby>{base}<rp>(</rp><rt>{rd}</rt><rp>)</rp></ruby>'

def align(surface, reading):
    """Split a token into kanji runs + kana and give each kanji run its reading."""
    parts = re.findall('([' + KANJI + ']+|[^' + KANJI + ']+)', surface)
    pat = ''
    for p in parts:
        pat += '(.+?)' if has_kanji.match(p) else re.escape(kata2hira(p))
    m = re.fullmatch(pat, reading)
    if not m:
        return ruby(surface, reading)
    out, gi = '', 0
    for p in parts:
        if has_kanji.match(p):
            out += ruby(p, m.group(gi + 1)); gi += 1
        else:
            out += p
    return out

def furiganize(text):
    """text may contain PUA chars standing for overrides and \u2063 for word-group spaces."""
    return text  # replaced below

OVR = re.compile('([0-9,' + KANJI + ']*[' + KANJI + '])《([^》]+)》')

PRE_FIX = [
    (r'(?<![\u4e00-\u9fff])([日月火水木金土])曜日(?!《)', None),
    (r'誕生日(?!《)', '誕生日《たんじょうび》'),
    (r'富士山(?!《)', '富士山《ふじさん》'),
    (r'辛(?=い|そう|く|す)(?!《)', '辛《から》'),
    (r'着(?=ます|ない|なかっ|て|た|る|ろ|よう|られ|せ)(?!《)', '着《き》'),
    (r'書(?=こう)(?!《)', '書《か》'),
    (r'多(?=く|い|かっ|すぎ|ければ)(?!《)', '多《おお》'),
    (r'開(?=い|か|く|き)(?!《)', '開《あ》'),
    (r'何(?=[をがもかに]|で(?!も|す|し))(?!《)', '何《なに》'),
    (r'四(?=つ)(?!《)', '四《よっ》'), (r'五(?=つ)(?!《)', '五《いつ》'), (r'六(?=つ)(?!《)', '六《むっ》'),
    (r'七(?=つ)(?!《)', '七《なな》'), (r'八(?=つ)(?!《)', '八《やっ》'), (r'九(?=つ)(?!《)', '九《ここの》'),
]
YOUBI = {'日': 'にち', '月': 'げつ', '火': 'か', '水': 'すい', '木': 'もく', '金': 'きん', '土': 'ど'}


ONES = ['', 'いち', 'に', 'さん', 'よん', 'ご', 'ろく', 'なな', 'はち', 'きゅう']
def num_head(n):
    """reading of n split as (head, last_digit, last_place) where last_place is 1, 10, 100, 1000"""
    parts = []
    for place, word in ((1000, 'せん'), (100, 'ひゃく'), (10, 'じゅう')):
        d = n // place; n %= place
        if d:
            parts.append((d, place))
    if n:
        parts.append((n, 1))
    def say(d, place):
        if place == 1: return ONES[d]
        if place == 10: return ('' if d == 1 else ONES[d]) + 'じゅう'
        if place == 100: return {1: 'ひゃく', 3: 'さんびゃく', 6: 'ろっぴゃく', 8: 'はっぴゃく'}.get(d, ONES[d] + 'ひゃく')
        return {1: 'せん', 3: 'さんぜん', 8: 'はっせん'}.get(d, ONES[d] + 'せん')
    head = ''.join(say(d, pl) for d, pl in parts[:-1])
    d, pl = parts[-1]
    return head, d, pl, say(d, pl)

def counter_reading(n, c):
    head, d, pl, last = num_head(n)
    small = (d if pl == 1 else None)
    ten = (pl == 10)
    def soku(rest, map1):  # sound change before counters starting with k/s/t/h
        if small in map1: return head + map1[small] + rest
        if ten: return head + ('' if d == 1 else ONES[d]) + 'じゅっ' + rest
        return head + last + rest
    if c == '日' or c == '日間':
        sp = {1: 'いちにち', 2: 'ふつか', 3: 'みっか', 4: 'よっか', 5: 'いつか', 6: 'むいか', 7: 'なのか', 8: 'ようか', 9: 'ここのか'}
        if n == 10: r = 'とおか'
        elif n == 20: r = 'はつか'
        elif pl == 1 and d == 4: r = head + 'よっか'
        elif n < 10: r = sp[n]
        else: r = head + {7: 'しち', 9: 'く'}.get(small, last) + 'にち'
        return r + ('かん' if c == '日間' else '')
    if c in ('時', '時間'):
        return head + {4: 'よ', 7: 'しち', 9: 'く'}.get(small, last) + ('じ' if c == '時' else 'じかん')
    if c == '月':
        return head + {4: 'し', 7: 'しち', 9: 'く'}.get(small, last) + 'がつ'
    if c in ('年', '年間', '円'):
        return head + {4: 'よ'}.get(small, last) + {'年': 'ねん', '年間': 'ねんかん', '円': 'えん'}[c]
    if c == '分':
        if small in (1, 3, 4, 6, 8) or ten:
            return soku('ぷん', {1: 'いっ', 3: 'さん', 4: 'よん', 6: 'ろっ', 8: 'はっ'})
        return head + last + 'ふん'
    if c in ('回', '階', '個', '歳'):
        if c == '歳' and n == 20: return 'はたち'
        base = {'回': 'かい', '階': 'かい', '個': 'こ', '歳': 'さい'}[c]
        if c == '階' and small == 3: return head + 'さんがい'
        return soku(base, {1: 'いっ', 6: 'ろっ', 8: 'はっ'})
    if c in ('本', '杯'):
        if small == 3: return head + 'さん' + ('ぼん' if c == '本' else 'ばい')
        if small in (1, 6, 8) or ten:
            return soku('ぽん' if c == '本' else 'ぱい', {1: 'いっ', 6: 'ろっ', 8: 'はっ'})
        return head + last + ('ほん' if c == '本' else 'はい')
    if c in ('週間', '週目'):
        rest = 'しゅうかん' if c == '週間' else 'しゅうめ'
        return soku(rest, {1: 'いっ', 8: 'はっ'})
    if c == 'か月':
        return soku('かげつ', {1: 'いっ', 6: 'ろっ'})
    if c == '人':
        return {1: 'ひとり', 2: 'ふたり'}.get(n, head + {4: 'よ', 7: 'しち'}.get(small, last) + 'にん')
    simple = {'枚': 'まい', '台': 'だい', '番': 'ばん', '度': 'ど'}
    return head + last + simple[c]

COUNTERS = '日間|時間|年間|週間|週目|か月|日|時|月|年|円|分|回|階|個|歳|本|杯|人|枚|台|番|度'
NUMC = re.compile('(?<![0-9,])([0-9][0-9,]*)(' + COUNTERS + ')(?!《)')
def number_fix(s):
    return NUMC.sub(lambda m: m.group(1) + m.group(2) + '《' + counter_reading(int(m.group(1).replace(',', '')), m.group(2)) + '》', s)

def prefix(s):
    s = number_fix(s)
    s = re.sub(PRE_FIX[0][0], lambda m: m.group(1) + '曜日《' + YOUBI[m.group(1)] + 'ようび》', s)
    for pat, rep in PRE_FIX[1:]:
        s = re.sub(pat, rep, s)
    return s

def segments(surface, reading):
    """[(text, reading_or_None)] for one token."""
    parts = re.findall('([' + KANJI + ']+|[^' + KANJI + ']+)', surface)
    pat = ''
    for p in parts:
        pat += '(.+?)' if has_kanji.match(p) else re.escape(kata2hira(p))
    m = re.fullmatch(pat, reading)
    if not m:
        return [(surface, reading)]
    out, gi = [], 0
    for p in parts:
        if has_kanji.match(p):
            out.append((p, m.group(gi + 1))); gi += 1
        else:
            out.append((p, None))
    return out

def align(surface, reading):
    return ''.join(ruby(t, r) if r else t for t, r in segments(surface, reading))

def clean_ctx(t):
    t = OVR.sub(lambda m: m.group(1), prefix(t))
    return re.sub('[ \u2063]', '', t)

SPACER = '<span class="ws"> </span>'

def process_text(s, left='', right=''):
    """HTML for one text node: overrides, auto ruby with neighbour context, word-group spacers."""
    s = prefix(s)
    s = re.sub('(?<=[' + JPCH + ']) (?=[' + JPCH + '])', '\u2063', s)
    # compact text (no spacers), override spans
    C, spacers, spans = '', set(), {}
    i = 0
    while i < len(s):
        m = OVR.match(s, i)
        if m:
            spans[len(C)] = (len(C) + len(m.group(1)), m.group(1), m.group(2))
            C += m.group(1); i = m.end(); continue
        if s[i] == '\u2063':
            spacers.add(len(C))
        else:
            C += s[i]
        i += 1
    if not has_kanji.search(C):
        out = []
        for p, ch in enumerate(C):
            if p in spacers: out.append(SPACER)
            out.append(html.escape(ch))
        return ''.join(out)
    L = clean_ctx(left)[-8:]
    R = clean_ctx(right)[:8]
    full = L + C + R
    off = len(L)
    seg_at = {}
    pos = 0
    # the spaces between word groups are kept for the analyser, so that no word runs over a space
    sp = {off + p for p in spacers} | ({off} if left[-1:] in (' ', '\u2063') else set()) | ({off + len(C)} if right[:1] in (' ', '\u2063') else set())
    for w in tagger(''.join((' ' if n in sp else '') + c for n, c in enumerate(full))):
        surf = w.surface
        a = full.find(surf, pos)
        if a < 0:
            continue
        pos = a + len(surf)
        if not has_kanji.search(surf):
            continue
        rd = WORD_FIX.get(surf)
        if rd is None and (a in sp or full[a-1:a] == ' ') and w.feature.pos1 == '接尾辞':   # a new word group never starts with a suffix: 来月 | 国に = くに, not こく
            alone = list(tagger2('。' + full[a:]))[1]
            if alone.surface == surf: rd = kata2hira(alone.feature.kana or '')
        if rd is None:
            rd = kata2hira(w.feature.kana or w.feature.pron or '')
        if not rd or rd == '*':
            continue
        in_span = any(st <= a - off < sp[0] for st, sp in spans.items())
        if off <= a < off + len(C) and not in_span:
            review[(surf, rd)] += 1
            review_ctx.setdefault((surf, rd), full[max(0, a - 8):a + len(surf) + 8])
        q = a
        for t, r in segments(surf, rd):
            if r:
                for k in range(q, q + len(t)):
                    seg_at[k] = (q, q + len(t), r)
            q += len(t)
    out, p = [], 0
    while p < len(C):
        if p in spacers and p: out.append(SPACER)
        elif p in spacers: out.append(SPACER)
        if p in spans:
            e, b, r = spans[p]
            out.append(align(b, r)); p = e; continue
        sg = seg_at.get(p + off)
        if sg and has_kanji.match(C[p]):
            a, e, r = sg
            a2, e2 = max(a, off), min(e, off + len(C))
            if (a2, e2) != (a, e):          # the word is cut by the headword: take away the headword's part of the reading
                if CUT and e2 < e and r.endswith(CUT[0]): r = r[:-len(CUT[0])]
                elif CUT and a2 > a and r.startswith(CUT[0]): r = r[len(CUT[0]):]
                else: split_log.append(full[a:e] + ' ' + r)
            out.append(ruby(html.escape(full[a2:e2]), r))
            p = e2 - off; continue
        out.append(html.escape(C[p])); p += 1
    return ''.join(out)

split_log = []
CUT = []

# ---------- lesson data for chips ----------
LES = json.load(open(f'{SHARED.as_posix()}/lessons.json', encoding='utf-8'))
CIRC = '➊➋➌➍➎➏➐➑➒➓'
BOOKNAME = {'S': 'Starter', 'E1': 'Elementary 1', 'E2': 'Elementary 2'}

def chip(m):
    book, les, note, label = m.group(1), m.group(2), m.group(3), m.group(4)
    book = book.rstrip('-')
    key = f'{book}-{les}'
    title = LES.get(key, {}).get('title', '')
    if note:
        n = note if note == '◆' else CIRC[int(note) - 1]
    else:
        n = ''
    txt = f'{book}{les}' if book == 'S' else f'{book}·{les}'
    txt = f'{txt} {n}'.strip()
    if label:
        txt += f' <i>{html.escape(label)}</i>'
    tip = f'{BOOKNAME[book]} Lesson {les}'
    if note:
        tip += ' · ' + ('summary box ◆' if note == '◆' else f'grammar note {n}')
    if title:
        tip += f' · 「{title}」'
    return f'<a class="chip" href="#idx-{key}" title="{html.escape(tip)}">{txt}</a>'

CHIP = re.compile(r'\{\{(S|E1-|E2-)(\d+)(?:\.([0-9]+|◆))?(?:\|([^}]*))?\}\}')
LV = {'N5': '<span class="lv n5">N5</span>', 'N4': '<span class="lv n4">N4</span>',
      'N3': '<span class="lv n3">N3 bridge</span>', '+': '<span class="lv x" title="Not taught in Irodori Starter–Elementary 2">Extra</span>'}

def inline(s):
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'(?<![\w*])\*(?!\s)(.+?)\*(?!\w)', r'<em>\1</em>', s)
    return s

_RO = None
ro_log = []
def ro(jp):
    global _RO
    if _RO is None:
        import romaji as _m
        _RO = _m
    r = _RO.romaji(jp)
    ro_log.append((jp, r))
    return f'<span class="ro nofuri">{html.escape(r)}</span>' if r else ''

XJ = '[' + JPCH + '0-9 \u2063/／→*]|《[^》]*》|\\*\\*'
MARK = re.compile('([×○])\\s*((?:[' + JPCH + '0-9\u2063 *]|《[^》]*》|[/／](?! ?[×○])|, ?(?=[\u3040-\u30ff\u4e00-\u9fff]))+)(\\s*\\((?:[^()]|\\([^()]*\\))*\\)|\\s*—\\s+[^×○]+?[.?!])?')
XO = {'×': 'no', '○': 'ok'}
def xo(line):
    """wrong / right pairs in running text -> one line each, with coloured marks"""
    ms = [m for m in MARK.finditer(line) if re.search('[\u3040-\u30ff\u4e00-\u9fff]', m.group(2)) and not re.search(r'(?:\(|\bnot |= |— )$', line[:m.start()])]
    if not ms: return None
    out, pos, block = [], 0, []
    def flush():
        if block: out.append('<div class="xo">' + ''.join(block) + '</div>'); block.clear()
    def text(s):
        s = re.sub(r'^[\s.,;→/。]+|(?:\s*[→/;,]|\s+(?:Say|Also:?|or))+\s*$', '', s).strip()
        if s and re.search(r'\w', s):
            flush(); out.append(s[0].upper() + s[1:])
    for m in ms:
        text(line[pos:m.start()])
        jp, note = m.group(2).strip(' \u2063/'), (m.group(3) or '').strip()
        note = re.sub(r'^—\s*', '', note)
        note = note[1:-1] if note.startswith('(') and note.endswith(')') else note
        note = re.sub(r'\[([^\]]+)\]\((#[^)]+)\)', r'<a href="\2">\1</a>', note)
        note = note[0].upper() + note[1:] if note else ''
        block.append(f'<div class="{XO[m.group(1)]}"><b class="mk" aria-label="{"wrong" if m.group(1) == "×" else "right"}">{m.group(1)}</b><span class="jp">{inline(jp)}</span>{ro(jp)}'
                     + (f'<span class="en">{inline(note)}</span>' if note else '') + '</div>')
        pos = m.end()
    tail = line[pos:]
    text(tail); flush()
    return out

def example(jp, en):
    """one example; two speakers (A: … B: …  or  question — answer) get one line each"""
    jp, en = jp.strip(), en.strip()
    turns = None
    if re.match(r'A:', jp): turns = [(a, b.strip()) for a, b in re.findall(r'([A-D]):\s*(.*?)(?=\s+[A-D]:|$)', jp)]
    elif ' — ' in jp: turns = list(zip('ABAB', [x.strip() for x in jp.split(' — ')]))
    if turns and len(turns) > 1:
        ens = re.split(r'\s+—\s+', en, maxsplit=len(turns) - 1)
        if len(ens) != len(turns): print('A/B: English does not match:', jp[:40]); ens = [''] * (len(turns) - 1) + [en]
        return '<div class="ex ab">' + ''.join(f'<div class="tn"><b>{w}</b><span class="jp">{inline(j)}</span>{ro(j)}<span class="en">{inline(e)}</span></div>' for (w, j), e in zip(turns, ens)) + '</div>'
    js, es = re.split(r'\s+/\s+', jp), re.split(r'\s+/\s+', en)
    if len(js) > 1 and len(js) == len(es): return ''.join(example(j, e) for j, e in zip(js, es))
    return f'<div class="ex"><span class="jp">{inline(jp)}</span>{ro(jp)}<span class="en">{inline(en)}</span></div>'

def low(r):
    """cards hold pieces of a sentence: no capital letter, except in names"""
    return re.sub(r'(nofuri">)([A-Z][a-z]*)', lambda m: m[1] + (m[2] if re.match('Nihon|Toukyou|Oosaka|Tanaka|Danan|Fuji|Kyouto', m[2]) else m[2].lower()), r)

def parts(s):
    """parts: 私は = I (topic) | 行きます = go // I go.   -> cards: Japanese, romaji, word-by-word English"""
    body, _, en = s.partition('//')
    c = ''
    for x in body.split('|'):
        j, _, g = x.strip().partition(' = ')
        c += f'<span class="pt"><span class="jp">{inline(j.strip())}</span>{low(ro(j.strip()))}<span class="gl">{inline(g.strip())}</span></span>'
    return f'<div class="parts"><div class="pr">{c}</div>' + (f'<div class="en">{inline(en.strip())}</div>' if en.strip() else '') + '</div>'

UNIT_HOURS = {0: 1, 1: 3, 2: 3, 3: 2, 4: 7, 5: 5, 6: 7, 7: 6, 8: 8, 9: 7, 10: 6, 11: 6, 12: 3,
              13: 6, 14: 5, 15: 4, 16: 5, 17: 4, 18: 6, 19: 3}
UNIT_LEVEL = {0: '—', 1: 'N5', 2: 'N5', 3: 'N5', 4: 'N5', 5: 'N5', 6: 'N5', 7: 'N5', 8: 'N5\u2011N4', 9: 'N5\u2011N4', 10: 'N5\u2011N4',
              11: 'N4', 12: 'N5\u2011N4', 13: 'N4', 14: 'N4', 15: 'N4', 16: 'N4', 17: 'N4', 18: 'N4', 19: 'review'}

def days(h, per):
    return -(-h // per)

def time_line(u):
    h = UNIT_HOURS[u]
    return (f'<p class="time"><b>Study time</b> about {h} h · at 1 h a day: {days(h, 1)} day{"s" if days(h, 1) > 1 else ""}'
            f' · intensive 2 h a day: {days(h, 2)} day{"s" if days(h, 2) > 1 else ""}</p>')

def studyplan(src):
    titles = {int(m.group(1)): m.group(2) for m in re.finditer(r'^## <span class="num">(\d+)\.</span>\s*(.*?)\s*\{#', src, re.M)}
    rows = ['| Unit | Level | Hours | Days at 1 h/day | Days at 2 h/day | Running total |', '|---|---|---|---|---|---|']
    tot = 0
    for u in sorted(UNIT_HOURS):
        h = UNIT_HOURS[u]; tot += h
        t = re.sub(r'\{\{[^}]*\}\}', '', titles.get(u, '')).split(':')[0]
        rows.append(f'| [{u}](#u{u}) {t} | {UNIT_LEVEL[u]} | {h} h | {days(h, 1)} | {days(h, 2)} | {tot} h |')
    n5 = sum(UNIT_HOURS[u] for u in range(0, 8))
    rows.append(f'| **Total** | N5–N4 | **{tot} h** | **{tot} days** (about {round(tot / 7)} weeks) | **{days(tot, 2)} days** (about {round(days(tot, 2) / 7)} weeks) | |')
    return '\n'.join(rows) + f'\n\n**N5 grammar** (Units 0–7) takes about **{n5} hours**; adding the N4 grammar (Units 8–19) brings the total to about **{tot} hours**, i.e. roughly {round(tot / 7)} weeks at one hour a day, or {round(days(tot, 2) / 7)} weeks at two hours a day.'

def preprocess(src):
    lines = src.split('\n')
    out, i = [], 0
    while i < len(lines):
        l = lines[i]
        if l.startswith(':::dlg'):
            title = l[6:].strip()
            rows = []
            i += 1
            while lines[i].strip() != ';;;':
                t = lines[i].strip()
                if t:
                    who, rest = t.split(':', 1)
                    jp, _, en = rest.partition('//')
                    rows.append(f'<div class="dl"><b>{who.strip()}</b><span class="jp">{inline(jp.strip())}</span>{ro(jp.strip())}'
                                f'<span class="en">{inline(en.strip())}</span></div>')
                i += 1
            out += ['', f'<div class="dlg"><div class="dh">Dialogue · {inline(title)}</div><div class="dcols"><span>Japanese · romaji</span><span>English</span></div>' + ''.join(rows) + '</div>', '']
            i += 1; continue
        if l.startswith(':::'):
            kind, _, title = l[3:].partition(' ')
            out += ['', f'<div class="box {kind}" markdown="1">', '']
            if title:
                out += [f'<p class="bt">{title}</p>', '']
            i += 1; continue
        if l.strip() == ';;;':
            out += ['', '</div>', '']; i += 1; continue
        if l.startswith('ex:'):
            exs = []
            while i < len(lines) and lines[i].startswith('ex:'):
                jp, _, en = lines[i][3:].partition('//')
                exs.append(example(jp, en))
                i += 1
            out += ['', '<div class="exs">' + ''.join(exs) + '</div>', '']
            continue
        if l.startswith('parts:'):
            out += ['', parts(l[6:]), '']; i += 1; continue
        if '×' in l and not l.startswith(('|', 'pat:', 'goal:')):
            r = xo(re.sub(r'^- ', '', l))
            if r:
                for x in r: out += ['', x, '']
                i += 1; continue
        if l.startswith('pat:'):
            pats = []
            while i < len(lines) and lines[i].startswith('pat:'):
                pt = lines[i][4:].strip()
                jp_part = re.split(r'\s\*(?!\*)', pt)[0]
                pats.append('<div class="pat">' + inline(pt) + ro(jp_part.replace('&nbsp;', ' ')) + '</div>')
                i += 1
            out += ['', '<div class="pats">' + ''.join(pats) + '</div>', '']
            continue
        mu = re.match(r'^## <span class="num">(\d+)\.</span>', l)
        if mu and int(mu.group(1)) in UNIT_HOURS:
            out.append(l)
            # put the time line after the unit lead paragraph
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and lines[j].startswith('<p class="lead">'):
                out += ['', lines[j], '', time_line(int(mu.group(1))), '']
                i = j + 1
            else:
                out += ['', time_line(int(mu.group(1))), '']
                i += 1
            continue
        if l.startswith('goal:'):
            out += ['', f'<p class="goal"><b>Goal</b> {inline(l[5:].strip())}</p>', '']
            i += 1; continue
        if l.startswith('%%'):
            body = l[2:].strip()
            segs = []
            for part in body.split(';'):
                k, _, v = part.partition(':')
                segs.append(f'<span class="rk">{k.strip()}</span> {v.strip()}')
            out += ['', '<div class="refs">' + ' '.join(segs) + '</div>', '']
            i += 1; continue
        out.append(l); i += 1
    return '\n'.join(out)

def mark_spaces(src):
    J = '[' + JPCH + '》]'
    src = re.sub('(?<=' + J + ') (?=' + J + ')', '\u2063', src)
    src = re.sub('(?<=' + J + ') (?=\\*\\*' + J + ')', '\u2063', src)
    src = re.sub('(?<=' + J + '\\*\\*) (?=' + J + ')', '\u2063', src)
    return src

def compare(num):
    """the Irodori / Genki comparison at the start of 20.4: text from genki_compare.md, numbers and tables from genki.json ("iro": no / part)"""
    P = [(int(l[1:]), p) for l, d in GENKI.items() for p in d['points'] if not p.get('extra')]
    n = lambda k, a=1, b=23: sum(1 for l, p in P if a <= l <= b and (k is None or p.get('iro', 'full') == k))
    cell = lambda k, a, b: f'{n(k, a, b)} ({round(100 * n(k, a, b) / n(None, a, b))}%)'
    where = lambda p: ', '.join(f'[{num[x][0]}](#{x})' for x in p['sec'])
    les = lambda l: f'<a class="chip gk" href="#idx-G{l}" title="Genki, Lesson {l}">L{l}</a>'
    t = open(f'{ROOT}/genki_compare.md', encoding='utf-8').read()
    iro = len(set(re.findall(r'\{\{((?:S|E1-|E2-)\d+\.\d+)\}\}', t)))
    share = ['| | Genki I (L1–12) | Genki II (L13–23) | Together |', '|---|---|---|---|']
    for name, k in (('Also taught in Irodori', 'full'), ('Partly taught', 'part'), ('Not taught in Irodori', 'no')):
        share.append(f'| {name} | {cell(k, 1, 12)} | {cell(k, 13, 23)} | **{cell(k, 1, 23)}** |')
    share.append(f'| All numbered points | {n(None, 1, 12)} | {n(None, 13, 23)} | **{n(None)}** |')
    only = ['| Genki point | Meaning | Genki | Here |', '|---|---|---|---|'] + [f'| {p["label"]} | {p["en"]} | {les(l)} | {where(p)} |' for l, p in P if p.get('iro') == 'no']
    part = ['| Genki point | Irodori has | This guide adds | Genki | Here |', '|---|---|---|---|---|'] + [f'| {p["label"]} | {p["iro_has"]} | {p["iro_adds"]} | {les(l)} | {where(p)} |' for l, p in P if p.get('iro') == 'part']
    for k, v in {'all': n(None), 'no': n('no'), 'part': n('part'), 'full%': f'{round(100 * n("full") / n(None))}%', 'iro': iro, 'iro%': f'{round(100 * iro / 232)}%',
                 'share': '\n'.join(share), 'only': '\n'.join(only), 'partly': '\n'.join(part)}.items():
        t = t.replace('{{CMP:' + k + '}}', str(v))
    assert '{{CMP' not in t
    return t.split('\n')

def make_index(src):
    num = {}
    for m in re.finditer(r'^###\s+([\d.]+)\s+(.*?)\s*\{#(s[\d-]+)\}', src, re.M):
        num[m.group(3)] = (m.group(1), re.sub(r'\{\{[^}]*\}\}', '', m.group(2)).strip())
    out = ['', '## <span class="num">20.</span> Lesson index: Irodori and Genki {#u20}', '',
           '<p class="lead">Every grammar note (文法《ぶんぽう》ノート) and summary box (◆) in the three books, lesson by lesson, with a link to where this guide explains it. After them come a comparison of *Irodori* and *Genki*, and the 23 lessons of the *Genki* textbooks (3rd edition), so you can also use this guide next to <em>Genki</em>. Lesson titles are the books\' own.</p>', '']
    books = [('S', 'Starter (入門《にゅうもん》, A1)', 's20-1'), ('E1', 'Elementary 1 (初級《しょきゅう》1, A2)', 's20-2'), ('E2', 'Elementary 2 (初級《しょきゅう》2, A2)', 's20-3')]
    for b, name, hid in books:
        out += [f'### {name} {{#{hid}}}', '', '<div class="idx">']
        for n in range(1, 19):
            key = f'{b}-{n}'
            d = LES[key]
            items = []
            for note, label, sec in d['notes']:
                mark = '◆' if note == '◆' else (CIRC[int(note) - 1] if note else '')
                sn, st = num.get(sec, ('?', ''))
                items.append(f'<li><b>{mark}</b> {html.escape(label)} → <a href="#{sec}">{sn} {html.escape(st)}</a></li>')
            out.append(f'<div class="les" id="idx-{key}"><div class="lh">Lesson {n}</div><div><div class="lt">{d["title"]}</div>'
                       f'<div class="tp">{d["topic"]}</div><ul>{"".join(items)}</ul></div></div>')
        out += ['</div>', '']
    for name, hid, a, b, intro in [('Irodori and Genki compared; Genki I (Lessons 1–12)', 's20-4', 1, 12, True), ('Genki II (Lessons 13–23)', 's20-5', 13, 23, False)]:
        out += [f'### {name} {{#{hid}}}', '']
        if intro: out += compare(num) + ['The numbers are the grammar points of each lesson, in the order of the textbook. Points without a number are extra topics, such as counting. The list was made from the publisher\'s public lesson contents, not from the pages of the book, so the page numbers are missing.', '']
        out += ['<div class="idx">']
        for n in range(a, b + 1):
            d = GENKI[f'L{n}']; items = []
            for p in d['points']:
                links = ', '.join(f'<a href="#{x}">{num[x][0]} {html.escape(num[x][1])}</a>' for x in p['sec'])
                mark = '' if p.get('extra') else CIRC[p['n'] - 1]
                en = '' if p['en'] == p['label'] else f' ({html.escape(p["en"])})'
                items.append(f'<li><b>{mark}</b> {html.escape(p["label"])}{en}{" {{+}}" if p.get("iro") == "no" else ""} → {links}</li>')
            out.append(f'<div class="les" id="idx-G{n}"><div class="lh">Lesson {n}</div><div><div class="lt">{d["title"]}</div>'
                       f'<div class="tp">{html.escape(d["en"])}</div><ul>{"".join(items)}</ul></div></div>')
        out += ['</div>', '']
    return '\n'.join(out)

GENKI = json.load(open(f'{ROOT}/genki.json', encoding='utf-8'))
def genki_refs(src):
    """adds 'Genki: L5 · L6' to the reference line of every section that a Genki point links to"""
    back = {}
    for l, d in GENKI.items():
        for p in d['points']:
            for s in p['sec']:
                back.setdefault(s, [])
                if l not in back[s]: back[s].append(l)
    def f(m):
        ls = back.pop(m[2], None)
        if not ls: return m[0]
        v = ' '.join(f'<a class="chip gk" href="#idx-G{l[1:]}" title="Genki, Lesson {l[1:]}">{l}</a>' for l in sorted(ls, key=lambda x: int(x[1:])))
        return m[1] + (m[3] + ' ; ' if m[3] else '\n%% ') + 'Genki: ' + v
    src = re.sub(r'(^### .*?\{#(s[\d-]+)\}[^\n]*\n)(\s*%%[^\n]*)?', f, src, flags=re.M)
    assert not back, back
    return src

def build():
    src = ''
    for f in sorted(glob.glob(f'{ROOT}/content/*.md')):
        src += open(f, encoding='utf-8').read() + '\n\n'
    src += make_index(src)
    src = genki_refs(src)
    src = mark_spaces(src)
    src = src.replace('{{STUDYPLAN}}', studyplan(src))
    src = preprocess(src)
    src = CHIP.sub(chip, src)
    for k, v in LV.items():
        src = src.replace('{{' + k + '}}', v)
    body = markdown.markdown(src, extensions=['tables', 'attr_list', 'md_in_html'])
    soup = BeautifulSoup(body, 'html.parser')
    # column labels for the phone card layout
    for t in soup.find_all('table'):
        hdr = [th.get_text(' ', strip=True) for th in t.find_all('th')]
        for tr in t.find_all('tr'):
            for k, td in enumerate(tr.find_all('td')):
                if k < len(hdr):
                    td['data-l'] = re.sub('《[^》]*》', '', hdr[k])
    # tables get a scroll wrapper
    for t in soup.find_all('table'):
        w = soup.new_tag('div', attrs={'class': 'tw'})
        t.wrap(w)
    # romaji under Japanese table cells; examples in a cell: Japanese, romaji, English on their own lines
    JPRE = re.compile('[\u3040-\u30ff\u4e00-\u9fff]')
    plain = lambda h: re.sub('《[^》]*》', '', re.sub(r'<[^>]+>', '', h))
    def bare(td):
        """cell text without level tags, lesson chips and section numbers"""
        c = BeautifulSoup(str(td), 'html.parser')
        for x in c.select('.lv, .chip'): x.decompose()
        for x in c.find_all('a'):
            if re.fullmatch(r'\d+(\.\d+)?', x.get_text()): x.decompose()
        return re.sub(r'\s*\(\s*\)', '', c.get_text()).strip()
    def line3(j, e, who=''):
        return f'<div class="cx">{"<b>" + who + "</b> " if who else ""}<span class="jp">{j}</span>{ro(re.sub(r"<[^>]+>", "", j))}<span class="en">{e}</span></div>'
    def cell(td):
        h = td.decode_contents().strip()
        if td.select('.lv, .chip'): return None
        h = re.sub(r'([。？！](?:</strong>)?)\s+(?=[A-Z(])', r'\1 — ', h) if ' — ' not in h else h
        ps = re.split(r'\s+—\s+', h)
        first = plain(ps[0])
        if len(ps) < 2 or len(JPRE.findall(first)) < 4 or len(re.findall('[A-Za-z]', re.sub(r'\b[AB]:', '', first))) > 3: return None
        if not re.search('[。？！…]', first) and len(JPRE.findall(first)) < 9: return None
        tn = re.findall(r'([AB]):\s*(.*?)(?=\s+[AB]:|$)', ps[0])
        if tn:
            if len(tn) != len(ps) - 1: print('cell A/B:', first[:40]); return None
            return ''.join(line3(j, e, w) for (w, j), e in zip(tn, ps[1:]))
        out, jp = [], ps[0]
        for k, p in enumerate(ps[1:], 1):
            if k < len(ps) - 1:
                m = re.match(r'(.*?[.?!")…])\s*(?:/\s*)?((?:<[^>]+>|「)*[\u3040-\u30ff\u4e00-\u9fff〜0-9（].*)$', p, re.S) if ' / ' not in p else re.match(r'(.*)\s/\s*(.*)$', p, re.S)
                if not m: print('cell not split:', plain(p)[:60]); return None
                out.append(line3(jp, m.group(1))); jp = m.group(2)
            else: out.append(line3(jp, p))
        return ''.join(out)
    for td in soup.find_all('td'):
        tr = td.find_parent('tr'); tbl = td.find_parent('table')
        ths = tbl.find_all('th') if tbl else []
        col = tr.find_all('td').index(td) if tr else -1
        head = ths[col].get_text().strip().lower() if 0 <= col < len(ths) else ''
        raw = bare(td)
        if head == 'reading':
            first = re.split(r'\s+\(', raw.replace('\u2063', ' '))[0]
            if re.fullmatch(r'[\u3041-\u30ffー\s/／]+', first.strip()):
                if _RO is None: ro('')
                r = _RO.tidy(_RO.reading_romaji(first))
                ro_log.append((first, r))
                td.append(BeautifulSoup(f'<span class="ro nofuri">{html.escape(r)}</span>', 'html.parser'))
                continue
        c = cell(td)
        if c:
            td.clear(); td.append(BeautifulSoup(c, 'html.parser')); continue
        txt = re.sub('《[^》]*》', '', re.split(r'\s+[—]\s+', raw)[0])
        jp = len(JPRE.findall(txt)); lat = len(re.findall('[A-Za-z]', txt))
        if jp >= 2 and jp > lat:
            r = ro(re.split(r'\s+[—]\s+', raw)[0].strip().replace('/', '／'))
            if r: td.append(BeautifulSoup(r, 'html.parser'))
    # coloured marks for right and wrong wherever they still stand in a line
    for node in soup.find_all(string=re.compile('[×○]')):
        if any(p.name == 'b' and 'mk' in (p.get('class') or []) for p in node.parents) or 'ro' in (node.parent.get('class') or []): continue
        if not re.search('[×○]\\s*(?:$|[\u3040-\u30ff\u4e00-\u9fff])', str(node)): continue
        node.replace_with(BeautifulSoup(re.sub('([×○])', lambda m: f'<b class="mk {XO[m.group(1)]}">{m.group(1)}</b>', html.escape(str(node), quote=False)), 'html.parser'))
    # furigana on every text node, with neighbouring text in the same block as context
    skip = {'code', 'rt', 'rp', 'ruby', 'script', 'style'}
    BLOCKS = {'p', 'td', 'th', 'li', 'div', 'span', 'h1', 'h2', 'h3', 'h4', 'a'}
    nodes = []
    for node in soup.find_all(string=True):
        if not isinstance(node, NavigableString):
            continue
        if any(p.name in skip for p in node.parents if p.name):
            continue
        nodes.append(node)
    def block_of(n):
        for p in n.parents:
            if p.name in ('p', 'td', 'th', 'li', 'h2', 'h3', 'h4') or (p.name in ('div', 'span') and set(p.get('class') or []) & {'jp', 'pat', 'lt', 'en', 'bt', 'gl'}):
                return id(p)
        return None
    texts = [str(n) for n in nodes]
    blocks = [block_of(n) for n in nodes]
    for k, node in enumerate(nodes):
        s = texts[k]
        if not (has_kanji.search(s) or '《' in s or '\u2063' in s or re.search('[' + JPCH + '] [' + JPCH + ']', s)):
            continue
        left = texts[k - 1] if k and blocks[k - 1] == blocks[k] and blocks[k] is not None else ''
        right = texts[k + 1] if k + 1 < len(nodes) and blocks[k + 1] == blocks[k] and blocks[k] is not None else ''
        frag = BeautifulSoup(process_text(s, left, right), 'html.parser')
        node.replace_with(frag)
    # TOC from h2/h3
    toc = []
    for h in soup.find_all(['h2', 'h3']):
        if not h.get('id'):
            continue
        txt = ''.join(x for x in h.find_all(string=True)
                      if not any(par.name in ('rt', 'rp') or 'lv' in (par.get('class') or []) for par in x.parents if par.name))
        toc.append((h.name, h['id'], re.sub(r'\s+', ' ', txt).strip()))
    tpl = open(TEMPLATE/'grammar/template.html', encoding='utf-8').read()
    units = [t for t in toc if t[0] == 'h2']
    nav = ''.join(f'<a href="#{i}">{html.escape(short(t))}</a>' for _, i, t in units)
    full = '<ol class="toc">'
    cur = None
    for lvl, i, t in toc:
        if lvl == 'h2':
            if cur is not None: full += '</ul></li>'
            full += f'<li><a href="#{i}">{html.escape(t)}</a><ul>'
            cur = i
        else:
            full += f'<li><a href="#{i}">{html.escape(t)}</a></li>'
    full += '</ul></li></ol>'
    sbh, cur = '', None
    for lvl, i, t in toc:
        if lvl == 'h2':
            if cur is not None: sbh += '</ul></details>'
            m = re.match(r'(\d+)\.\s*(.*)', t)
            n, tt = (m.group(1), m.group(2)) if m else ('', t)
            sbh += f'<details><summary><span class="n">{n}</span><a href="#{i}">{html.escape(tt)}</a></summary><ul>'
            cur = i
        else:
            sbh += f'<li><a href="#{i}">{html.escape(t)}</a></li>'
    sbh += '</ul></details>'
    tpl = tpl.replace('<!--SIDEBAR-->', sbh)
    page = tpl.replace('<!--NAV-->', nav).replace('<!--TOC-->', full).replace('<!--BODY-->', str(soup))
    open(f'{WORK}/index.html', 'w', encoding='utf-8').write(page)
    with open(f'{WORK}/review.tsv', 'w', encoding='utf-8') as f:
        for (s, r), n in sorted(review.items(), key=lambda x: x[0]):
            f.write(f'{s}\t{r}\t{n}\t{review_ctx[(s, r)]}\n')
    with open(f'{WORK}/ovr_diff.tsv', 'w', encoding='utf-8') as f:
        for (b, r, a), n in sorted(ovr_diff.items()):
            f.write(f'{b}\t{r}\t(auto {a})\t{n}\n')
    from kanakit import Cutlet
    kc = Cutlet(); norm = lambda x: re.sub(r'[^a-z0-9]', '', x.lower().replace('wo', 'o').replace('ou', 'o').replace('uu', 'u'))
    with open(f'{WORK}/romaji_check.tsv', 'w', encoding='utf-8') as f:
        n = 0
        for jp, r in ro_log:
            plain = re.sub('《[^》]*》|\\*', '', jp)
            c = kc.romaji(plain.replace(' ', ''))
            c = c.replace('Watakushi', 'Watashi').replace('watakushi', 'watashi').replace('Nippon', 'Nihon').replace('nippon', 'nihon')
            if norm(c) != norm(r):
                f.write(f'{plain}\t{r}\t(cutlet: {c})\n'); n += 1
    print('romaji differences to review:', n, 'of', len(ro_log))
    print('split tokens:', split_log[:40])
    print('ok', len(page), 'chars;', len(review), 'distinct kanji words')

def short(t):
    m = re.match(r'(\d+)\.?\s*(.*)', t)
    return t if not m else f'{m.group(1)} {m.group(2).split("—")[0].split(":")[0].strip()}'

if __name__ == '__main__':
    build()
