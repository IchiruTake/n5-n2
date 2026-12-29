# Tests and releases

## Run the tests

In the root of the repository, in PowerShell:

```powershell
$env:PYTHONUTF8 = 1
pip install --group dev --find-links wheel
pip install --no-deps --target n5_n4/build/originals cutlet==0.5.2 jaconv==0.5.0
pytest
```

This takes about a minute. The third line gets the original packages to compare with; without them, that comparison is skipped.

| Folder | Tests |
|---|---|
| [tests/vendor/](../tests/vendor/README.md) | `kanakit`: the original tests of `cutlet`, `jaconv` and `mojimoji`, and a comparison with the originals |
| `tests/scripts/` | our own programs and the published files |

| File in `tests/scripts/` | Checks |
|---|---|
| `test_romaji.py` | furigana, romaji and counters, in both books |
| `test_conjugation.py` | the forms of verbs and adjectives |
| `test_common.py` | page security, spare fonts, PDF lock, PDF/A; that a changed PDF is noticed |
| `test_repository.py` | signatures and checksums, word and kanji lists, numbers in the README, all links in documents and on the website, fixed versions in `pyproject.toml` that fit `wheel/`, no private files in Git |

For a program change, add a test here. For a wrong reading, add the sentence to `test_romaji.py`.

## Checks on GitHub

[check.yml](../.github/workflows/check.yml) runs for every pull request and every push to `main`:

| Job | Checks |
|---|---|
| No private files in Git | no textbooks, keys or passwords |
| Tests | `tests/vendor` and `tests/scripts`, on Windows and Linux |
| Wheels match their source | builds `wheel/` again on Windows and Linux and compares every byte |
| Books match their source | builds both books and the start page, and compares them with `release/` |
| PDF/A-2b | tests the archive copies with veraPDF |
| **All tests passed** | green only if every job above is green |

A pull request shows **All tests passed** at the bottom. GitHub blocks the merge only if this check is required. The owner sets this once:

1. Open **Settings › Rules › Rulesets** and create a branch ruleset for `main`.
2. Turn on **Require a pull request before merging**.
3. Turn on **Require status checks to pass** and add **All tests passed**. GitHub offers the name after the workflow has run once.

## Publish a version

1. Build, look at the pages and the PDFs, and run `finish.py`: see [n5_n4/README.md](../n5_n4/README.md#change-a-book).
2. Merge the change into `main`, with **All tests passed** green.
3. Set a tag on `main`:

   ```powershell
   git tag n5-n4-v1.0
   git push origin n5-n4-v1.0
   ```
4. [release.yml](../.github/workflows/release.yml) runs all checks again. Only if every one passes, it makes a **draft** release with all books in one zip file.
5. Read the draft on GitHub and publish it.

For the website, start **Website** by hand under *Actions*. It runs the same checks, then publishes `release/` on GitHub Pages. First set **Settings › Pages › Source** to *GitHub Actions*.

> [!WARNING]
> Before the repository, a release or the website becomes public, read [LICENSE-CONTENT.md](../LICENSE-CONTENT.md#works-of-other-people). The usefulness data allows personal study only, and the *Genki* index and the kanji selection belong to their publishers. The licence of this project does not cover them.
