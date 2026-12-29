import pytest


@pytest.mark.parametrize('japanese, expected', [
    ('私は毎日学校へ行きます。', 'Watashi wa mainichi gakkou e ikimasu.'),  # particles は, へ
    ('本を読みます。', 'Hon o yomimasu.'),  # particle を
    ('三時半に会いましょう。', 'Sanji han ni aimashou.'),
    ('6時《ろくじ》に起きます。', 'Rokuji ni okimasu.'),  # a reading written by hand
    ('今日《きょう》は 雨《あめ》です。', 'Kyou wa ame desu.'),
    ('お酒を飲みすぎました。', 'Osake o nomisugimashita.'),  # one word
    ('田中さんと話しました。', 'Tanaka-san to hanashimashita.'),
    ('「はい」と言いました。', '"Hai" to iimashita.'),
    ('コーヒーを飲んでいます。', 'Koohii o nonde imasu.'),  # long vowel
    ('新聞を読んで、寝ます。', 'Shinbun o yonde, nemasu.'),
    ('東京駅までいくらですか？', 'Toukyou eki made ikura desu ka?'),
    ('静かで話してください', 'Shizuka de hanashite kudasai'),  # a wrong sentence of the book
])
def test_sentence(romaji, japanese, expected):
    assert romaji.romaji(japanese) == expected


@pytest.mark.parametrize('kana, expected', [('しんよう', "shin'you"), ('がっこう', 'gakkou'), ('コーヒー', 'koohii'), ('まっちゃ', 'matcha'), ('を', 'o'), ('', '')])
def test_kana(romaji, kana, expected):
    assert romaji.kana2romaji(kana) == expected


@pytest.mark.parametrize('number, counter, reading', [
    (3, '本', 'さんぼん'), (6, '本', 'ろっぽん'), (20, '日', 'はつか'), (14, '日', 'じゅうよっか'), (4, '時', 'よじ'), (9, '時', 'くじ'),
    (8, '分', 'はっぷん'), (10, '分', 'じゅっぷん'), (1, '人', 'ひとり'), (4, '人', 'よにん'), (20, '歳', 'はたち'), (3, '階', 'さんがい'),
    (4, '月', 'しがつ'), (300, '円', 'さんびゃくえん'), (8000, '円', 'はっせんえん'), (6, 'か月', 'ろっかげつ'), (1, '週間', 'いっしゅうかん')])
def test_counter(romaji, number, counter, reading):
    assert romaji.B.counter_reading(number, counter) == reading


def test_furigana(romaji):
    ruby = '<ruby>{}<rp>(</rp><rt>{}</rt><rp>)</rp></ruby>'.format
    assert romaji.B.process_text('友達に会う') == ruby('友達', 'ともだち') + 'に' + ruby('会', 'あ') + 'う'
