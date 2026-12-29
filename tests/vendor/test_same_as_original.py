"""kanakit must give the same results as the original packages (how to get them: README.md)."""
import csv
import importlib.util
import itertools
import random
import sys
from pathlib import Path

import kanakit._kanakit
import pytest
from kanakit import cutlet, jaconv, mojimoji

ROOT = Path(__file__).resolve().parents[2]
ORIGINALS = ROOT / 'n5_n4/build/originals'
needs_originals = pytest.mark.skipif(not ORIGINALS.exists(), reason='original packages are not installed, see README.md')
FLAGS = list(itertools.product((True, False), repeat=3))


def load(name):
    """An original package under another name."""
    if name == 'cutlet':  # it imports the other two; mojimoji: see slow_mojimoji
        sys.modules.update(jaconv=load('jaconv'), mojimoji=mojimoji)
    path = ORIGINALS / name
    spec = importlib.util.spec_from_file_location(f'original_{name}', path / '__init__.py', submodule_search_locations=[str(path)])
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def result(function, *args, **options):
    try:
        value = function(*args, **options)
    except Exception as error:
        return type(error).__name__, str(error)
    return [repr(v) for v in value] if isinstance(value, list) else value


def random_texts(letters, count, length, seed=1):
    r = random.Random(seed)
    return [''.join(r.choices(letters, k=r.randint(0, length))) for _ in range(count)]


def book_texts():
    with open(ROOT / 'n5_n4/knowledge/vocabulary/Word list.csv', encoding='utf-8-sig', newline='') as file:
        return [t for row in csv.DictReader(file) for t in (row['Word'], row['Reading'], row['Example'])]


KANA = ''.join(map(chr, range(0x3041, 0x3100))) + '゛〜−-ー '
WIDTHS = ''.join(map(chr, range(0xFF01, 0xFFA0)))
LATIN = "abcdefghijklmnopqrstuvwxyz'"
TEXTS = (random_texts(KANA, 3000, 15) + random_texts(LATIN, 3000, 15) + random_texts("aiueoykstnhmr'", 3000, 25)
         + random_texts(KANA + WIDTHS + LATIN + '漢字😀é', 3000, 40) + random_texts('ｶｷﾊﾋｳｱﾞﾟガパ', 1000, 8))


def test_compiled():
    assert kanakit._kanakit.__file__.endswith(('.pyd', '.so'))
    for function in (cutlet.normalize_text, jaconv.h2z, mojimoji.zen_to_han):
        assert function.__module__ == 'kanakit._kanakit'  # one module for all three


@needs_originals
@pytest.mark.parametrize('name', ['hira2kata', 'hira2hkata', 'kata2hira', 'enlarge_smallkana', 'normalize', 'kana2alphabet',
                                  'kata2alphabet', 'alphabet2kana', 'alphabet2kata', 'hiragana2julius'])
def test_jaconv(name):
    old, new = getattr(load('jaconv'), name), getattr(jaconv, name)
    for text in [*TEXTS, *book_texts(), *map(chr, range(0x3000, 0x3100)), None, 1]:
        assert result(new, text) == result(old, text), text


@needs_originals
@pytest.mark.parametrize('name', ['h2z', 'z2h', 'han2zen', 'zen2han', 'hankaku2zenkaku', 'zenkaku2hankaku'])
def test_jaconv_options(name):
    old, new = getattr(load('jaconv'), name), getattr(jaconv, name)
    for kana, ascii, digit in FLAGS:
        for text in TEXTS[::3]:
            assert new(text, kana=kana, ascii=ascii, digit=digit) == old(text, kana=kana, ascii=ascii, digit=digit), text
        for ignore in ('ア', 'ｱ', 'a', 'ａ', 'アア', '漢', [1]):  # some of these are errors
            args = 'アｱaａ1', ignore, kana, ascii, digit
            assert result(new, *args) == result(old, *args), args


@needs_originals
@pytest.mark.parametrize('system', ['hepburn', 'kunrei', 'nihon'])
@pytest.mark.parametrize('foreign', [True, False])
def test_cutlet(system, foreign):
    original = load('cutlet')
    options = {'use_foreign_spelling': foreign, 'ensure_ascii': foreign}
    old, new = original.Cutlet(system, **options), cutlet.Cutlet(system, **options)
    for text in book_texts() + random_texts(KANA + WIDTHS + '漢字学校東京食飲「」。、・/( )€¥々', 1500, 20) + ["it's 3 000", 'っ', '']:
        assert result(new.romaji, text) == result(old.romaji, text), text
        assert result(new.romaji, text, title=True) == result(old.romaji, text, title=True), text
        words = old.tagger(original.normalize_text(text))
        assert result(new.romaji_tokens, words) == result(old.romaji_tokens, words), text


@needs_originals
def test_cutlet_can_be_changed():
    def changed(Cutlet):
        class Loud(Cutlet):
            def romaji_word(self, word):
                return super().romaji_word(word) + '!'

        table, loud = Cutlet(), Loud()
        table.update_mapping('づ', 'du')
        table.update_mapping('あい', 'eye')
        table.add_exception('東京', 'Tokyo')
        return table, loud

    for old, new in zip(changed(load('cutlet').Cutlet), changed(cutlet.Cutlet)):
        for text in [*book_texts(), 'お茶漬け', '東京', 'あいこ']:
            assert new.romaji(text) == old.romaji(text), text


def slow_mojimoji():
    """The rules of mojimoji, one character at a time."""
    letters = [(chr(c + 0xFEE0), chr(c)) for c in range(0x21, 0x7F) if not chr(c).isdigit() and chr(c) not in '"\'`\\']
    letters += [('”', '"'), ('’', "'"), ('‘', '`'), ('￥', '¥'), ('＼', '\\'), ('　', ' ')]
    digits = [(chr(c + 0xFEE0), chr(c)) for c in range(0x30, 0x3A)]
    kana = list(zip('。「」、・ヲァィゥェォャュョッーアイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワン゛゜',
                    map(chr, range(0xFF61, 0xFFA0)), strict=True))
    marked = [(z, h + 'ﾞ') for z, h in zip('ガギグゲゴザジズゼゾダヂヅデドバビブベボヴ', 'ｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾊﾋﾌﾍﾎｳ', strict=True)]
    marked += [(z, h + 'ﾟ') for z, h in zip('パピプペポ', 'ﾊﾋﾌﾍﾎ', strict=True)]

    def pairs(ascii, digit, kana_on):
        return [p for on, part in ((ascii, letters), (digit, digits), (kana_on, kana + marked)) if on for p in part]

    def zen_to_han(text, *flags):
        table = dict(pairs(*flags))
        return ''.join(table.get(c, c) for c in text)

    def han_to_zen(text, *flags):
        table = {h: z for z, h in pairs(*flags)}
        out, i = [], 0
        while i < len(text):
            size = 2 if text[i:i + 2] in table else 1
            out.append(table.get(text[i:i + size], text[i:i + size]))
            i += size
        return ''.join(out)

    return zen_to_han, han_to_zen


@pytest.mark.parametrize('flags', FLAGS)
def test_mojimoji(flags):
    zen_to_han, han_to_zen = slow_mojimoji()
    for text in [*TEXTS, *book_texts(), *map(chr, range(0x10000)), '¥\\"\'`￥＼”’‘', 'ﾞﾟ', 'ｶﾞﾞ', 'ア' * 1000, '']:
        assert mojimoji.zen_to_han(text, *flags) == zen_to_han(text, *flags), text
        assert mojimoji.han_to_zen(text, *flags) == han_to_zen(text, *flags), text
