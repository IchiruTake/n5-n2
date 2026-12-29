# Web pages

Each book is **one HTML file**. A reader can download it, open it without internet and keep it. Only the fonts are separate files.

## Speed

The Vocabulary page has about 173,000 elements. A browser needs several seconds to lay out all of them, so it never has to:

| Method | Effect |
|---|---|
| `content-visibility: auto` | the browser lays out only the parts near the screen |
| Measured heights (`sizes.json`) | the scroll bar does not jump, because the browser knows the size of the other parts |
| One chapter at a time | all other chapters are hidden |
| Data blocks read on first use | search words and strokes cost nothing while the page loads |

After larger changes, measure the heights again with `sizes.py`. The build reports how many parts have no measured height.

## Search

The search accepts kanji, hiragana, katakana, romaji, English and section numbers. In Vocabulary it also finds a word by its forms, so 食べて finds 食べる.

The browser's own search (Ctrl+F) works as well: the page then opens the hidden chapters for it. Do not open them from the start. Chrome would lay out the whole book and stop reacting for several seconds.

## Reading place

[pager.py](../n5_n4/src/common/pager.py) saves the place in the browser (`localStorage`). It remembers the title of the section and the text of the line, not a number, so the place is still found in a newer version of the book.

The name under which the place is saved depends only on the fixed name of the book. **Never change it**, or all readers lose their place.

## Fonts

1. The page asks **Google Fonts** first. It is fast, and many readers already have the fonts.
2. If that fails, the browser takes the files in `release/html/fonts/`. They hold only the characters that the books use.
3. Without both, the page uses the fonts of the device.

[fonts.py](../n5_n4/src/common/fonts.py) makes the spare files from Google's font repository, or from `assets/font/` if the download fails. Run it when the books have new characters.

## Security

[secure.py](../n5_n4/src/common/secure.py) writes a Content-Security-Policy into each page:

- Only the scripts of the book run. The policy names each one by its SHA-256 hash, so a changed or added script does not start.
- The page cannot send data, submit forms or load scripts from other servers.
- From the internet it may load only its fonts.

This has consequences for changes:

- `secure.add()` must be the **last** step of the build. Any later change to a script breaks its hash.
- `onclick="…"`, `javascript:` links and scripts from other servers are not possible. The build stops if it finds one.
- Text that a reader types must go through `esc()` before the page shows it.

There is no tracking, no account and no cookie. Settings and reading place stay in the browser.

## Print

The PDF is printed from the same page. The print styles start each unit on a new page, keep examples and dialogues in one piece, and show everything that is hidden on screen.
