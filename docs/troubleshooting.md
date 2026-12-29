# Problems and solutions

## Installing

| Problem | Reason and solution |
|---|---|
| `UnicodeDecodeError: 'charmap' codec …` | Windows does not use UTF-8. Run `$env:PYTHONUTF8 = 1` in the same window |
| `no such option: --group` | pip is too old. Run `python -m pip install --upgrade pip` (25.1 or newer) |
| `No matching distribution found for kanakit==1.0+n5n2` | `--find-links wheel` is missing, you are not in the root of the repository, or it is not Python 3.13 on a 64-bit PC |
| `cannot open file 'python313t.lib'` when you compile a package | the Python installation is set to its "free-threaded" version. Repair or reinstall Python 3.13. `build_wheels.py` is not affected, because it uses its own headers |

## Building

| Message | Meaning |
|---|---|
| `verb group differs from Irodori: いる 2 vs [1]` | harmless: 要る and いる are different verbs |
| `leftover markup` or `missing anchors` is not empty | a typing mistake in a chapter, or a link to a section that does not exist |
| `… without measured height` is not 0 | run `sizes.py`, then build again |
| `no stroke order` | run `python src/vocabulary/strokes.py`, then build again |
| `not allowed by the policy` | the page has an `onclick`, a `javascript:` link or an outside script, see [Web pages](web-pages.md#security) |
| A Grammar change does not appear | run all three steps: `build.py`, `fill.py`, `upgrade.py` |
| Chrome is not found | the programs expect it in `C:/Program Files/Google/Chrome/`. Change `CHROME` in [paths.py](../n5_n4/src/common/paths.py) |

## Signing and checking

| Message | Meaning |
|---|---|
| `no private key in secret/` | only the owner can sign. Send your change without new PDFs and checksums. The tests stay red until the owner has signed the files |
| `no timestamp service answered` | no internet, or both services are down. Try again later; the old PDF was not changed |
| `FAIL SHA256SUMS \| matches the files` | a file in `release/` changed. After a build, run `python src/common/finish.py --sums` |
| `FAIL … \| signature and timestamp` | the PDF changed after signing. Take it from Git again, or make it new with `finish.py` |

## Checks on GitHub

| Job is red | Solution |
|---|---|
| Books match their source | build both books and the start page, run `finish.py --sums`, and commit `release/` too |
| Wheels match their source | the source in `n5_n4/vendor/` changed, but `wheel/` did not: run `build_wheels.py` |
| No private files in Git | remove the file from Git **and** from its history. If it was a key or a password, replace it: it is no longer secret |
