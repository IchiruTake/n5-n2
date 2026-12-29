# N5–N4 books

Grammar and vocabulary for JLPT N5–N4 (CEFR A1–A2), built from *Irodori* and compared with *Genki*. All Japanese has furigana, romaji and an English translation.

| Book | Contents |
|---|---|
| **Grammar** | 21 units, 108 sections, a dialogue in each unit, lesson index for *Irodori* and *Genki* |
| **Vocabulary** | 1,820 core words by topic, each with an example sentence, and 320 kanji with stroke order |

## Finished files

They are in [`release/`](../release/) in the root of the repository. That folder is also the website: `index.html` is its start page.

| File | Use it for |
|---|---|
| `html/… N5-N4.html` | Studying on a computer or phone |
| `pdf/… N5-N4.pdf` | Reading and printing. Locked: changing it needs a password |
| `pdf/… N5-N4 (PDF-A).pdf` | Long-term archives (PDF/A-2b). Not locked, because PDF/A forbids it; the signature shows every change |
| `SHA256SUMS`, `SHA256SUMS.sig` | Checking that all files are the originals |

Keep the folder `html/fonts/` next to the web pages: they use it when Google Fonts cannot be reached.

To check all files at once, install the tools (see *Setup*) and run this in `n5_n4`:

```powershell
python src/common/finish.py --check
```

## Folders

```text
n5_n4/
├── knowledge/    what the books teach
│   ├── grammar/      chapters, Genki comparison, research notes
│   ├── vocabulary/   chapters, word list, kanji list, data
│   └── shared/       lesson index
├── assets/       templates, covers, icons, fonts, screenshots, public certificate
├── src/          Python programs
│   ├── common/       for both books
│   ├── grammar/
│   └── vocabulary/
├── vendor/       kanakit: cutlet, jaconv and mojimoji as one Cython module
└── CLAUDE.md     rules for writing and layout
```

The packages are in [pyproject.toml](../pyproject.toml). How everything fits together: [docs/](../docs/README.md).

## Setup

You need Windows, Python 3.13 and Google Chrome. In PowerShell, from the root of the repository:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
$env:PYTHONUTF8 = 1
python -m pip install --upgrade pip
pip install --group release --find-links wheel
cd n5_n4
```

[`kanakit`](../docs/romaji-tools.md) makes the romaji. It comes ready-made in `../wheel/`, so you need no compiler.

To change a program, install `dev` instead of `release`, and run `pytest` in the root of the repository. See [Tests and releases](../docs/tests-and-releases.md).

## Change a book

Read [CLAUDE.md](CLAUDE.md) first. Edit the chapters in `knowledge/<book>/content/`, then build in `n5_n4`:

**1. Web page**

```powershell
# Grammar
python src/grammar/build.py
python src/grammar/web/fill.py
python src/grammar/web/upgrade.py

# Vocabulary
python src/vocabulary/build.py
```

If the books have new characters, also run `python src/common/fonts.py` and build the pages again. It pulls the fonts from Google Fonts, or uses `assets/font/` if that fails.

**2. Page heights** (only after larger changes; they keep scrolling smooth)

```powershell
# Grammar
python src/grammar/web/sizes.py
python src/grammar/web/upgrade.py

# Vocabulary
python src/vocabulary/sizes.py
python src/vocabulary/build.py
```

**3. PDF**

```powershell
# Grammar (cover.py only if the cover drawing changed)
python src/common/cover.py
python src/grammar/web/pdf.py

# Vocabulary (make_cover.py only if the number of words changed)
python src/vocabulary/make_cover.py
python src/vocabulary/pdf.py
python src/vocabulary/bookmarks.py
```

**4. Start page, signature, timestamp and checksums** (needs the owner's key in `secret/` and the internet)

```powershell
python src/common/site.py
python src/common/finish.py grammar vocabulary
```

## Security

- **PDF:** reading, printing and copying text are free. Editing, comments, forms and page changes are blocked (AES-256). Some programs ignore this lock, but then the signature breaks.
- **Timestamp:** DigiCert (or Sectigo) confirms when the PDF was signed. The service gets only a hash, never the book.
- **Web page:** only the scripts that belong to the book can run. The page cannot send data anywhere. It loads only its fonts from Google Fonts, or from `html/fonts/` if that fails.
- **Your reading place and settings** stay in your browser.

## GitHub workflows

| Workflow | Runs | Does |
|---|---|---|
| **Check** | on every push to `main` and every pull request | runs all tests on Windows and Linux, rebuilds the web pages and `wheel/` and compares them, checks signatures and checksums, tests PDF/A with veraPDF, looks for private files. One result for all: **All tests passed** |
| **Website** | only when you start it by hand | runs *Check*, then publishes `release/` on GitHub Pages |
| **Release** | on a tag such as `n5-n4-v1.0` | runs *Check*. Only if every test passes, it prepares a draft release with all files for you to publish |
