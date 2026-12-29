# Overview

The project makes two books for JLPT N5–N4, *Grammar* and *Vocabulary*. Each book exists as a web page, a PDF and a PDF/A. All three come from the same text files.

```text
knowledge/  (text and data)  ─┐
                              ├─►  src/  ─►  release/html/  ─►  Chrome  ─►  build/  ─►  finish.py  ─►  release/pdf/
assets/  (templates, fonts)  ─┘    (build)   (web pages)       (print)     (PDF)      (lock, sign)
```

## Folders

| Folder | Holds | In Git |
|---|---|:-:|
| `release/` | the finished books, which are also the website | ✓ |
| `n5_n4/knowledge/` | what the books teach: chapters, word data, kanji data | ✓ |
| `n5_n4/assets/` | templates, covers, icons, fonts, the public certificate | ✓ |
| `n5_n4/src/` | the programs | ✓ |
| `n5_n4/vendor/kanakit/` | our romaji tools: `cutlet`, `jaconv` and `mojimoji` as one Cython module | ✓ |
| `wheel/` | `kanakit`, compiled for Windows and Linux | ✓ |
| `tests/` | tests of the romaji tools and of our own programs | ✓ |
| `docs/` | this documentation | ✓ |
| `n5_n4/build/` | working files; can be deleted at any time | |
| `books/` | textbooks, only on the owner's computer | **never** |
| `secret/` | signing key and passwords, only on the owner's computer | **never** |

[paths.py](../n5_n4/src/common/paths.py) defines the folders for all programs.

## Programs

Both books use `src/common/`. After a change there, build and check both.

| Program in `src/common/` | Does |
|---|---|
| `romaji.py` | writes the romaji, see [Furigana and romaji](japanese-text.md) |
| `romaji_check.py` | compares the romaji of a finished page with its furigana |
| `notes.py` | adds the disclaimer, the thank-you page and the references |
| `pager.py` | shows one chapter at a time and remembers the reading place |
| `fonts.py` | makes the spare fonts |
| `secure.py` | adds the security policy to a page |
| `site.py` | makes the start page, the 404 page and the licence page |
| `finish.py` | makes, signs and checks the final files |
| `make_icons.py` | draws the icons |
| `cover.py` | draws the front cover of Grammar and gives `make_cover.py` its tools |

| Step | Grammar | Vocabulary |
|---|---|---|
| Text → page | `build.py`, `web/fill.py`, `web/upgrade.py` | `build.py` |
| Measure heights | `web/sizes.py` | `sizes.py` |
| Cover | `cover.py` in `src/common/` | `make_cover.py` |
| Page → PDF | `web/pdf.py` | `pdf.py`, `bookmarks.py` |
| Helpers | `lessons.py` (lesson index), `shot3.py` (screenshots) | `conj.py` (verb and adjective forms), `kread.py` (reading of each kanji), `strokes.py` (stroke order), `jp.py` (furigana) |

The Grammar page has three steps because its design is a finished page of its own, `page.html`: `build.py` makes the text, `fill.py` puts it into the design, `upgrade.py` adds search and speed.

The commands are in [n5_n4/README.md](../n5_n4/README.md#change-a-book).

## Packages

[pyproject.toml](../pyproject.toml) has two profiles:

| Profile | For | Install in the root of the repository |
|---|---|---|
| `release` | building, signing and publishing the books | `pip install --group release --find-links wheel` |
| `dev` | the same, plus the tests and the tools that build `wheel/` | `pip install --group dev --find-links wheel` |

`--group` needs pip 25.1 or newer. With uv, use `uv sync` for `dev`, or `uv sync --only-group release`.

All versions are fixed, so that every computer builds the same pages.
