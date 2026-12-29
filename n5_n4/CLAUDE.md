# Rules for the N5–N4 books

## Rules for both books

### Before you change something
Read this file first. The rules come from the owner of the project, who is also the learner.

### Folders
- `knowledge/`: what the books teach. `src/`: Python only. `vendor/`: `kanakit`, the romaji tools in Cython. `assets/`: every template (HTML, CSS), cover, SVG, icon and font. `build/`: working files, not in Git.
- `../release/` (root of the repository): finished files and website. `html/`, `pdf/`, start page `index.html`.
- In the root of the repository: `wheel/` holds the compiled romaji tools (only `vendor/build_wheels.py` writes there), `tests/` the tests, `docs/` the explanations. Rules stand only in this file.
- `src/common/paths.py` defines all folders. Setup and build commands are in [README.md](README.md).
- `src/common/` is used by both books: build and check both after a change there.
- `secret/` in the root of the repository holds the private key and the passwords. `books/` holds the textbooks. Never commit or share them.

### After every revision
1. Build. "leftover markup" and "missing anchors" must be empty. One known message of the Vocabulary build is harmless: いる 2 vs [1] (要る). Read the lists in `build/<book>/` for wrong readings: `review.tsv`, and for Grammar also `ovr_diff.tsv` and `romaji_check.tsv`.
2. Look at the page in light and dark mode at 1400, 900 and 390 px (`shot3.py` makes pictures of the plain Grammar page).
3. Print the PDF. Units start on a new page, and no page is half empty.
4. Run `src/common/finish.py`. All lines must say "ok".
5. Run `pytest` in the root of the repository. Then commit. On GitHub, "All tests passed" must be green before a merge or a release.
6. If the change makes a page in `docs/` wrong, correct that page too.

### Security and PDF/A
- Owner's rule: **free to read, but not editable.** The main PDF is `<Book> N5-N4.pdf`: signed and encrypted (AES-256). Open, print, copy text and screen readers are free; edit, comment, forms and page changes are blocked. `<Book> N5-N4 (PDF-A).pdf` is the PDF/A-2b copy: signed, not encrypted, because PDF/A forbids it.
- Both signatures allow no changes and carry a timestamp (DigiCert, spare: Sectigo). `finish.py` stops if no service answers.
- Never change a file in `release/` by hand: it breaks the signature or the checksum. After a change of a web page run `site.py` and `finish.py --sums`.
- If the certificate changes, change the fingerprint in the README of the repository; `site.py` writes it into the start page.
- `secure.py` gives each page a Content-Security-Policy with the hash of every script. So no `onclick="…"`, no `javascript:` links, no scripts from other servers. It must stay the last step of the page build.
- Text that a reader types goes through `esc()` before it is shown.

### Disclaimer and sources
- `notes.py` writes the disclaimer, the thank-you text, the authors and the references. Add every new source to `THANKS` and `REFS`. *Irodori* asks for: free of charge, source named.
- The books have **no ISBN**: never add an invented one.

### Fonts
- The pages use Google Fonts first, then `release/html/fonts/`. `fonts.py` makes these spare files (only the characters of the books) from Google Fonts, or from `assets/font/` if the pull fails. Run it when the books have new characters.

### Licences
- Programs: Apache 2.0. Our own parts of the books: CC BY-NC-ND 4.0. Fonts: OFL 1.1. Works of others: their own terms. Add every new source to `LICENSE-CONTENT.md` too, in the right group: open, free with conditions, or all rights reserved. Our licence never covers works of others.
- Nobody may sell the books or make money with them by any means. The terms are in `LICENSE-CONTENT.md`; `notes.py`, the start page and the README repeat them in short.

### Icons
- `src/common/make_icons.py` draws the icons of both volumes: a closed book with a bookmark; 文 on brown for Grammar, 語 on teal for Vocabulary (言 at 16 px). `page.html` holds the favicon lines (`assets/icon/head-grammar.html`) and the icon in the hero; `web/pdf.py` prints it in the footer. The icons are in `assets/icon/`.

### Romaji and furigana
- `src/common/romaji.py` is used by the Grammar and the Vocabulary book.
- One spelling: number + counter together (sanji, gofun, nihyakuen), but `sanji goro`, `rokuji han`, `sanjuunanado gobu`; `yokunai`, `tabesugiru`, `oishisou`, `shitari`, `tabenagara` together; `ja nai`, `mou ichido`, `denwa bangou`, `kakko ii` apart (lists `TWO` and `ONE`). Names and countries with a capital (Nihon, Rebaran, Heisei).
- The spaces between word groups go to the analyser, so no word runs over a space (来月 国に = くに, not こく).
- After an edit run `python romaji_check.py <page>` and read `romaji_pairs.tsv`; then read the romaji of every new example.

### Chapter pages and the saved reading place
- `src/common/pager.py` is used by both books. It wraps every chapter in `<section class="ch">`, shows one at a time with Previous / Next, and keeps the reading place in localStorage. Every h2 after the contents must start a chapter.
- The storage key is 512 hexadecimal characters made from the fixed book name. **Never change the names in `NAME`**: readers would lose their place. The place is found by section title and line text, so new versions of the file are fine.
- Hidden chapters are `hidden`; only Ctrl+F / F3 turns them into `hidden="until-found"`. Do not use `until-found` from the start: Chrome then lays out the whole book about 2 s after loading (4-7 s without reaction).

## Grammar book

**Source of truth:** `knowledge/grammar/content/*.md`, with `template.html` and `page.html` in `assets/template/grammar/`. Programs are in `src/grammar/`.

### Audience and scope
- A1–A2 learner (JLPT N5–N4), a little B1/N3 only where marked `{{N3}}`.
- Source books: Irodori Starter, Elementary 1, Elementary 2 (never Pre-Intermediate). The lesson → section map is made by `lessons.py`.
- Goal: one complete, compact but teacher-quality consolidation for daily life and the JLPT. Not a list of fragments.

### Unit order (pedagogical, do not change without reason)
0 Foreword (**how to study first**, then what you can achieve, target learner and when to skip, CEFR ↔ JLPT, how the course is built and ordered, how to read a unit, time saved, hours) · 1 Sentence basics · 2 Nouns & です · 3 こそあど · 4 Existence, location, numbers, counters, time · 5 Verbs I (ます forms, wants, invitations) · 6 Adjectives · 7 Particles (complete system) · 8 Verb groups & all verb forms (+ how every word type plugs into patterns) · 9 て-form toolkit · 10 Requests, permission, rules, advice · 11 Plans, habits, ability, experience · 12 Giving & receiving · 13 Connecting sentences · 14 Conditionals · 15 Describing nouns, nominalising · 16 Thinking, quoting, guessing · 17 Natural conversation (んです, endings, answers) · 18 Passive, causative, keigo · 19 Extras checklist · 20 Lesson index: Irodori and Genki (generated).

### Every unit and section
- **Unit** opens with `<p class="lead">…</p>`: what the unit covers **and why the learner needs it** (real-life situation + JLPT).
- **Section** (`###`) opens, right after its `%%` reference line, with a `goal:` line: `goal: What you learn — why you need it.` (one or two sentences, plain English).
- Then a real explanation in teacher voice: meaning → how to form it → when to use it → how it differs from similar grammar → common mistake. Short paragraphs or numbered steps. Later units must be explained as fully as early ones.
- Every pattern (`pat:`) is followed by at least two `ex:` examples.
- **Every list or table of Japanese items must show examples.** A table of words/forms gets an example column (Japanese sentence/phrase + English), e.g. counters: `三つ | りんごを 三つ 買いました。 I bought three apples.`
- Each unit ends with one dialogue (`:::dlg`), 4–6 lines, consistent politeness. Dialogues render in three columns (speaker · Japanese with romaji · English); stacked on phones.
- `%%` line on every section: `%% First taught: {{S5.1}} ; Also in: {{E1-9.2}}` checked against the inventory. `{{+}}` for points not in Irodori.

- **Long phrases are taken apart.** A pattern made of several words (ようになりました, なければなりません, させていただけませんか) gets a `parts:` line first: which word means what. Say also what the phrase does *not* mean.
- **Tables are only a summary.** A unit with a grid (sentence structure, verb system, particles, こそあど, keigo) explains the idea and how to choose *before* the table.
- **One home for each topic**; other places link to it. Verb groups and ます forms: 5.1 · look-alike verbs: 8.1 · plain forms: 8.2–8.5 · 何か / 何も: 5.3, 何でも: 17.4 · adjectives and nouns in patterns: 6.11, verbs: 8.6 · まで / までに: 7.5 · Adj + の: 6.10 · clock, dates, lengths: 4.7 · counters, に with time: 4.5 · become: 6.6 (adjectives, nouns), 11.4 (verbs). Do not use the same example sentence twice.
- British spelling. Verb groups are called Godan, Ichidan, Irregular. People keep one title: Ms. Tanaka, Mr. Yamada, Ms. Hara.

### Japanese text
- **All Japanese gets furigana** (automatic). Force a reading with `漢字《かな》` when it is ambiguous (何, 日, 人, 方, 間, 中, 上手, numbers are automatic).
- **Romaji is generated automatically** by the build for every `ex:` line, `pat:` line, dialogue line and Japanese table cell. Never type romaji by hand. Check `romaji_check.tsv` after each build.
- **Every Japanese sentence has an English translation**: `ex: 日本語 // English`; dialogue `A: 日本語 // English`; in tables, an English column or `日本語 — English` in the cell.
- Use spaces between word groups (bunsetsu) in example sentences: `私は 毎朝 パンを 食べます。`
- Mark the target grammar in examples with `**…**` (red). No other emphasis inside Japanese.
- Natural, correct Japanese only; polite style unless the point is plain style. Check particles, conjugations, politeness consistency.

### Markup for explanations
- `parts: 私**は** = I (topic) | 行きます = go // I go.` → cards with the word, romaji and meaning, then the full sentence.
- `× wrong → ○ right (note)` on its own line, **one pair per line** → red and green rows. Do not put × / ○ inside a paragraph.
- `ex: A: … B: … // … — …` → one row for each speaker, also in table cells.
- Write arrows with a space on both sides, and `V-る`, `い-adj` without spaces.

### Markup (only these; nothing else, no raw HTML except the unit lead)
`## <span class="num">N.</span> Title {#uN}` · `### N.M Title {{N5}} {#sN-M}` · `%%` refs · `goal:` · `pat:` · `ex: JP // EN` · `:::tip Title` / `:::warn Title` / `:::jlpt Title` … `;;;` · `:::dlg Title` lines `A: JP // EN` … `;;;` · markdown tables · `- ` bullets · `1. ` steps · `[7.3](#s7-3)` cross-links · tags `{{N5}} {{N4}} {{N3}} {{+}}` · chips `{{S5.1}} {{E1-9.2}} {{E2-16.◆}} {{S2|label}}`.

### Layout (HTML book)
- Palette: Cloud Dancer (PANTONE 11-4201 ≈ #F0EEE9) background, Mocha Mousse (17-1230 ≈ #A47864) accents/N5 tags/unit rules, Aqua Splash (14-4812 ≈ #85CED1) highlights/N4 tags/goal boxes/romaji (darker shades for text contrast). Light mode by default with a Dark mode switch.
- Collapsible Contents sidebar (sticky on desktop, drawer on tablet/phone, current section highlighted). No contents block at the top on screen; a contents page is printed only in the PDF.
- Paragraphs use the full content width (same as tables).
- Phones (≤720 px): tables become labelled cards; tablets: tighter tables.
- Print (A4): every unit starts on a new page, contents on its own page; examples print in two columns; boxes, rows and dialogue lines never split.
- Level tag for points not in Irodori is just "Extra".
- Real ruby furigana; romaji under examples; toggles for furigana / romaji / spacing / English.

### Genki
- `genki.json` holds the grammar points of *Genki* (3rd edition, L1–L23) and the section that explains each. `build.py` makes the two Genki lists of Unit 20 and the "Genki L…" chips from it. It was made from the publisher's public syllabus, not from the pages of the book. Never copy texts or examples from *Genki*.
- The comparison of Irodori and Genki stands at the start of 20.4. Its text is `genki_compare.md`; its numbers and first tables come from `"iro"` in `genki.json` (`no` = not in Irodori, `part` = partly, with `iro_has` / `iro_adds`; missing = in both). It has no section number of its own, so the book stays at 108 sections.

### Web page and covers
- `build.py` makes a plain page; `fill.py` puts its text into `page.html` (hero, introduction and styles of the final page); `upgrade.py` turns `page.html` into the released page. Edit the texts in `content/`, the look in `page.html`.
- The styles of cards, A/B rows and ×/○ rows are in `blocks.css`; copy them also into `template.html`.
- Everything after a heading is wrapped in `.cv` (`content-visibility: auto`), so only the part near the screen is laid out. `sizes.json` holds the measured placeholder heights.
- Search (`#q`): kanji, hiragana, katakana, romaji, English and section numbers. It reads the page itself on first use.
- Examples (`.exs`) stand in two columns with one line on the left of the group and none between the columns, on the web page (one column on phones) and in the PDF.
- `web/pdf.py` takes the covers from `assets/cover/grammar/covers.pdf` (first page = front, last page = back).
- The front covers of both books carry the line UNOFFICIAL STUDY BOOK. Keep it. Both are drawn from `assets/cover/grammar/original/irodori-n5-n4-cover-A4.svg`: after a change run `src/common/cover.py` (Grammar) and `src/vocabulary/make_cover.py`.
- The cover says **108 sections** (`s0-1` to `s20-5`). If sections are added or removed, change the number in `assets/cover/grammar/` (`original/irodori-n5-n4-cover-A4.svg`, then run `src/common/cover.py`; also `template/Cover PNG exporter.html`) and in `content/00_intro.md`.

## Vocabulary book

**Source of truth:** `knowledge/vocabulary/` (`content/*.md` and `data/`), with `template.html` in `assets/template/vocabulary/`. Programs are in `src/vocabulary/`.

The Grammar rules for Japanese text apply here too: furigana, romaji and English on all Japanese, spaces between word groups, the target word in colour, plain English, light mode by default.

### Content rules
- Learner: A1–A2, JLPT N5–N4. Sources: Irodori Starter, Elementary 1, Elementary 2 (never Pre-Intermediate) and Genki I–II.
- Units are **topics**, not lessons. The lesson view is the generated index (Unit 29).
- **Two kinds of tables, never mixed**: core tables (N5, N4, a few N3) and "Good to Know" (not needed for the exam). Levels are estimates; there is no official JLPT list.
- Not only nouns: every topic also needs its verbs, adjectives, adverbs and phrases.
- Every core word has one short, natural example sentence that contains the word, with English.
- Every verb is marked Godan / Ichidan / Irregular, every adjective い / な, and shows its forms. The coloured part is what differs from the dictionary form. Forms come from `conj.py`; never type them by hand in word tables.

- "Good to Know" never repeats a core word, an inflected form of one, or another extra. `build.py` reports violations; curated removals are in `data/extra_drop.json` (`unit:word`). A word that N5–N4 needs goes into a core table instead.
- Hours saved (foreword 0.8, hero, cover) are calculated in `build.py` at 14 entries an hour. Keep the assumptions next to the numbers.

### Zoom and stroke order
- Clicking a headword or a kanji opens the zoom window (`#zm` in `template.html`); Unit 30 prints the same data. Strokes: `data/strokes.json`, made by `python strokes.py` (downloads missing characters; with the archive as argument it rebuilds all) from KanjiVG (Ulrich Apel, CC BY-SA 3.0; keep the credit in 0.3). Run it again when the build reports "no stroke order".

### Speed and search
- The page has about 160,000 elements, so everything after a heading is wrapped in `.cv` (`content-visibility: auto`): only the part near the screen is laid out. Placeholder heights are in `src/vocabulary/sizes.json`. After content or layout changes run `python sizes.py`, then `python build.py` again.
- Animate only `transform` and `opacity` of HTML elements or whole SVG layers, never shapes inside the hero SVG (that repainted the hero on every frame). Do not walk all words in script at page load; read the JSON blocks `#vd` (search data) and `#kd` (strokes) on first use.
- Search (`#q`): kanji, hiragana, katakana, romaji (any common spelling), English and conjugated forms. The data comes from `FIND` in `build.py`.
- Text width: `main` keeps half of the side space a 1060 px column would leave.

### Kanji units (12 = N5, 26 = N4)
- Source: *Basic Kanji 320* (Meguro Language Center); kanji 1-120 are N5, 121-320 are N4. **The N5 kanji stay in one unit between the N5-heavy and the N4-heavy topics (Unit 12), never at the end.** Its sentences and drawings are not copied, only the kanji list, words and short meanings.
- `data/kanji.json`: number, level, meaning, joyo readings, radical, words (a 4th value marks an extra Kanji alive example, used only when no other word shows that reading). `data/kanji_readings.json`: on/kun lists from jisho.org through github.com/gabor-kovacs/the-kanji-map. `data/radicals.json`: radical pictures of Kanji alive (CC BY 4.0) as paths: picture and old form only; the modern character is set in our font because Kanji alive's typeface images are not free.
- `kread.py` decides kun / on / special for every kanji of a word by matching the kana. Words with an undividable reading (jukujikun) are in `WHOLE`. All percentages of the reading rule (12.1) and of the map (26.1) are calculated, never typed.
- Every kanji entry: strokes, meaning, radical picture, newspaper rank, kun column, on column, special readings. Four words per column, the rest on the "+" line.
- Every word row shows its kanji as chips (`chips()`: teal = Unit 12, brown = Unit 26, outline = beyond the 320) ; the number of the word (order in the book) is only in `Word list.csv`, not in the table (the owner does not want it there). Same data in `Word list.csv`; the kanji list is `Kanji list.csv`.
- 12.1 also holds the extra rules (hiragana between kanji, sound shape, last kanji, shared sound part, small っ, h→p, rendaku). Their percentages come from `kstats()`.
- In print, 12.3 and 26.2 (the first kanji sets) start on a new page.
- No usefulness ranks or other data from sites that allow personal study only (Kanshudo, iKnow!): not in the books, the CSV files or `data/`.
- The counts of joined kanji that break the reading rule (12.1) come from `kstats()` (`K4`, `K6`).
- Keep the credits in foreword 0.3.

### Space on the page
- Examples (`.exs`) stand in two columns without a line between them. In word tables the example cell (`.xw`) is split: Japanese and romaji left, English right (PDF and screens from 1400 px). This saves about 27 A4 pages; keep it.
- The heading of the extra part is only "Good to Know", without an explanation (owner's wish). The Word column is 172 px on screen and 31.5 mm in print: 146 px / 28 mm was too narrow, 21 % too wide.

### Word line (inside `:::v Title` … `;;;`)
`word|kana (empty if the word is kana)|type|level|meaning|example|example in English`
Types: `n` noun · `1` Godan · `2` Ichidan · `3` する/来る · add `x` for no "can / let's / command / passive" (`1x`, `2x`, `3x`), `1h` honorific, `3k` 来る · `i` い-adj · `na` な-adj · `adv` · `exp` phrase · `conj` link · `pro` · `ctr` counter · `suf` ending · `q` question · `adn` before a noun. Level: `5`, `4`, `3`.
`:::extra N` … `;;;` marks where the "Good to Know" part of unit N goes. Badges in prose tables: `{{V1}} {{V2}} {{V3}} {{AI}} {{AN}} {{N5}} {{N4}} {{N3}}`.

### Readings
- Automatic. Force one with `漢字《かな》`. Whole words: `wordfix.json`. Number + counter pairs with a sound change (二日, 三階, 十分): `data/counters.json`.
- Romaji exceptions: `RFIX` in `build.py`.

### Data
- `data/irodori.json`: all entries of the three Irodori word lists. `data/genki.tsv`: Genki II J–E index, read by OCR (has errors).
- `data/genki_links.json`: word → Genki lessons. Delete it to match again (about 30 s) after adding words. Corrections by hand: `data/genki_fix.json` (replaces the lessons of a word; `[]` = not in Genki; `99` = in the index, lesson not readable, shown as **G**) and `data/irodori_fix.json` (adds lessons). A noun and its する verb share their lessons. The automatic Genki match misses words and makes false links: after deleting `genki_links.json`, check the unmatched and the doubtful rows by hand.
- 29.5 compares Irodori and Genki: text in `data/compare.md`, numbers and word lists from `compare()` in `build.py`. Core words only. If links change, the hours saved change too: run `make_cover.py` again.
- `data/extra_rules.json`: which leftover textbook words are dropped, moved to another unit, translated or added.
