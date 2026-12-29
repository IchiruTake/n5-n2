# Content

What the books teach and why they are built this way. The rules for writing are in [n5_n4/CLAUDE.md](../n5_n4/CLAUDE.md).

## Who the books are for

Adults who learn Japanese for life or work in Japan, most of them with *Irodori*, and learners who prepare for JLPT N5 or N4. They can read hiragana and katakana.

| JLPT | CEFR | *Irodori* | Grammar book |
|---|---|---|---|
| about N5 | A1 | Starter | Units 1–7 |
| about N4 | A2 | Elementary 1 and 2 | Units 8–18 |

This match is approximate. There has been no official JLPT word or grammar list since 2010, so **every level in the books is an estimate**.

## The idea: systems instead of lessons

*Irodori* teaches grammar in small pieces: 232 grammar notes and 26 summary boxes in 54 lessons. The potential form alone is spread over four lessons.

The books turn this around. They teach each system once and completely, and then show in which lesson each piece appears. This gives three things:

- **One place for each topic.** Other places link to it.
- **Similar patterns side by side**, for example まで and までに, or the two そうです.
- **A lesson index**, so the books also work next to a textbook.

## Grammar: 21 units

The order goes from the frame of a sentence to the words in it, then to their forms, then to joining sentences.

| Stage | Units | What the learner builds |
|---|---|---|
| Foundation | 1 Sentences · 2 Nouns · 3 こそあど · 4 Existence, numbers, time | the frame of a sentence |
| Words that change | 5 Verbs (ます) · 6 Adjectives · 7 Particles | polite sentences in all tenses |
| Form engine | 8 All verb forms · 9 て-form | the plain forms behind every N4 pattern |
| Using the forms | 10 Requests, rules · 11 Plans, ability · 12 Giving, receiving | getting things done |
| Longer sentences | 13 Connecting · 14 Conditionals · 15 Describing nouns · 16 Thinking, guessing | reasons, conditions, opinions |
| Natural Japanese | 17 Conversation · 18 Passive, causative, *keigo* | sounding natural and polite |
| Reference | 0 Foreword · 19 Extras · 20 Lesson index | finding the way |

Every section has the same parts: lesson references, goal, explanation, pattern, examples, typical mistakes. A learner who knows the layout finds the rule at once.

## Vocabulary: 32 units

The words are sorted by topic, because words that belong together are easier to remember.

| Units | What |
|---|---|
| 0–2 | foreword; how verbs and adjectives change |
| 3–11 | first needs and daily life |
| 12 | the 120 kanji of N5 |
| 13–25 | work, health, free time, ideas, small words, *keigo* |
| 26 | the 200 kanji of N4 |
| 27–31 | form tables, lesson index, stroke order, usefulness ranking |

Three decisions shape the book:

- **Core words and "Good to Know" are separate.** Textbooks teach many words that the exam does not ask, such as the names of dishes and tools. They stay in the book, but nobody has to learn them.
- **The N5 kanji stand in the middle, not at the end.** By then the learner knows the words that use them.
- **Forms are calculated, never typed.** `conj.py` makes every form of 441 verbs and 165 adjectives, and marks the part that changed.

## Numbers in the books

The numbers are calculated during the build, so they stay correct when the content changes. A test compares the number of words and kanji with the README.

| Number | How |
|---|---|
| Vocabulary, study time | 14 new core words an hour, first reviews included |
| Kanji units | 10 kanji an hour |
| Time saved | the *Irodori* and *Genki* lists at the same pace of 14 entries an hour, compared with this book |
| Reading rules of the kanji (12.1) and kanji map (26.1) | counted over the words of the book |

All times are rough estimates. The forewords say so too.

## What the books cannot do

They do not replace listening, speaking practice or past exam papers. They were made with the help of programs and AI, and can contain mistakes. Please report them as an [issue](https://github.com/IchiruTake/n5-n2/issues).
