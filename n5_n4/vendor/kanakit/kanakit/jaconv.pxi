# Hiragana <-> katakana, half width <-> full width, kana <-> letters.
# Same functions, parameters and results as jaconv 0.5.0 (https://github.com/ikegami-yukino/jaconv, MIT licence).
# The tables are in conv_table.py, the replacements in rules.py.

# --- one character to one or two characters ---

# Entry: low half = what to add to the character (0: it stays), high half = a second character, or 0.
cdef class Table:
    cdef uint32_t* map
    cdef readonly dict source

    def __cinit__(self, dict source):
        cdef int old, first, second
        self.source = source
        self.map = <uint32_t*>PyMem_Calloc(BMP, sizeof(uint32_t))
        if self.map is NULL:
            raise MemoryError()
        for old, new in source.items():
            assert 0 <= old < BMP and 1 <= len(new) <= 2
            first, second = ord(new[0]), ord(new[1]) if len(new) == 2 else 0
            self.map[old] = <uint32_t>((first - old) & 0xFFFF) | (<uint32_t>second << 16)

    def __dealloc__(self):
        PyMem_Free(self.map)


cdef Table H2K = Table(H2K_TABLE), H2HK = Table(H2HK_TABLE), K2H = Table(K2H_TABLE)
cdef Table NORMALIZE = Table({ord(old): new for old, new in _r.NORMALIZE})
cdef Table NORMAL = Table(SMALL_KANA2NORMAL_KANA)
cdef Table TO_LETTERS = Table(KANA2HEP), TO_KANA = Table(HEP2KANA)
# for each choice of (ascii, digit, kana)
cdef tuple H2Z = tuple(map(Table, ({}, H2Z_K, H2Z_D, H2Z_DK, H2Z_A, H2Z_AK, H2Z_AD, H2Z_ALL)))
cdef tuple Z2H = tuple(map(Table, ({}, Z2H_K, Z2H_D, Z2H_DK, Z2H_A, Z2H_AK, Z2H_AD, Z2H_ALL)))


cdef Py_ssize_t translate_loop(const char_in* s, Py_ssize_t n, uint32_t* out, const uint32_t* table, bint join,
                               const Py_UCS4* skip, Py_ssize_t skips) noexcept:
    """Write the result to out and return its length, or -1 if nothing changes."""
    cdef Py_ssize_t i, k, pos = 0
    cdef uint32_t c, e, prev = 0, changed = 0
    for i in range(n):
        c = s[i]
        e = 0
        if char_in is not uchar:
            if join and (c == TEN or c == TEN + 1) and HALF_KANA <= prev < TEN and joined[c - TEN][prev - HALF_KANA]:
                out[pos - 1] = joined[c - TEN][prev - HALF_KANA]
                changed = 1
                prev = 0
                continue
            prev = c
        if char_in is uint32_t:
            if c < BMP:
                e = table[c]
        else:
            e = table[c]
        if e and skips:
            for k in range(skips):
                if <uint32_t>skip[k] == c:
                    e = 0
                    break
        changed |= e
        out[pos] = c + e if not e else (c + e) & 0xFFFF
        out[pos + 1] = e >> 16  # the next character overwrites it if there is no second one
        pos += 1 + (e >> 16 != 0)
    return pos if changed else -1


cdef translate(text, ignore, Table table, bint join=False):
    cdef Py_ssize_t n, pos, skips = 0
    cdef int kind
    cdef uint32_t small[128]  # short texts need no extra memory
    cdef uint32_t* out = small
    cdef Py_UCS4* skip = NULL
    if not isinstance(text, str):
        if join or table is NORMALIZE:
            text.replace('〜', 'ー')  # the same errors as in jaconv
        return text.translate(table.source)
    if ignore:
        codes = list(map(ord, ignore))
        left = set(table.source)
        for code in codes:
            left.remove(code)  # KeyError like in jaconv: not in the table, or named twice
        skip = <Py_UCS4*>PyMem_Malloc(len(codes) * sizeof(Py_UCS4))
        if skip is NULL:
            raise MemoryError()
        for code in codes:
            skip[skips] = code
            skips += 1
    n = PyUnicode_GET_LENGTH(text)
    kind = PyUnicode_KIND(text)
    try:
        if 2 * n + 1 > 128:
            out = <uint32_t*>PyMem_Malloc((2 * n + 1) * sizeof(uint32_t))
            if out is NULL:
                raise MemoryError()
        if kind == PyUnicode_1BYTE_KIND:
            pos = translate_loop(<const uchar*>PyUnicode_DATA(text), n, out, table.map, join, skip, skips)
        elif kind == PyUnicode_2BYTE_KIND:
            pos = translate_loop(<const uint16_t*>PyUnicode_DATA(text), n, out, table.map, join, skip, skips)
        else:
            pos = translate_loop(<const uint32_t*>PyUnicode_DATA(text), n, out, table.map, join, skip, skips)
        if pos < 0:
            return text if type(text) is str else str.__str__(text)
        return PyUnicode_FromKindAndData(PyUnicode_4BYTE_KIND, out, pos)
    finally:
        PyMem_Free(skip)
        if out is not small:
            PyMem_Free(out)


# --- lists of replacements ---

cdef struct Rule:
    Py_UCS4 old[4]
    Py_UCS4 new[8]
    int old_len
    int new_len


cdef inline int slot(Py_UCS4 c) noexcept nogil:
    return (<uint32_t>c + (<uint32_t>c >> 5)) & 0xFF


cdef class Rules:
    """Like text.replace(old, new) for each rule in turn, but rules whose characters do not occur cost almost nothing."""
    cdef Rule* rules
    cdef int count

    def __cinit__(self, rules):
        cdef Rule* rule
        self.rules = <Rule*>PyMem_Calloc(len(rules), sizeof(Rule))
        if self.rules is NULL:
            raise MemoryError()
        for old, new in rules:
            assert 1 <= len(old) <= 4 and 1 <= len(new) <= 8
            rule = &self.rules[self.count]
            rule.old_len, rule.new_len = <int>len(old), <int>len(new)
            for i, c in enumerate(old):
                rule.old[<int>i] = ord(c)
            for i, c in enumerate(new):
                rule.new[<int>i] = ord(c)
            self.count += 1

    def __dealloc__(self):
        PyMem_Free(self.rules)


cdef class Buffer:
    """A text that the rules change in place. Two buffers: a rule copies from one to the other."""
    cdef Py_UCS4* text
    cdef Py_UCS4* other
    cdef Py_ssize_t length, text_size, other_size

    def __cinit__(self, str text):
        self.length = PyUnicode_GET_LENGTH(text)
        self.text_size = self.length + 1
        self.text = <Py_UCS4*>PyMem_Malloc(self.text_size * sizeof(Py_UCS4))
        if self.text is NULL:
            raise MemoryError()
        PyUnicode_AsUCS4(text, self.text, self.text_size, 1)

    def __dealloc__(self):
        PyMem_Free(self.text)
        PyMem_Free(self.other)

    cdef int reserve(self, Py_ssize_t size) except -1:
        """Make room for size characters in the other buffer."""
        cdef Py_UCS4* new
        if size > self.other_size:
            new = <Py_UCS4*>PyMem_Realloc(self.other, size * sizeof(Py_UCS4))
            if new is NULL:
                raise MemoryError()
            self.other, self.other_size = new, size
        return 0

    cdef void swap(self, Py_ssize_t length) noexcept:
        self.text, self.other = self.other, self.text
        self.text_size, self.other_size = self.other_size, self.text_size
        self.length = length

    cdef int apply(self, Rules rules) except -1:
        cdef uchar seen[256]  # characters that can occur in the text (by slot)
        cdef Py_ssize_t i, pos, n
        cdef const Rule* rule
        cdef int r, k
        cdef bint possible
        memset(seen, 0, sizeof(seen))
        for i in range(self.length):
            seen[slot(self.text[i])] = 1
        for r in range(rules.count):
            rule = &rules.rules[r]
            possible = seen[slot(rule.old[0])]
            for k in range(1, rule.old_len):
                possible &= seen[slot(rule.old[k])]
            if not possible:
                continue
            i = find(self.text, self.length, 0, rule)
            if i < 0:
                continue
            for k in range(rule.new_len):
                seen[slot(rule.new[k])] = 1
            n = self.length
            self.reserve(n + (n // rule.old_len + 1) * rule.new_len)
            pos = replace(self.text, n, i, rule, self.other)
            self.swap(pos)
        return 0

    cdef str get(self):
        return PyUnicode_FromKindAndData(PyUnicode_4BYTE_KIND, self.text, self.length)


cdef inline bint match(const Py_UCS4* s, const Rule* rule) noexcept nogil:
    cdef int k
    for k in range(1, rule.old_len):
        if s[k] != rule.old[k]:
            return False
    return True


cdef Py_ssize_t find(const Py_UCS4* s, Py_ssize_t n, Py_ssize_t i, const Rule* rule) noexcept nogil:
    cdef Py_UCS4 first = rule.old[0]
    while i <= n - rule.old_len:
        if s[i] == first and match(s + i, rule):
            return i
        i += 1
    return -1


cdef Py_ssize_t replace(const Py_UCS4* s, Py_ssize_t n, Py_ssize_t found, const Rule* rule, Py_UCS4* out) noexcept nogil:
    cdef Py_ssize_t i = 0, pos = 0
    cdef int k
    while i < n:
        if i == found:
            for k in range(rule.new_len):
                out[pos + k] = rule.new[k]
            pos += rule.new_len
            i += rule.old_len
            found = find(s, n, i, rule)
        else:
            out[pos] = s[i]
            pos += 1
            i += 1
    return pos


cdef Rules KANA2ALPHABET = Rules(_r.KANA2ALPHABET), ALPHABET2KANA = Rules(_r.ALPHABET2KANA)
cdef Rules HIRAGANA2JULIUS = Rules(_r.HIRAGANA2JULIUS), JULIUS_LONG = Rules(_r.JULIUS_LONG)


# --- public functions ---

def hira2kata(text, ignore=''):
    """Convert Hiragana to full-width Katakana, except the characters in `ignore`: ともえまみ -> トモエマミ"""
    return translate(text, ignore, H2K)


def hira2hkata(text, ignore=''):
    """Convert Hiragana to half-width Katakana, except the characters in `ignore`: ともえまみ -> ﾄﾓｴﾏﾐ"""
    return translate(text, ignore, H2HK)


def kata2hira(text, ignore=''):
    """Convert full-width Katakana to Hiragana, except the characters in `ignore`: マミサン -> まみさん"""
    return translate(text, ignore, K2H)


def enlargesmallkana(text, ignore=''):
    """Deprecated: use `enlarge_smallkana`."""
    warnings.warn('`enlargesmallkana` is deprecated and will be removed in future versions. '
                  'Use `enlarge_smallkana` instead.', UserWarning)
    return enlarge_smallkana(text, ignore)


def enlarge_smallkana(text, ignore=''):
    """Convert small Kana to normal Kana, except the characters in `ignore`: キュゥべえ -> キユウべえ"""
    return translate(text, ignore, NORMAL)


def h2z(text, ignore='', kana=True, ascii=False, digit=False):
    """Convert half-width to full-width characters, except those in `ignore`: ﾃｨﾛ･ﾌｨﾅｰﾚ -> ティロ・フィナーレ

    `kana`, `ascii` and `digit` choose what is converted.
    """
    cdef int opt = option(ascii, digit, kana)
    return translate(text, ignore, <Table>H2Z[opt], opt & 1)


def z2h(text, ignore='', kana=True, ascii=False, digit=False):
    """Convert full-width to half-width characters, except those in `ignore`: ティロ・フィナーレ -> ﾃｨﾛ･ﾌｨﾅｰﾚ

    `kana`, `ascii` and `digit` choose what is converted.
    """
    return translate(text, ignore, <Table>Z2H[option(ascii, digit, kana)])


def hankaku2zenkaku(text, ignore='', kana=True, ascii=False, digit=False):
    """The same as `h2z`."""
    return h2z(text, ignore, kana, ascii, digit)


def han2zen(text, ignore='', kana=True, ascii=False, digit=False):
    """The same as `h2z`."""
    return h2z(text, ignore, kana, ascii, digit)


def zenkaku2hankaku(text, ignore='', kana=True, ascii=False, digit=False):
    """The same as `z2h`."""
    return z2h(text, ignore, kana, ascii, digit)


def zen2han(text, ignore='', kana=True, ascii=False, digit=False):
    """The same as `z2h`."""
    return z2h(text, ignore, kana, ascii, digit)


def normalize(text, mode='NFKC'):
    """Normalise text for search and databases: Unicode normalisation (NFKC by default), and many
    dashes and tildes become ー: ティロ･フィナ〜レ -> ティロ・フィナーレ
    """
    return unicodedata.normalize(mode, translate(text, '', NORMALIZE))


def kana2alphabet(text):
    """Convert Hiragana to letters as typed on a keyboard: まみさん -> mamisan"""
    cdef Buffer buf
    cdef Py_ssize_t i, k, n, pos = 0
    cdef Py_UCS4* s
    cdef Py_UCS4* out
    if not isinstance(text, str):
        text.replace('きゃ', 'kya')  # the same error as in jaconv
        raise TypeError('text must be str')
    buf = Buffer(str.__str__(text))
    buf.apply(KANA2ALPHABET)
    n = buf.length
    buf.reserve(4 * n + 1)
    s, out = buf.text, buf.other
    for i in range(n):
        s[i] = kana2hep(s[i])
    for i in range(n):
        if s[i] != u'っ':
            out[pos] = s[i]
            pos += 1
        elif i == n - 1 or i == 0 or s[i + 1] == u'っ':
            for k in range(4):
                out[pos + k] = 'xtsu'[k]
            pos += 4
        else:
            out[pos] = s[i + 1]  # っ doubles the next letter
            pos += 1
    buf.swap(pos)
    return buf.get()


cdef inline Py_UCS4 kana2hep(Py_UCS4 c) noexcept:
    return <Py_UCS4>((<uint32_t>c + TO_LETTERS.map[<uint32_t>c]) & 0xFFFF) if <uint32_t>c < BMP else c


cdef inline Py_UCS4 hep2kana(Py_UCS4 c) noexcept:
    return <Py_UCS4>((<uint32_t>c + TO_KANA.map[<uint32_t>c]) & 0xFFFF) if <uint32_t>c < BMP else c


def kata2alphabet(text):
    """Convert Katakana to letters as typed on a keyboard: マミサン -> mamisan"""
    return kana2alphabet(kata2hira(text))


def alphabet2kana(text):
    """Convert letters as typed on a keyboard to Hiragana: mamisan -> まみさん"""
    cdef Buffer buf
    cdef Py_ssize_t i
    cdef Py_UCS4 c
    text = text.lower()
    if text.endswith('h') and len(text) >= 2:  # a final h is a long vowel: Itoh -> いとう
        text = text[:len(text) - 1] + 'う'
    if not isinstance(text, str):
        text.replace('tch', 'っch')  # the same error as in jaconv
        raise TypeError('text must be str')
    buf = Buffer(str.__str__(text))
    buf.apply(ALPHABET2KANA)
    for i in range(buf.length):
        c = hep2kana(buf.text[i])
        if u'a' <= c <= u'z' and c not in u'aeiou':  # a consonant that is left
            c = u'っ'
        buf.text[i] = c
    return buf.get()


def alphabet2kata(text):
    """Convert letters as typed on a keyboard to Katakana: mamisan -> マミサン"""
    return hira2kata(alphabet2kana(text))


def hiragana2julius(text):
    """Convert Hiragana to the sounds of Julius: てんきすごくいいいいいい -> t e N k i s u g o k u i:"""
    cdef Buffer buf
    cdef Py_ssize_t i = 0, n, pos = 0
    cdef Py_UCS4* s
    cdef Py_UCS4* out
    if not isinstance(text, str):
        text.replace('う゛ぁ', ' b a')  # the same error as in jaconv
        raise TypeError('text must be str')
    buf = Buffer(str.__str__(text))
    buf.apply(HIRAGANA2JULIUS)
    # long vowels: " a a a" -> " a:"
    n = buf.length
    buf.reserve(n + 1)
    s, out = buf.text, buf.other
    while i < n:
        out[pos] = s[i]
        pos += 1
        if i + 3 < n and s[i] == u' ' and s[i + 1] in u'aiueo' and s[i + 2] == u' ' and s[i + 3] == s[i + 1]:
            out[pos] = s[i + 1]
            out[pos + 1] = u':'
            pos += 2
            i += 4
            while i + 1 < n and s[i] == u' ' and s[i + 1] == out[pos - 2]:
                i += 2
        else:
            i += 1
    buf.swap(pos)
    buf.apply(JULIUS_LONG)
    return buf.get().strip().replace(':+', ':')
