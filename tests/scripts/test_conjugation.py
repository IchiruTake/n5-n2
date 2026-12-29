"""The verb and adjective tables of the Vocabulary book."""
import importlib.util
from pathlib import Path

import pytest

path = Path(__file__).resolve().parents[2] / 'n5_n4/src/vocabulary/conj.py'
spec = importlib.util.spec_from_file_location('conj', path)
conj = importlib.util.module_from_spec(spec)
spec.loader.exec_module(conj)


def readings(forms):
    return {name: form and form[1] + form[3] for name, form in forms.items()}


@pytest.mark.parametrize('word, kana, kind, forms', [
    ('書く', 'かく', '1', 'かきます かかない かいて かいた かける かこう かけば かけ かかれる かかせる'),
    ('泳ぐ', 'およぐ', '1', 'およぎます およがない およいで およいだ およげる およごう およげば およげ およがれる およがせる'),
    ('会う', 'あう', '1', 'あいます あわない あって あった あえる あおう あえば あえ あわれる あわせる'),
    ('行く', 'いく', '1', 'いきます いかない いって いった いける いこう いけば いけ いかれる いかせる'),
    ('食べる', 'たべる', '2', 'たべます たべない たべて たべた たべられる たべよう たべれば たべろ たべられる たべさせる'),
    ('勉強する', 'べんきょうする', '3', 'べんきょうします べんきょうしない べんきょうして べんきょうした べんきょうできる '
                                 'べんきょうしよう べんきょうすれば べんきょうしろ べんきょうされる べんきょうさせる'),
    ('来る', 'くる', '3k', 'きます こない きて きた こられる こよう くれば こい こられる こさせる'),
])
def test_verb(word, kana, kind, forms):
    assert readings(conj.verb(word, kana, kind)) == dict(zip(conj.VF, forms.split(), strict=True))


def test_aru_has_no_other_forms():
    forms = readings(conj.verb('ある', 'ある', '1x'))
    assert forms['ない'] == 'ない' and forms['て'] == 'あって'
    assert all(forms[n] is None for n in ('can', "let's", 'command', 'passive', 'causative'))


@pytest.mark.parametrize('word, kana, kind, forms', [
    ('高い', 'たかい', 'i', 'たかい たかくない たかかった たかくなかった たかくて たかく たかければ'),
    ('いい', 'いい', 'i', 'いい よくない よかった よくなかった よくて よく よければ'),
    ('かわいい', 'かわいい', 'i', 'かわいい かわいくない かわいかった かわいくなかった かわいくて かわいく かわいければ'),
    ('静か', 'しずか', 'na', 'しずかな しずかじゃない しずかだった しずかじゃなかった しずかで しずかに しずかなら'),
])
def test_adjective(word, kana, kind, forms):
    assert readings(conj.adj(word, kana, kind)) == dict(zip(conj.AF, forms.split(), strict=True))
