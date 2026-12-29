# Full width (zenkaku) <-> half width (hankaku).
# Same functions, parameters and results as mojimoji 0.0.13 (https://github.com/studio-ousia/mojimoji, Apache License 2.0).

ctypedef fused char_out:
    uint16_t
    uint32_t

_ASCII = (''.join(map(chr, range(0xFF41, 0xFF5B))) + ''.join(map(chr, range(0xFF21, 0xFF3B)))
             + '！”＃＄％＆’（）＊＋，－．／：；＜＝＞？＠［￥］＾＿‘｛｜｝～　＼',
             'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
             '!"#$%&\'()*+,-./:;<=>?@[¥]^_`{|}~ \\')
_DIGIT = '０１２３４５６７８９', '0123456789'
_KANA = ('アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲンァィゥェォッャュョ。、・゛゜「」ー',
            'ｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜｦﾝｧｨｩｪｫｯｬｭｮ｡､･ﾞﾟ｢｣ｰ')
# One table for each choice of options. Entry: low half = what to add to the character (0: it stays),
# high half = the mark that follows it, or 0.
cdef uint32_t to_han[8][BMP]
cdef uint32_t to_zen[8][BMP]


cdef void fill_tables():
    cdef int n
    for n in range(8):
        for bit, (zen, han) in ((4, _ASCII), (2, _DIGIT), (1, _KANA)):
            if n & bit:
                for z, h in zip(zen, han, strict=True):
                    to_han[n][<int>ord(z)] = (ord(h) - ord(z)) & 0xFFFF
                    to_zen[n][<int>ord(h)] = (ord(z) - ord(h)) & 0xFFFF
        if n & 1:
            for zen, han, mark in _MARKED:
                for z, h in zip(zen, han, strict=True):
                    to_han[n][<int>ord(z)] = ((ord(h) - ord(z)) & 0xFFFF) | (<uint32_t>ord(mark) << 16)
    for zen, han, mark in _MARKED:
        for z, h in zip(zen, han, strict=True):
            joined[<int>ord(mark) - TEN][<int>ord(h) - HALF_KANA] = <uint16_t>ord(z)


fill_tables()
del _ASCII, _DIGIT, _KANA


# Both functions write to out and return its length, or -1 if nothing changes.

cdef Py_ssize_t han_loop(const char_in* s, Py_ssize_t n, char_out* out, const uint32_t* table) noexcept nogil:
    cdef Py_ssize_t i, pos = 0
    cdef uint32_t c, e, changed = 0
    for i in range(n):
        c = s[i]
        if char_in is uint32_t:
            if c >= BMP:
                out[pos] = <char_out>c
                pos += 1
                continue
        e = table[c]
        changed |= e
        out[pos] = <uint16_t>(c + e)
        out[pos + 1] = <char_out>(e >> 16)  # the next character overwrites it if there is no mark
        pos += 1 + (e >> 16 != 0)
    return pos if changed else -1


cdef Py_ssize_t zen_loop(const char_in* s, Py_ssize_t n, char_out* out, const uint32_t* table, bint kana) noexcept nogil:
    cdef Py_ssize_t i, pos = 0
    cdef uint32_t c, e, changed = 0, prev = 0
    cdef uint16_t z
    for i in range(n):
        c = s[i]
        if char_in is uint32_t:
            if c >= BMP:
                out[pos] = <char_out>c
                pos += 1
                prev = c
                continue
        if char_in is not uchar:
            if kana and (c == TEN or c == TEN + 1) and HALF_KANA <= prev < TEN:
                z = joined[c - TEN][prev - HALF_KANA]
                if z:
                    out[pos - 1] = z
                    prev = c
                    continue
            prev = c
        e = table[c]
        changed |= e
        out[pos] = <uint16_t>(c + e)
        pos += 1
    return pos if changed else -1


cdef str convert(str text, int opt, bint zen):
    cdef Py_ssize_t n = PyUnicode_GET_LENGTH(text), size, pos
    cdef int kind = PyUnicode_KIND(text)
    cdef const void* s = PyUnicode_DATA(text)
    cdef uint32_t small[256]  # short texts need no extra memory
    cdef void* buf = small
    cdef const uint32_t* table = &to_zen[opt][0]
    if not zen:
        if kind == PyUnicode_1BYTE_KIND:
            return text  # no full-width characters
        table = &to_han[opt][0]
    # one character can become two; +1 for the write after the last one
    size = (n if zen else 2 * n + 1) * (4 if kind == PyUnicode_4BYTE_KIND else 2)
    if size > <Py_ssize_t>sizeof(small):
        buf = PyMem_Malloc(size)
        if buf is NULL:
            raise MemoryError()
    if kind == PyUnicode_4BYTE_KIND:
        if zen:
            pos = zen_loop(<const uint32_t*>s, n, <uint32_t*>buf, table, opt & 1)
        else:
            pos = han_loop(<const uint32_t*>s, n, <uint32_t*>buf, table)
    elif kind == PyUnicode_2BYTE_KIND:
        if zen:
            pos = zen_loop(<const uint16_t*>s, n, <uint16_t*>buf, table, opt & 1)
        else:
            pos = han_loop(<const uint16_t*>s, n, <uint16_t*>buf, table)
    else:
        pos = zen_loop(<const uchar*>s, n, <uint16_t*>buf, table, opt & 1)
    try:
        if pos < 0:
            return text
        return PyUnicode_FromKindAndData(4 if kind == PyUnicode_4BYTE_KIND else 2, buf, pos)
    finally:
        if buf is not <void*>small:
            PyMem_Free(buf)


def zen_to_han(str text not None, bint ascii=True, bint digit=True, bint kana=True) -> str:
    """Full width to half width: アイウａｂｃ０１２ -> ｱｲｳabc012"""
    return convert(text, option(ascii, digit, kana), False)


def han_to_zen(str text not None, bint ascii=True, bint digit=True, bint kana=True) -> str:
    """Half width to full width: ｱｲｳabc012 -> アイウａｂｃ０１２"""
    return convert(text, option(ascii, digit, kana), True)
