"""Romaji that follows the guide's own furigana (same readings as the ruby), Hepburn without macrons."""
import re, html, sys
try: import jp as B        # Vocabulary book
except ImportError: import build as B   # Grammar book
from kanakit import Cutlet

_k = Cutlet()
_RUBY = re.compile(r'<ruby>(.*?)<rp>\(</rp><rt>(.*?)</rt><rp>\)</rp></ruby>|<span class="ws"> </span>|([^<]+)')
PUNCT = {'。': '.', '、': ',', '？': '?', '！': '!', '「': '"', '」': '"', '『': '"', '』': '"', '（': '(', '）': ')',
         '〜': '~', '…': '...', '・': '/', '：': ':', '　': ' ', '／': '/', '→': '→', '×': '×', '○': '○', '[': '[', ']': ']', '+': '+', '【': '[', '】': ']', '(': '(', ')': ')', ':': ':', '—': '—', '-': '-'}
SUFFIX_HYPHEN = {'さん', 'さま', '様', 'ちゃん', 'くん', '君'}
SEPARATE_AUX = {'です', 'でし', 'でしょ', 'でしょう', 'だ', 'だっ', 'だろ', 'だろう', 'じゃ', 'では', 'らしい', 'みたい', 'よう', 'そう', 'な', 'に'}
ATTACH_CONJ = {'て', 'で', 'ば', 'たり', 'だり', 'ちゃ', 'じゃ', 'ちゃう', 'じゃう', 'ながら'}
APART = {'ごろ', '頃', '過ぎ', 'すぎ', 'まえ', '前', '間際', '以上', '以下', '以内'}        # sanji goro, gofun sugi
COMPOUND = {'過ぎる', '遅れる', '始める', '終わる', '出す', '続ける', '直す', '合う', '難い', '易い'}   # tabesugiru, furidasu, yomiowaru
MACHINE = {'機', '局', '式', '駅員', '屋', '所', '室', '線', '館', '園'}

def kana2romaji(k):
    if not k:
        return ''
    k = B.kata2hira(k)
    out = ''
    for part in re.findall('[\u3041-\u309fー]+|[^\u3041-\u309fー]+', k):
        if re.match('[\u3041-\u309fー]', part):
            try:
                out += _k.map_kana(part)
            except Exception:
                out += part
        else:
            out += PUNCT.get(part, part) if len(part) == 1 else ''.join(PUNCT.get(c, c) for c in part)
    return out.replace('wo', 'o') if k == 'を' else out

def reading_romaji(text):
    """Romaji for a cell that is a kana reading: each space-separated chunk is one word."""
    chunks = [c for c in re.split(r'[\s\u2063]+', text.strip()) if c]
    out = []
    for c in chunks:
        r = ''
        for part in re.split(r'([/／(),、])', c):
            if not part: continue
            if part in '/／': r += '/ '
            elif re.fullmatch('[\u3041-\u30ffー]+', part): r += kana2romaji(part)
            else: r += part
        out.append(r)
    out = ' '.join(out).replace('/  ', '/ ')
    out = re.sub(r"n'(?=[^aiueoy])", 'n', out)
    return out[:1].upper() + out[1:]

def segments(text):
    out = []
    for m in _RUBY.finditer(B.process_text(text)):
        if m.group(1) is not None:
            out.append((html.unescape(m.group(1)), m.group(2)))
        elif m.group(3) is not None:
            for ch in html.unescape(m.group(3)):
                out.append((ch, None))
        else: out.append((' ', None))        # a space between word groups
    return out

FIX = [('kere ba', 'kereba'), ('(yo) u', '(yo)u'), ('(ra) reru', '(ra)reru'), ('ka kou', 'kakou'), ('nihon go', 'nihongo'), ('Nihon go', 'Nihongo'), ('Oyo gu', 'Oyogu')]
# whole words that the analyser cuts in two (or glues together)
WORDS = [(r'\bDe mo, ', 'Demo, '), (r'\bDa kara\b', 'Dakara'), (r'\bda kara, ', 'dakara, '), (r'\bSore kara, ', 'Sorekara, '), (r'\bsore kara, ', 'sorekara, '), (r'\bSore de, ', 'Sorede, '),
         (r'\b([Ss])ore to mo\b', r'\1oretomo'), (r'\b([Ii])tsu (mo|ka)\b', r'\1tsu\2'), (r'\b([Kk])a mo (?=shire)', r'\1amo '), (r'\b([Dd])ou shite\b(?! i(?:masu|ru))', r'\1oushite'), (r'\b([Oo])kage-sama', r'\1kagesama'),
         (r'(?<=[a-z]{2})(?<!ayou)nara(?=,|$)', ' nara'), (r'\b([Yy]asumi|[Hh]aru|[Yy]asui)rashii', r'\1 rashii'), (r'^Fukuro hairimasu', 'Fukuro wa irimasu'), (r'Ie ie\b', 'Ieie'), (r'[Mm]oshi ka shitara', 'Moshikashitara'), (r'Nakaっ', 'Naka~'), (r'Sa n juっ Pun', 'Sanjuppun'), (r"Firipi no go", 'Firipinogo'), (r'Supein go', 'Supeingo'),
         (r'jogu Jakaruta', 'Jogujakaruta'), (r'[Oo]nosobo', 'Wonosobo'), (r'V-Runa', 'V-ru na'), (r'(?<=[a-z])(?<!\W)nakunari', 'naku nari'), (r'^Ma de$', 'Made'), (r"n ' t\b", "n't"), (r'" might "', '"might"'), (r'[Hh]a iri', 'wa iri')]
WORDS += [(r'\b([Hh]eisei|[Ss]houwa|[Rr]eiwa)(?=[a-z])', lambda m: m[1].capitalize() + ' '), (r'\b(heisei|shouwa|reiwa)\b', lambda m: m[1].capitalize()), (r'(nanado)(gobu)', r'\1 \2'), (r'\bcD\b', 'CD'), (r'ji ?goro\b', 'ji goro'), (r'\b([Ii])tsugoro\b', r'\1tsu goro'), (r'\bhade sug', 'hadesug'), (r'angae saseru', 'angaesaseru'), (r'/ de mo, sore de,', '/ demo, sorede,'), (r'^([+＋]) ([A-Z])', lambda m: m[1] + ' ' + m[2].lower()),
          (r'([.?!] \()([a-z])', lambda m: m[1] + m[2].upper()), (r'^"~" Wa', '"~" wa'), (r'"bo go"', '"bogo"'), (r'^Te (?=morae|itada|kure|kudasa|mora|age)', '~te '), (r'chi nichijuu', 'chinichijuu'), (r'^\.\.\. ?Desu', '...desu'), (r'V-nai de\b', 'V-naide'), (r'\b([Tt])o ka\b(?! mo)', r'\1oka'), (r'\b([Dd])a tte\b', r'\1atte'), (r'\b([Mm])ou(sukoshi|hitotsu|ichido)\b', r'\1ou \2'), (r'\b([Ii])chinichijuuame\b', r'\1chinichijuu ame'), (r'\b([Tt])okidokiie\b', r'\1okidoki ie'),
          (r'\b[Ss]ee ?shiba\b', 'Seeshiba'), (r'\b[Ss]ugishita\b', 'Sugishita'), (r'\b[Mm]arui ?chi depaato', 'Maruichi depaato'), (r'\b[Ss]akura kouen', 'Sakura kouen'), (r'\b[Tt]ai (?=fesutibaru|kara|ryouri)', 'Tai '), (r'\b[Hh]ikari hooru', 'Hikari hooru'),
          (r'\b[Ss]hin ?minato ?eki', 'Shinminato eki'), (r'\b[Mm]ifune ?toshirou', 'Mifune Toshirou'), (r'\b[Rr]eba ran\b', 'Rebaran'), (r'\bton (?=desu|to )', 'Ton '), (r'([A-Za-z]{2}ku) (nai|nakatta|nakute|nakereba)\b', r'\1\2')]
# forms that do not exist (wrong examples) cannot be read by the analyser
WRONG = {'帰ます': 'Kaemasu', '雨ても行きます': 'Ame te mo ikimasu', '寒いでも行きます': 'Samui de mo ikimasu', '静かで話してください': 'Shizuka de hanashite kudasai', '静かかったです': 'Shizukakatta desu', 'きれくないです': 'Kirekunai desu', '安いくて': 'Yasuikute', '帰ない': 'Kaenai', '帰て': 'Kaete', '見らない': 'Miranai', '見って': 'Mitte',
         '買あない': 'Kaanai', '食べって': 'Tabette', '行いて': 'Iite', '食べないてください': 'Tabenaite kudasai', '行くてもいいですか': 'Ikute mo ii desu ka', '行ったいです': 'Ittai desu',
         '食べるたことがある': 'Taberuta koto ga aru', '雨ても': 'Ame temo', '寒いでも': 'Samui demo', '泳ぐが好きです': 'Oyogu ga suki desu', '起きって': 'Okitte', '休みんです': 'Yasumi n desu', '学生だでしょう': 'Gakusei da deshou', '学生かったです': 'Gakuseikatta desu'}
def tidy(s):
    """one spacing rule for the whole book: ' → ', ' / ', 'V-ru', '~kute', ', '"""
    s = re.sub(r'\s*→\s*', ' → ', s)
    s = re.sub(r'\b([VNS]) (?=\d)', r'\1', s); s = re.sub(r'\b([VNS]\d) ?- ?', r'\1-', s)
    s = re.sub(r'\s*/\s*', ' / ', s)
    s = re.sub(r'(?<=[A-Za-z])\s*-\s+(?=[A-Za-z(~])', '-', s)          # V- ru -> V-ru
    s = re.sub(r'(?<=[ (/]) ?([VNA])\s+-(?=[a-z])', r'\1-', s)
    s = re.sub(r'~\s+(?=[a-z])', '~', s)
    s = re.sub(r'(?<=[a-z,.])~', ' ~', s)
    s = re.sub(r',(?=[^\s\d"\')])', ', ', s)
    s = re.sub(r'\+\s*(?=\S)', '+ ', s)
    for a, b in FIX: s = s.replace(a, b)
    return re.sub(r' {2,}', ' ', s).strip()

# ---- compound words: one spelling everywhere (sentences and word tables)
TWO = ['otoko no ko', 'onna no ko', 'anshou bangou', 'denwa bangou', 'tenki yohou', 'denshi renji', 'aisu koohii', 'aisu kuriimu', 'kakko ii', 'dekiru dake', 'sono ato', 'booru pen', 'hoomu peeji', 'petto botoru', 'kurejitto kaado', 'gasorin sutando', 'shiito beruto', 'kokusai kouryuu', 'jiko shoukai', 'moeru gomi', 'oudan hodou', 'mou sugu', 'mou ichido', 'mou sukoshi', 'dou iu', 'dou yatte', 'dono gurai', 'neru mae', 'kimochi ii', 'kimochi yokatta', 'motte iku', 'motte kuru', 'tsurete iku', 'tsurete kuru', 'nani mo', 'nani ka', 'dare ka', 'doko ka', 'chokoreeto keeki', 'chiizu keeki', 'supiichi kontesuto', 'toiretto peepaa', 'sono ta', 'kono goro']
ONE = [(r'\b([Mm])iso shiru\b', r'\1isoshiru'), (r'\b([Hh])antai gawa\b', r'\1antaigawa'), (r'\b([Ss])hi yakusho\b', r'\1hiyakusho'), (r'\b([TtNn])(abe|omi) houdai\b', r'\1\2houdai'), (r'\b([Mm])ottai nai\b', r'\1ottainai'),
       (r'\b([Nn])an toka\b', r'\1antoka'), (r'\b([Ee])e to\b(?=,)', r'\1eto'), (r'\b([Cc]huugoku|[Bb]etonamu|[Ii]ndoneshia|[Mm]yanmaa|[Nn]epaaru|[Hh]indii|[Tt]ai) go\b', lambda m: m[1].capitalize() + 'go'), (r'\b([Ss])annen kan\b', r'\1annenkan'),
       (r'\b([Nn])aku shita\b', r'\1akushita'), (r'\b([Ss])uru to,', r'\1uruto,'), (r', sore kara\b', ', sorekara'), (r"(?<=[a-z]ji)han\b", ' han')]
TWO_RE = [(re.compile(r'\b(' + x[0].upper() + '|' + x[0] + ')' + x[1:].replace(' ', '') + r'\b'), x) for x in TWO]
def compounds(s):
    for a, b in ONE: s = re.sub(a, b, s)
    for a, x in TWO_RE: s = a.sub(lambda m: m[1] + x[1:], s)
    return s

def romaji(text, segs=None):
    """Romaji for one Japanese sentence or phrase (markup already stripped)."""
    text = re.sub(r'\{\{[^}]*\}\}', '', text)
    text = re.sub(r'\*\*|\*', '', text)
    w = WRONG.get(re.sub(r'《[^》]*》|[\s\u2063]', '', text))
    if w: return w
    segs = segs or segments(text)
    # flat string with per-char reading info
    chars, read_at, borders = '', {}, set()
    for k, (t, r) in enumerate(segs):
        if t == ' ':
            nxt = segs[k + 1][0] if k + 1 < len(segs) else ''
            if chars: borders.add(len(chars))
            if chars and re.match('[A-Za-z0-9\\]]', chars[-1]) and re.match('[A-Za-z0-9\\[+]', nxt or ''):
                chars += ' '
            continue
        if r:
            read_at[len(chars)] = (len(t), r)
        chars += t
    if not chars.strip():
        return ''
    words, prev_attachable, prev_pos, prev_s, prev_num, prev_f = [], False, '', '', False, None   # each word: list of ('k', kana) / ('r', raw)
    toks = []
    for w in B.tagger(''.join((' ' if n in borders else '') + c for n, c in enumerate(chars))):
        toks.append(w)
    pos, skip_until = 0, 0
    for w in toks:
        s = w.surface
        a = chars.find(s, pos)
        if a < 0:
            continue
        pos = a + len(s)
        kana, j = '', a
        while j < a + len(s):
            if j in borders and j > a and j >= skip_until: kana += ' '
            if j < skip_until:
                j += 1; continue
            if j in read_at:
                ln, r = read_at[j]
                kana += r; skip_until = j + ln; j += 1; continue
            kana += s[j - a]; j += 1
        p1, p2 = w.feature.pos1, w.feature.pos2
        if all(c in PUNCT for c in s):
            for c in s:
                if c in '「『（[【(':
                    words.append([('r', PUNCT[c])]); prev_attachable = True
                elif c in '+—':
                    words.append([('r', c)]); prev_attachable = False
                elif words:
                    words[-1].append(('r', PUNCT[c])); prev_attachable = False
                elif c in '〜…':
                    words.append([('r', PUNCT[c])]); prev_attachable = True
            continue
        if not kana:
            continue
        if re.fullmatch(r'[A-Za-z0-9.,\-+/=]+', kana):
            if prev_attachable and words:
                words[-1].append(('r', kana)); prev_attachable = False; continue
            if words and words[-1] and words[-1][-1][0] == 'r' and re.search(r'[0-9\-]$', words[-1][-1][1]) and kana[0].isdigit():
                words[-1].append(('r', kana))
            else:
                words.append([('r', kana)])
            prev_attachable = False
            continue
        if p1 == '助詞' and s in ('は', 'へ', 'を') and kana == s:
            part = ('r', {'は': 'wa', 'へ': 'e', 'を': 'o'}[s])
        else:
            part = ('k', kana)
        attach = False
        if words and a not in borders:
            if prev_attachable:
                attach = True
            elif p1 == '助動詞' and s in ('で', 'なら') and prev_pos != '動詞' and prev_s not in ('の', 'ん'):
                attach = False
            elif p1 == '助動詞' and (s not in SEPARATE_AUX or (s in ('だ', 'だっ', 'だろ') and prev_pos == '動詞')):
                attach = True
            elif p1 == '助詞' and p2 == '接続助詞' and s in ATTACH_CONJ:
                attach = True
            elif prev_num and (p2 == '数詞' or p2 == '接尾辞' or p1 == '接尾辞' or w.feature.pos3 == '助数詞可能') and s not in APART:
                attach = True                                            # sanji, gofun, yonsengohyakuen
            elif p1 == '助詞' and s in ('たり', 'だり') and prev_pos in ('動詞', '助動詞', '形容詞', '接尾辞'):
                attach = True
            elif p2 == '助動詞語幹' and (w.feature.lemma or '').startswith('そう-様') and prev_pos in ('動詞', '形容詞', '助動詞', '形状詞'):
                attach = True                                            # oishisou (looks), but: oishii sou (I hear)
            elif p1 == '動詞' and w.feature.lemma in COMPOUND and (prev_pos == '動詞' and str(getattr(prev_f, 'cForm', '')).startswith('連用形') or w.feature.lemma == '過ぎる' and (prev_pos == '形状詞' or prev_pos == '形容詞' and str(getattr(prev_f, 'cForm', '')).startswith('語幹'))):
                attach = True
            elif p1 == '名詞' and prev_pos == '名詞' and s in MACHINE and prev_s != '新港' and getattr(prev_f, 'pos2', '') != '固有名詞':
                attach = True                                            # soujiki, yuubinkyoku, kekkonshiki
            elif p1 == '接尾辞' and s not in APART:
                attach = True
                if s in SUFFIX_HYPHEN:
                    words[-1].append(('r', '-'))
        if p2 == '固有名詞' and w.feature.pos3 in ('人名', '地名') and part[0] == 'k' and not attach and (len(s) > 1): part = ('N', kana)
        if attach:
            words[-1].append(part)
        else:
            words.append([part])
        prev_attachable = (p1 == '接頭辞')
        prev_pos = p1; prev_s = s; prev_f = w.feature
        prev_num = p2 == '数詞' and skip_until <= a + len(s)      # 6時《ろくじ》 | 50分: a new number starts a new word
    def conv(word):
        out, buf = '', ''
        for kind, v in word:
            if kind == 'k':
                buf += v
            else:
                if buf: out += kana2romaji(buf); buf = ''
                out += kana2romaji(v).capitalize() if kind == 'N' else v
        if buf: out += kana2romaji(buf)
        return out
    out = tidy(' '.join(conv(w) for w in words))
    out = re.sub(r'\s+([.,?!)])', r'\1', out)
    out = re.sub(r"n'(?=[^aiueoy])", 'n', out)
    out = out.strip()
    out = re.sub(r'([.?!:—]"?\)?\s+)([a-z])', lambda m: m.group(1) + m.group(2).upper(), out)
    out = re.sub(r'\s+([.,?!)])', r'\1', out.replace('....', '...'))
    m = re.search('[a-z]', out)
    if m and not re.search('[A-Za-z]', out[:m.start()]):
        out = out[:m.start()] + out[m.start()].upper() + out[m.start() + 1:]
    out = (re.sub(r'\bnihon\b(?! ·)', 'Nihon', out) if '日本' in chars else out).replace('Ke Mara', 'Kemara').replace('Firipi nogo', 'Firipinogo')
    for a, b in WORDS: out = re.sub(a, b, out)
    out = compounds(out)
    out = re.sub(r'^~([A-Z])', lambda m: '~' + m[1].lower(), out)
    return out

if __name__ == '__main__':
    for s in sys.argv[1:]:
        print(romaji(s))
