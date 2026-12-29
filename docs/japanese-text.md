# Furigana and romaji

Nobody types furigana or romaji in the chapters. The build makes both from **one** set of readings, so they always agree.

```text
学校へ 行きます。  ─►  readings  ─►  がっこう・い      furigana
                                └─►  Gakkou e ikimasu.  romaji
```

## How a reading is found

The first rule that fits wins:

1. **A reading in the text:** `何《なん》`.
2. **Fixed patterns** in the program, for example 何 before を is なに.
3. **Numbers with counters** are calculated with their sound changes: 三本 is さんぼん, 八分 is はっぷん.
4. **The word list** `wordfix.json`, for example 今日 is きょう.
5. **The analyser** (MeCab through `fugashi`, with the dictionary UniDic) for everything else.

The spaces between word groups in the chapters go to the analyser too. They stop it from joining parts of two words: with a space, 来月 国に gives くに, not こく.

Then each kanji gets its part of the reading. 食べる becomes 食 (た) + べる, not 食べる (たべる).

The programs are [build.py](../n5_n4/src/grammar/build.py) for Grammar and [jp.py](../n5_n4/src/vocabulary/jp.py) for Vocabulary.

## How the romaji is made

[romaji.py](../n5_n4/src/common/romaji.py) takes the readings of the furigana, not a second analysis. It then

- writes は, へ and を as *wa*, *e* and *o* when they are particles
- writes long vowels as in kana: *gakkou*, *koohii*. There are no macrons, because learners should see how a word is spelled
- decides which parts of a word belong together: *tabemashita*, but *mou ichido*
- gives capital letters to names and to the start of a sentence.

`Cutlet` from [kanakit](romaji-tools.md) turns kana into Latin letters. In the Grammar build it also reads every sentence a second time on its own, so that differences can be checked.

The spelling rules are in [n5_n4/CLAUDE.md](../n5_n4/CLAUDE.md#romaji-and-furigana).

## Correct a wrong reading

| Problem | Correction |
|---|---|
| Wrong in one sentence | write the reading in the chapter: `漢字《かな》` |
| Always wrong | add the word to `wordfix.json` of the book |
| Wrong number + counter | `counters.json` (Vocabulary), `counter_reading()` in `build.py` and `jp.py` |
| Romaji spaces are wrong everywhere | the lists `TWO` (apart) and `ONE` (together) in `romaji.py` |
| Romaji is wrong in one word table | `RFIX` in the `build.py` of Vocabulary |

Both books have their own `wordfix.json`, and `romaji.py` changes both books. Build and check both.

## Check the readings

| File in `n5_n4/build/<book>/` | Shows |
|---|---|
| `review.tsv` | every kanji word with its reading, how often it appears, and one example |
| `ovr_diff.tsv` (Grammar) | readings in the text that differ from the automatic reading |
| `romaji_check.tsv` (Grammar) | sentences where our romaji differs from what `Cutlet` makes alone |

`romaji_check.tsv` is long, about 590 of 2,875 sentences. Most differences are only another spelling. Compare the list before and after your change, and read only the new lines.

Then compare romaji and furigana of the finished page, in `n5_n4/build`. The differences go to `romaji_pairs.tsv` in the same folder:

```powershell
python ../src/common/romaji_check.py "../../release/html/Grammar N5-N4.html"
```
