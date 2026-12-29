"""Disclaimer and thank-you pages of both books: one before Unit 0, one on the last page. The same file is used in the Vocabulary and in the Grammar source.
add(page, 'V' or 'G') -> page with both notes, their contents entries and their sidebar entries."""
def table(head, rows):
    return ('<div class="tw"><table><thead><tr>' + ''.join(f'<th>{h}</th>' for h in head) + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join(f'<td data-l="{h}">{c}</td>' for h, c in zip(head, r)) + '</tr>' for r in rows) + '</tbody></table></div>')
A = lambda u, t: f'<a href="{u}">{t}</a>'
CHECK = {
 'V': [('Readings in small letters (furigana) and romaji', 'made by a program', 'a wrong reading of a kanji that has several'),
       ('Meanings and example sentences', 'shortened or written for this book, with AI help; a few short everyday sentences are also in <em>Irodori</em>', 'a missing meaning, or a sentence that is correct but not the most natural'),
       ('Levels N5, N4, N3', 'estimated from common lists; there is no official list', 'another book may show another level'),
       ('Lesson numbers', '<em>Irodori</em> word lists; <em>Genki</em> pages read by text recognition', 'a missing or wrong <em>Genki</em> lesson'),
       ('Kanji readings, radicals, stroke order', 'collected from free data sets', 'small differences from your dictionary'),
       ('Counts, percentages, study hours', 'calculated by a program', 'use them as a guide, not as exact facts')],
 'G': [('Explanations', 'written for this book with AI help, and kept short', 'a rule that is simpler than real Japanese'),
       ('Example sentences', 'written for this book with AI help; a few short everyday sentences are also in <em>Irodori</em>', 'a sentence that is correct but not the most natural'),
       ('Readings in small letters (furigana) and romaji', 'made by a program, then checked', 'a wrong reading of a kanji that has several'),
       ('Levels N5, N4, N3', 'estimated from common lists; there is no official list', 'another book may show another level'),
       ('Lesson references', '<em>Irodori</em>: the text of the lessons; <em>Genki</em>: the lesson contents that the publisher shows online, not the pages of the book', 'a missing or wrong lesson, or a small point that the contents do not name'),
       ('Study hours and time saved', 'calculated, not measured', 'your own time will differ')]}
IRO = ('<em>Irodori: Japanese for Life in Japan</em>, by ' + A('https://www.irodori.jpf.go.jp/en/', 'The Japan Foundation'), 'the course that both books follow, free for every learner')
FONT = ('The designers of Zen Maru Gothic, Zen Kaku Gothic New and Shippori Mincho', 'the open fonts of the page and the cover')
THANKS = {
 'V': [IRO,
       ('<em>Genki</em>, by Eri Banno, Yoko Ikeda, Yutaka Ohno, Chikako Shinagawa and Kyoko Tokashiki (The Japan Times Publishing)', 'the second word list, and the lesson index'),
       ('Meguro Language Center, <em>Basic Kanji 320</em>', 'the order of the kanji and many example words'),
       (A('https://kanjivg.tagaini.net', 'KanjiVG') + ' by Ulrich Apel (CC BY-SA 3.0)', 'the stroke-order drawings'),
       (A('https://kanjialive.com', 'Kanji alive') + ' by Harumi Hibino Lory and Arno Bosse (CC BY 4.0)', 'meanings, radicals and the radical pictures'),
       (A('https://jisho.org', 'jisho.org') + ' and ' + A('https://github.com/gabor-kovacs/the-kanji-map', 'the-kanji-map') + ' by Gabor Kovacs, with the dictionary files of the ' + A('https://www.edrdg.org/', 'EDRDG') + ' (CC BY-SA 4.0)', 'reading lists and newspaper ranks'),
       (A('https://www.tofugu.com', 'Tofugu') + ', ' + A('https://www.kanshudo.com', 'Kanshudo') + ', the WaniKani community and Wikipedia', 'clear explanations of kun and on readings'),
       ('The makers of fugashi, UniDic and cutlet', 'the free tools behind the furigana and the romaji'), FONT],
 'G': [IRO,
       ('<em>Genki</em>, by Eri Banno, Yoko Ikeda, Yutaka Ohno, Chikako Shinagawa and Kyoko Tokashiki (The Japan Times Publishing)', 'the second lesson index, and points that were missing here'),
       ('Teachers and learners who publish JLPT N5 and N4 grammar lists', 'the points that <em>Irodori</em> leaves out'),
       ('The makers of fugashi and UniDic', 'the free tools behind the furigana and the romaji'), FONT]}
AUTHOR = 'Pham Hoang Minh (Ichiru Take)'
W = 'Retrieved December 2026, from '
def u(x): return A('https://' + x, x)
R_IRO = [f'The Japan Foundation Japanese-Language Institute, Urawa. (2020). <em>Irodori: Japanese for life in Japan. Starter (A1), Elementary 1 (A2), Elementary 2 (A2)</em>. Authors: Isomura K., Fujinaga K., Ito Y., Yumoto K., Iwamoto M., Habuki M., Furukawa Y., Nakagawa M., &amp; Iseki S. {W}{u("www.irodori.jpf.go.jp/en/")}. © The Japan Foundation.']
R_GEN = 'Banno, E., Ikeda, Y., Ohno, Y., Shinagawa, C., &amp; Tokashiki, K. (2020). <em>Genki: An integrated course in elementary Japanese</em> (3rd ed., Vols. 1–2). The Japan Times Publishing. ISBN 978-4-7890-1730-5, 978-4-7890-1732-9.'
REFS = {'G': R_IRO + [
  R_GEN,
  f'The Japan Times Publishing. (2020). <em>Genki, third edition: Syllabus</em> [Lesson contents]. {W}{u("genki3.japantimes.co.jp/en/")}.',
  f'McCann, P. <em>fugashi</em> [Computer software]. {W}{u("github.com/polm/fugashi")}. Used with the dictionary <em>UniDic</em>, National Institute for Japanese Language and Linguistics.'],
 'V': R_IRO + [
  R_GEN,
  f'Meguro Language Center. <em>Basic Kanji 320</em>. {W}{u("www.mlcjapanese.co.jp/basic_kanji_320.html")}.',
  f'Apel, U. <em>KanjiVG</em> [Data set]. {W}{u("kanjivg.tagaini.net")}. Licence: CC BY-SA 3.0.',
  f'Lory, H. H., &amp; Bosse, A. <em>Kanji alive</em> [Data set]. {W}{u("kanjialive.com")}. Licence: CC BY 4.0. Pictures simplified and resized.',
  f'Electronic Dictionary Research and Development Group. <em>KANJIDIC2</em> and <em>JMdict</em> [Data sets, read through jisho.org]. {W}{u("www.edrdg.org")}. Licence: CC BY-SA 4.0. Selected.',
  f'Waller, J. <em>JLPT Resources</em> [Data set, read through jisho.org]. {W}{u("www.tanos.co.uk/jlpt")}.',
  f'Kovacs, G. <em>the-kanji-map</em> [Data set, with data from jisho.org]. {W}{u("github.com/gabor-kovacs/the-kanji-map")}.',
  f'Kanshudo. <em>How to read kanji</em>. {W}{u("www.kanshudo.com/howto/how-to-read-kanji")}. © Kanshudo.',
  f'Tofugu. <em>Onyomi and kunyomi</em>. {W}{u("www.tofugu.com/japanese/onyomi-kunyomi")}.',
  f'Wikipedia. <em>On\'yomi</em>, <em>Kun\'yomi</em> and <em>Rendaku</em>. {W}{u("en.wikipedia.org")}.',
  f'WaniKani Community. <em>Sokuon (っ) rules</em>, and other threads on reading patterns. {W}{u("community.wanikani.com")}.',
  f'McCann, P. <em>fugashi</em> and <em>cutlet</em> [Computer software]. {W}{u("github.com/polm")}. Used with the dictionary <em>UniDic</em>, National Institute for Japanese Language and Linguistics.']}
LICENCE = '<strong>Licence.</strong> The parts of this book that are our own are under <a href="https://creativecommons.org/licenses/by-nc-nd/4.0/">CC BY-NC-ND 4.0</a>: you may read, print and share the book for free, unchanged and with the names of the authors. <strong>Nobody may sell it or make money with it by any means</strong>: not as a file, print or app, not behind a payment or subscription, not with advertising and not in a paid product. Nobody may publish a changed version. <strong>The works of others in it are excluded from this licence.</strong> They keep their own terms, and we cannot give you rights to them. All terms: ' + A('https://github.com/IchiruTake/n5-n2/blob/main/LICENSE-CONTENT.md', 'Licences and terms') + '. '
FREE = {'G': LICENCE + '<strong>If you share it.</strong> <em>Irodori</em> allows teaching materials made from it when they are <strong>free</strong> and <strong>name the source</strong>. So never sell this book, and keep the references on the last page with it. <em>Genki</em> is a sold book: only its lesson numbers and the names of its grammar points are used here, and no text or example was copied from it.',
 'V': LICENCE + '<strong>If you share it.</strong> <em>Irodori</em> allows teaching materials made from it when they are <strong>free</strong> and <strong>name the source</strong>. So keep the references on the last page with it. <em>Genki</em> and <em>Basic Kanji 320</em> are sold books: only their words with short meanings, their order and lesson numbers are used here, no lesson texts or pictures.'}
NAME = {'V': 'Irodori &amp; Genki N5–N4 Vocabulary', 'G': 'Irodori N5–N4 Grammar'}
OWN = {'V': 'The Japan Foundation, The Japan Times Publishing, the organisers of the JLPT', 'G': 'The Japan Foundation, The Japan Times Publishing, the organisers of the JLPT'}
def front(b):
    other = 'the Vocabulary book' if b == 'G' else 'the Grammar book'
    return f'''<h2 id="note">Disclaimer and thank you</h2>
<p class="lead">Two short notes before you start: how far you can trust this book, and who made it possible.</p>
<p><strong>Authors:</strong> {AUTHOR}, with Claude, an AI model by Anthropic.</p>
<h3 id="note-d">Disclaimer</h3>
<p><strong>This book was put together with the help of programs and AI.</strong> Much of it was collected, sorted and calculated automatically, and then checked in many places, but not by a professional editor. <strong>It may contain mistakes, and it is not 100 % correct.</strong></p>
{table(['Part', 'Where it comes from', 'What can go wrong'], CHECK[b])}
<div class="box warn"><p class="bt">When something looks strange</p><p>Trust your textbook, your dictionary or your teacher first. Before an exam, a contract, a doctor's visit or anything important, check the word or the form in a second source.</p></div>
<p><strong>Not an official book.</strong> This is a private study aid. {OWN[b]} and the other sources did not make it, check it or approve it. Their names, texts and lists belong to them. It comes without any guarantee, also about exam results.</p>
<p>{FREE[b]}</p>
<h3 id="note-t">Thank you</h3>
<p>Thank you to the teachers, authors and volunteers whose work this book stands on, most of all to <strong>The Japan Foundation</strong>, which gives <em>Irodori</em> to every learner for free. The full list is on the {A('#end-t', 'last page')}. And thank you for choosing this book and {other} for your way to N4.</p>
'''
def end(b):
    return f'''<h2 id="end">Thank you, and a last note</h2>
<p class="lead">You have reached the last page. お<ruby>疲<rp>(</rp><rt>つか</rt><rp>)</rp></ruby>れさまでした！</p>
<h3 id="end-t">Thank you</h3>
<p>This book would not exist without the work of these people and projects:</p>
{table(['Who', 'What they gave'], THANKS[b])}
<p>And thank you, the reader. Every word you looked up and every sentence you said aloud was your own work. <span style="white-space:nowrap">これからも がんばってください！</span> Keep going!</p>
<h3 id="end-r">References</h3>
<p>To honour the original material, please cite it, and not only this book:</p>
<ol class="refl">{"".join(f"<li>{x}</li>" for x in REFS[b])}</ol>
<h3 id="end-a">Authors</h3>
<p><strong>{AUTHOR}</strong>: the idea, the choice of sources, the direction and the feedback for every version. <strong>Claude</strong> (an AI model by Anthropic): research, programs, texts and layout, following those instructions. Mistakes in the book are ours, not those of the sources.</p>
<h3 id="end-d">Disclaimer</h3>
<p>{NAME[b]} was put together with the help of programs and AI. <strong>It may contain mistakes, and it is not 100 % correct.</strong> It is a private, unofficial study aid without any guarantee, and all names, texts and lists belong to their owners. What can go wrong, and what to do then, is explained in the {A('#note-d', 'disclaimer at the beginning')}.</p>
<p><strong>Did you find a mistake?</strong> Write it down with the section number{" and the word" if b == "V" else ""}, and check it in a second source. Then the next version can be better.</p>
'''
def add(page, b):
    def sub(a, new):
        nonlocal page
        assert page.count(a) == 1, (page.count(a), a[:60]); page = page.replace(a, new)
    li = lambda i, t, s: f'<li><a href="#{i}">{t}</a><ul>' + ''.join(f'<li><a href="#{x}">{y}</a></li>' for x, y in s) + '</ul></li>'
    de = lambda i, t, s: f'<details><summary><span class="n">·</span><a href="#{i}">{t}</a></summary><ul>' + ''.join(f'<li><a href="#{x}">{y}</a></li>' for x, y in s) + '</ul></details>'
    F = ('note', 'Disclaimer and thank you', [('note-d', 'Disclaimer'), ('note-t', 'Thank you')]); E = ('end', 'Thank you, and a last note', [('end-t', 'Thank you'), ('end-r', 'References'), ('end-a', 'Authors'), ('end-d', 'Disclaimer')])
    page = page.replace('</title>', f'</title>\n<meta name="author" content="{AUTHOR}; Claude (Anthropic)">\n<style>.refl li{{margin:5px 0;overflow-wrap:anywhere}}@media print{{.refl{{margin:2px 0 4px;padding-left:20px}}.refl li{{font-size:7.6pt;line-height:1.35;margin:0 0 1pt}}#end~.tw td{{font-size:8.2pt;line-height:1.4;padding:1px 6px}}#end~.tw th:first-child{{width:56%}}}}</style>', 1)
    sub('<h2 id="u0">', front(b) + '<h2 id="u0">'); sub('</main>', end(b) + '</main>')
    i = page.index('<ol class="toc">'); j = page.index('</ol>', i); page = page[:i] + '<ol class="toc">' + li(*F) + page[i+16:j] + li(*E) + page[j:]
    i = page.index('<aside class="sb"'); k = page.index('<details>', i); j = page.index('</aside>', i); j = page.rindex('</details>', k, j) + 10
    return page[:k] + de(*F) + page[k:j] + de(*E) + page[j:]
