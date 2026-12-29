"""Which reading does each kanji of a word use? align(word, kana) -> [(kanji, kana, 'on' | 'kun', base reading)] or None (special reading such as 今日 きょう)."""
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parents[1]/'common'))
from paths import KNOWLEDGE
import json, re, os, functools
T = json.load(open(KNOWLEDGE/'vocabulary/data/kanji_readings.json', encoding='utf-8'))
H = lambda s: ''.join(chr(ord(c) - 96) if 'ァ' <= c <= 'ヶ' else c for c in s)
DAK = dict(zip('かきくけこさしすせそたちつてとはひふへほ', 'がぎぐげござじずぜぞだぢづでどばびぶべぼ')); HAN = dict(zip('はひふへほ', 'ぱぴぷぺぽ'))
MASU = dict(zip('うくぐすつぬぶむる', 'いきぎしちにびみり'))
KJ = re.compile('[一-鿿]')
# whole-word readings: the kana cannot be divided between the kanji
WHOLE = set('今日 明日 昨日 大人 今年 今朝 一人 二人 一日:ついたち 二日 二十日 時計 上手 下手 部屋 八百屋 眼鏡 果物 景色 友達 息子 田舎 相撲 浴衣 梅雨 風邪 真面目 真っ赤 真っ青 土産 お土産 台詞 素人 お母さん お父さん お兄さん お姉さん 母さん 父さん 兄さん 姉さん 手伝う 手伝い 仮名 平仮名 片仮名 明後日 一昨日 昨夜 今夜は 七夕 紅葉:もみじ 文字 山手線 大和 お巡りさん 迷子 名残 お手伝い 従兄弟 何時も 流石 美味しい'.split())
SUB = {'風邪': 'かぜ', 'お腹': 'おなか', '眼鏡': 'めがね', '今日': 'きょう', '明日': 'あした'}
NOTWHOLE = {'今夜は', '友達'}
@functools.lru_cache(None)
def cand(c):
    o = []
    for t in ('on', 'kun'):
        for r in T.get(c, {}).get(t, []):
            b = H(r).replace('-', '').replace('〜', '').replace('～', '')
            stem, _, ok = b.partition('.'); v = [(stem, 0)]
            if ok: v += [(stem + ok, 2), (stem + ok[:-1] + MASU.get(ok[-1], ''), 1)] + ([(stem + ok[:-1], 1)] if ok[-1] == 'る' else [])
            for s, cost in v:
                if not s: continue
                o.append((s, cost, t, r))
                for M in (DAK, HAN):
                    if s[0] in M: o.append((M[s[0]] + s[1:], cost + 1, t, r))
                if len(s) > 1 and s[-1] in 'くきちつ': 
                    o.append((s[:-1] + 'っ', cost + 1, t, r))
                    if s[0] in HAN: o.append((HAN[s[0]] + s[1:-1] + 'っ', cost + 2, t, r))
    return o
def align(w, k):
    w = re.sub('[〜～()（）・\\s]', '', w); k = H(re.sub('[〜～()（）・\\s]', '', k)); core = re.sub('(する|ます)$', '', w)
    if w not in NOTWHOLE and (w in WHOLE or core in WHOLE or f'{w}:{k}' in WHOLE): return None
    for a, b in SUB.items():
        if a in w and w != a:
            r = align(w.replace(a, b), k)
            if r is not None: return [(c, b, 'sp', b) for c in KJ.findall(a)] + r
    n = len(KJ.findall(w)); pref = 'on' if n > 1 and not re.search('[ぁ-ん]', w) else 'kun'
    w = re.sub('(.)々', r'\1\1', w)
    @functools.lru_cache(None)
    def go(i, j):
        if i == len(w): return (0, ()) if j == len(k) else None
        best = None; c = w[i]
        if not KJ.match(c):
            return go(i + 1, j + 1) if j < len(k) and H(c) == k[j] else None
        for s, cost, t, r in cand(c):
            if k.startswith(s, j):
                x = go(i + 1, j + len(s))
                if x:
                    q = (x[0] + cost + (0 if t == pref else .5), ((c, s, t, r),) + x[1])
                    if best is None or q[0] < best[0]: best = q
        return best
    x = go(0, 0)
    return list(x[1]) if x else None
