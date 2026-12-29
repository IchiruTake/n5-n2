# Japanese -> romaji.
# Same classes, functions and results as cutlet 0.5.2 (https://github.com/polm/cutlet, MIT licence).
# Two things make it faster: the code is compiled, and the dictionary fields of a word are only unpacked
# the first time it appears.

SUTEGANA = "ゃゅょぁぃぅぇぉ"
PUNCT = "'\".!?(),;:-"
ODORI = "々〃ゝゞヽゞ"

# MeCab character types; see char.def
CHAR_ALPHA = 5
CHAR_HIRAGANA = 6
CHAR_KATAKANA = 7

SYSTEMS = {
    "hepburn": HEPBURN,
    "kunrei": KUNREISHIKI,
    "nihon": NIHONSHIKI,
}


# --- what cutlet needs from the dictionary ---

@cython.final
@cython.freelist(64)
cdef class Info:
    cdef object pos1, pos2, pron
    cdef object lemma    # the part after "-", if the lemma has one
    cdef object foreign  # True: lemma is a foreign spelling (None or False: it is not)
    cdef object kana     # reading in hiragana


cdef Info make_info(feature):
    cdef Info info = Info.__new__(Info)
    info.pos1 = feature.pos1
    info.pos2 = feature.pos2
    info.pron = getattr(feature, 'pron', None)
    info.kana = getattr(feature, 'kana', None)
    if info.kana:
        info.kana = translate(info.kana, '', K2H)
    lemma = feature.lemma
    info.foreign = False
    if lemma and '-' in lemma:
        info.lemma = lemma.split('-', 1)[1]
        # NOTE: some words have 外国 instead of a foreign spelling. ジル
        # (Jill?) is an example. Unclear why this is the case.
        # There are other hyphenated lemmas, like 私-代名詞.
        info.foreign = True if info.lemma.isascii() else None
    return info


# feature_raw -> Info. Words of a text repeat a lot, and splitting the 26 fields is slow.
cdef dict seen = {}
cdef enum:
    SEEN_MAX = 50000


cdef Info known_info(word):
    cdef str raw = word.feature_raw
    info = seen.get(raw)
    if info is None:
        info = make_info(word.feature)
        if len(seen) >= SEEN_MAX:
            seen.clear()
        seen[raw] = info
    return <Info>info


def has_foreign_lemma(word):
    """Check if a word (node) has a foreign lemma.

    In UniDic, these lemmas don't get their own field, instead the lemma field
    is overloaded. There are also cases where the lemma field is overloaded
    with non-foreign-lemma information.
    """
    if "-" in word.surface:
        # TODO check if this is actually possible in vanilla unidic
        return False
    return make_info(word.feature).foreign


cdef inline foreign_lemma(str surface, Info info):
    return False if "-" in surface else info.foreign


def normalize_text(text):
    """Given text, normalize variations in Japanese.

    This specifically removes variations that are meaningless for romaji
    conversion using the following steps:

    - Unicode NFKC normalization
    - Full-width Latin to half-width
    - Half-width katakana to full-width
    """
    # perform unicode normalization
    text = unicodedata.normalize("NFKC", text)
    # convert all full-width alphanum to half-width, since it can go out as-is
    text = convert(text, option(True, True, False), False)
    # replace half-width katakana with full-width
    text = convert(text, option(False, False, True), True)
    return text


def load_exceptions():
    """Load list of exceptions from included data file."""
    cdir = pathlib.Path(__file__).parent.absolute()
    exceptions = {}
    with open(cdir / "exceptions.tsv", encoding="utf-8") as exceptions_file:
        for line in exceptions_file:
            line = line.strip()
            # allow comments and blanks
            if line[0] == "#" or not line:
                continue
            key, val = line.split("\t")
            exceptions[key] = val
    return exceptions


class Token:
    surface: str
    space: bool  # if a space should follow
    # whether this comes from a foreign lemma
    foreign: bool = False

    def __str__(self):
        sp = " " if self.space else ""
        return f"{self.surface}{sp}"


# Cython keeps the types as text; dataclass gets the real ones, like in the original
Token.__annotations__ = {"surface": str, "space": bool, "foreign": bool}
Token = dataclass(Token)


@cython.final
@cython.freelist(64)
cdef class Piece:
    """A Token while romaji is being made."""
    cdef object surface
    cdef bint space
    cdef object foreign


cdef inline Piece piece(surface, foreign=False):
    cdef Piece p = Piece.__new__(Piece)
    p.surface = surface
    p.space = False
    p.foreign = foreign
    return p


cdef tuple STEPS = ('romaji_tokens', 'romaji_word', 'map_kana', 'get_single_mapping')


cdef bint is_plain(cut):
    """False if a subclass or the instance has its own version of one of the steps."""
    cdef dict own
    if type(cut) is not Cutlet:
        return False
    own = cut.__dict__
    for step in STEPS:
        if step in own:
            return False
    return True


cdef list make_pieces(cut, words, capitalize, title, bint plain, bint known):
    """The work of romaji_tokens. known: the words come fresh from fugashi.Tagger."""
    cdef list out = []
    cdef list surfaces = [], infos = []
    cdef Py_ssize_t wi, count = len(words)
    cdef Piece po, tok
    cdef Info info, ni
    cdef str surface, ns
    cdef object word, nw, roma, foreign
    use_foreign = cut.use_foreign_spelling

    for wi in range(count):
        word = words[wi]
        surfaces.append(word.surface)
        infos.append(known_info(word) if known else make_info(word.feature))

    for wi in range(count):
        word = words[wi]
        surface = surfaces[wi]
        info = <Info>infos[wi]
        po = <Piece>out[wi - 1] if wi else None
        nw = ns = ni = None
        if wi < count - 1:
            nw = words[wi + 1]
            ns = surfaces[wi + 1]
            ni = <Info>infos[wi + 1]

        # handle possessive apostrophe as a special case
        if (
            surface == "'"
            and nw is not None
            and nw.char_type == CHAR_ALPHA
            and not nw.white_space
            and not word.white_space
        ):
            # remove preceeding space
            if po is not None:
                po.space = False
            out.append(piece(surface))
            continue

        # resolve split verbs / adjectives
        roma = word_romaji(cut, word, surface, info, True) if plain else cut.romaji_word(word)
        if roma and po is not None and po.surface and po.surface[-1] == "っ":
            po.surface = po.surface[:-1] + roma[0]
        if info.pos2 == "固有名詞":
            roma = roma.title()
        if (
            title
            and info.pos1 not in ("助詞", "助動詞", "接尾辞")
            and not (wi and (<Info>infos[wi - 1]).pos1 == "接頭辞")
        ):
            roma = roma.title()

        foreign = use_foreign and foreign_lemma(surface, info)
        tok = piece(roma, foreign)
        # handle punctuation with atypical spacing
        # (an empty romaji also counts as part of "([")
        if surface in "「『" or roma in "([":
            if po is not None:
                po.space = True
            out.append(tok)
            continue
        if roma == "/":
            out.append(tok)
            continue

        # preserve spaces between ascii tokens
        if nw is not None and surface.isascii() and ns.isascii():
            tok = piece(surface)
            tok.space = bool(nw.white_space)
            out.append(tok)
            continue

        out.append(tok)

        # no space sometimes
        # お酒 -> osake
        if info.pos1 == "接頭辞":
            continue
        if nw is not None:
            # 今日、 -> kyou, ; 図書館 -> toshokan
            if ni.pos1 in ("補助記号", "接尾辞"):
                continue
            # special case for half-width commas
            if ns == ",":
                continue
        # special case for prefixes
        if foreign and roma[-1] == "-":
            continue
        if nw is not None:
            # 思えば -> omoeba
            if ni.pos2 in "接続助詞":
                continue
            # 333 -> 333 ; this should probably be handled in mecab
            if surface.isdigit() and ns.isdigit():
                continue
            # そうでした -> sou deshita
            if info.pos1 in ("動詞", "助動詞", "形容詞") and ni.pos1 == "助動詞" and ns != "です":
                continue

        # if we get here, it does need a space
        tok.space = True

    # remove any leftover っ
    for tok in out:
        if "っ" in tok.surface:
            tok.surface = tok.surface.replace("っ", "")

    # capitalize the first letter
    if capitalize and out and (<Piece>out[0]).surface:
        tok = <Piece>out[0]
        tok.surface = tok.surface[0].capitalize() + tok.surface[1:]
    return out


cdef word_romaji(cut, word, str surface, Info info, bint plain):
    """The work of romaji_word. info can be None: then it is only looked up if it is needed."""
    if surface in cut.exceptions:
        return cut.exceptions[surface]

    if surface.isascii() or surface.isdigit():
        return surface

    # deal with exceptional non-ascii punctuation
    # may be better to have a more general strategy for this
    # see #70
    if surface in ("€", "¥"):
        return "" if cut.ensure_ascii else surface

    # deal with unks first
    if word.is_unk:
        # at this point is is presumably an unk
        # Check character type using the values defined in char.def.
        # This is constant across unidic versions so far but not guaranteed.
        if word.char_type in (CHAR_HIRAGANA, CHAR_KATAKANA):
            kana = translate(surface, '', K2H)
            return kana_romaji(cut, kana) if plain else cut.map_kana(kana)

        # At this point this is an unknown word and not kana. Could be
        # unknown kanji, could be hangul, cyrillic, something else.
        # By default ensure ascii by replacing with ?, but allow pass-through.
        return "?" * len(surface) if cut.ensure_ascii else surface

    if info is None:
        info = make_info(word.feature)
    if info.pos1 == "補助記号":
        # If it's punctuation we don't recognize, just discard it
        return cut.table.get(surface, "")
    if info.pos1 == "助詞":
        if info.pron == "ワ" and cut.use_wa:
            return "wa"
        if info.pron == "エ" and not cut.use_he:
            return "e"
        if info.pron == "オ" and not cut.use_wo:
            return "o"
    if cut.use_foreign_spelling and foreign_lemma(surface, info):
        # this is a foreign word with known spelling
        return info.lemma
    if info.kana:
        # for known words
        return kana_romaji(cut, info.kana) if plain else cut.map_kana(info.kana)
    word.feature.kana  # AttributeError if the dictionary has no readings
    # unclear when we would actually get here
    return surface


cdef object MISSING = object()


cdef kana_romaji(cut, str kana):
    """The work of map_kana for a string."""
    cdef Py_ssize_t ki, n = len(kana)
    cdef Py_UCS4 c, after
    cdef bint more
    cdef str kk
    cdef list out = []
    cdef dict table
    cdef object found, pair = None  # the romaji of this kana and the one before it, if they are a pair like きゃ
    if type(cut.table) is not dict:
        for ki in range(n):
            out.append(single_romaji(cut, cut.table, kana[ki - 1] if ki else None, kana[ki],
                                     kana[ki + 1] if ki < n - 1 else None, True))
        return "".join(out)
    table = cut.table
    for ki in range(n):
        c = kana[ki]
        more = ki < n - 1
        after = kana[ki + 1] if more else 0
        found = pair
        pair = table.get(kana[ki:ki + 2], MISSING) if more else MISSING
        if c not in u"々〃ゝゞヽ":  # these repeat the kana before them, see ODORI
            if ki and found is not MISSING:
                out.append(found)
                continue
            if pair is not MISSING:
                continue
            if c not in u"ゃゅょぁぃぅぇぉっんー" and after not in u"ゃゅょぁぃぅぇぉ":
                out.append(table[kana[ki]])
                continue
        kk = kana[ki]
        out.append(single_romaji(cut, table, kana[ki - 1] if ki else None, kk,
                                 kana[ki + 1] if more else None, False))
    return "".join(out)


cdef single_romaji(cut, table, pk, kk, nk, bint digraphs):
    """The work of get_single_mapping. digraphs: also look for pairs like きゃ."""
    # handle odoriji
    # NOTE: This is very rarely useful at present because odoriji are not
    # left in readings for dictionary words, and we can't follow kana
    # across word boundaries.
    if kk in ODORI:
        if kk in "ゝヽ":
            if pk:
                return pk
            else:
                return ""  # invalid but be nice
        if kk in "ゞヾ":  # repeat with voicing
            if not pk:
                return ""
            vv = add_dakuten(pk)
            if vv:
                return table[vv]
            else:
                return ""
        # remaining are 々 for kanji and 〃 for symbols, but we can't
        # infer their span reliably (or handle rendaku)
        return ""

    # handle digraphs
    if digraphs:
        if pk and (pk + kk) in table:
            return table[pk + kk]
        if nk and (kk + nk) in table:
            return ""

    if nk and nk in SUTEGANA:
        if kk == "っ":
            return ""  # never valid, just ignore
        return table[kk][:-1] + table[nk]
    if kk in SUTEGANA:
        return ""

    if kk == "ー":  # 長音符
        if pk and pk in table:
            return table[pk][-1]
        else:
            return "-"

    if kk == "っ":
        if nk:
            if cut.use_tch and nk == "ち":
                return "t"
            elif nk in "あいうえおっ":
                return "-"
            else:
                return table[nk][0]  # first character
        else:
            # seems like it should never happen, but 乗っ|た is two tokens
            # so leave this as is and pick it up at the word level
            return "っ"

    if kk == "ん":
        if nk and nk in "あいうえおやゆよ":
            return "n'"
        else:
            return "n"

    return table[kk]


class Cutlet:
    def __init__(
        self,
        system="hepburn",
        use_foreign_spelling=True,
        ensure_ascii=True,
        mecab_args="",
    ):
        """Create a Cutlet object, which holds configuration as well as
        tokenizer state.

        `system` is `hepburn` by default, and may also be `kunrei` or
        `nihon`. `nippon` is permitted as a synonym for `nihon`.

        If `use_foreign_spelling` is true, output will use the foreign spelling
        provided in a UniDic lemma when available. For example, "カツ" will
        become "cutlet" instead of "katsu".

        If `ensure_ascii` is true, any non-ASCII characters that can't be
        romanized will be replaced with `?`. If false, they will be passed
        through.

        Typical usage:

        ```python
        katsu = Cutlet()
        roma = katsu.romaji("カツカレーを食べた")
        # "Cutlet curry wo tabeta"
        ```
        """
        # allow 'nippon' for 'nihon'
        if system == "nippon":
            system = "nihon"
        self.system = system
        try:
            # make a copy so we can modify it
            self.table = dict(SYSTEMS[system])
        except KeyError:
            print("unknown system: {}".format(system))
            raise

        self.tagger = fugashi.Tagger(mecab_args)
        self.exceptions = load_exceptions()

        # these are too minor to be worth exposing as arguments
        self.use_tch = self.system in ("hepburn",)
        self.use_wa = self.system in ("hepburn", "kunrei")
        self.use_he = self.system in ("nihon",)
        self.use_wo = self.system in ("hepburn", "nihon")

        self.use_foreign_spelling = use_foreign_spelling
        self.ensure_ascii = ensure_ascii

    def add_exception(self, key, val):
        """Add an exception to the internal list.

        An exception overrides a whole token, for example to replace "Toukyou"
        with "Tokyo". Note that it must match the tokenizer output and be a
        single token to work. To replace longer phrases, you'll need to use a
        different strategy, like string replacement.
        """
        self.exceptions[key] = val

    def update_mapping(self, key, val):
        """Update mapping table for a single kana.

        This can be used to mix common systems, or to modify particular
        details. For example, you can use `update_mapping("ぢ", "di")` to
        differentiate ぢ and じ in Hepburn.

        Example usage:

        ```
        cut = Cutlet()
        cut.romaji("お茶漬け") # Ochazuke
        cut.update_mapping("づ", "du")
        cut.romaji("お茶漬け") # Ochaduke
        ```
        """
        self.table[key] = val

    def slug(self, text):
        """Generate a URL-friendly slug.

        After converting the input to romaji using `Cutlet.romaji` and making
        the result lower-case, any runs of non alpha-numeric characters are
        replaced with a single hyphen. Any leading or trailing hyphens are
        stripped.
        """
        roma = self.romaji(text).lower()
        slug = re.sub(r"[^a-z0-9]+", "-", roma).strip("-")
        return slug

    def romaji_tokens(self, words, capitalize=True, title=False):
        """Build a list of tokens from input nodes.

        If `capitalize` is true, then the first letter of the first token will be
        capitalized. This is typically the desired behavior if the input is a
        complete sentence.

        If `title` is true, then words will be capitalized as in a book title.
        This means most words will be capitalized, but some parts of speech
        (particles, endings) will not.

        If the text was not normalized before being tokenized, the output is
        undefined. For details of normalization, see `normalize_text`.

        The number of output tokens will equal the number of input nodes.
        """
        cdef Piece p
        cdef list out = []
        for p in make_pieces(self, words, capitalize, title, is_plain(self), False):
            out.append(Token(p.surface, p.space, p.foreign))
        return out

    def romaji(self, text, capitalize=True, title=False):
        """Build a complete string from input text.

        If `capitalize` is true, then the first letter of the text will be
        capitalized. This is typically the desired behavior if the input is a
        complete sentence.

        If `title` is true, then words will be capitalized as in a book title.
        This means most words will be capitalized, but some parts of speech
        (particles, endings) will not.
        """
        cdef Piece p
        cdef list parts
        if not text:
            return ""

        text = normalize_text(text)
        words = self.tagger(text)

        if not is_plain(self):
            return "".join([str(tok) for tok in self.romaji_tokens(words, capitalize, title)]).strip()
        parts = []
        for p in make_pieces(self, words, capitalize, title, True, type(self.tagger) is fugashi.Tagger):
            parts.append(p.surface)
            if p.space:
                parts.append(" ")
        return "".join(parts).strip()

    def romaji_word(self, word):
        """Return the romaji for a single word (node)."""
        return word_romaji(self, word, word.surface, None, is_plain(self))

    def map_kana(self, kana):
        """Given a list of kana, convert them to romaji.

        The exact romaji resulting from a kana sequence depend on the preceding
        or following kana, so this handles that conversion.
        """
        if type(kana) is str and is_plain(self):
            return kana_romaji(self, kana)
        out = ""
        for ki, char in enumerate(kana):
            nk = kana[ki + 1] if ki < len(kana) - 1 else None
            pk = kana[ki - 1] if ki > 0 else None
            out += self.get_single_mapping(pk, char, nk)
        return out

    def get_single_mapping(self, pk, kk, nk):
        """Given a single kana and its neighbors, return the mapped romaji."""
        return single_romaji(self, self.table, pk, kk, nk, True)
