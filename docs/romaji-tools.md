# Romaji tools: kanakit

`kanakit` turns Japanese into romaji and converts between kinds of characters. It joins three libraries, `cutlet`, `jaconv` and `mojimoji`, rewritten in Cython as **one compiled module**: the same functions and the same results, but faster.

| Part | Original | Does | Source |
|---|---|---|---|
| `kanakit.cutlet` | [cutlet](https://github.com/polm/cutlet) 0.5.2, Paul O'Leary McCann, MIT | Japanese → romaji | [cutlet.pxi](../n5_n4/vendor/kanakit/kanakit/cutlet.pxi) |
| `kanakit.jaconv` | [jaconv](https://github.com/ikegami-yukino/jaconv) 0.5.0, Yukino Ikegami, MIT | hiragana ↔ katakana, full ↔ half width | [jaconv.pxi](../n5_n4/vendor/kanakit/kanakit/jaconv.pxi) |
| `kanakit.mojimoji` | [mojimoji](https://github.com/studio-ousia/mojimoji) 0.0.13, Studio Ousia, Apache 2.0 | full ↔ half width | [mojimoji.pxi](../n5_n4/vendor/kanakit/kanakit/mojimoji.pxi) |

```python
from kanakit import Cutlet, jaconv, mojimoji

Cutlet().romaji('学校へ行きます。')    # Gakkou e ikimasu.
jaconv.kata2hira('マミサン')          # まみさん
mojimoji.zen_to_han('ＡＢＣ')         # ABC
```

The three parts keep their own names, because some functions do nearly the same with small differences.

**Why our own?** The original `mojimoji` has no ready-made file for Python 3.13 on Windows, so installing it needed a C compiler. With `wheel/`, nobody needs one.

**`kanakit` is not on PyPI**, and does not need to be: pip takes it from `wheel/`. The ending `+n5n2` in its version is protection. PyPI does not accept such versions, so nobody can publish another package that pip would take instead.

## How it is built

[_kanakit.pyx](../n5_n4/vendor/kanakit/kanakit/_kanakit.pyx) holds what all parts share, and includes the three `.pxi` files. The compiler sees one program, so it runs once for each system, and `cutlet` calls the other two directly.

## Speed

Measured on one Windows computer, Python 3.13:

| Task | Original | `kanakit` | |
|---|---|---|---|
| `cutlet`: romaji of 8,253 lines of the books | 1.38 s | 0.42 s | 3 × |
| `cutlet`: one short sentence | 29 µs | 9 µs | 3 × |
| `jaconv`: hiragana ↔ katakana, short word | 0.50 µs | 0.09 µs | 6 × |
| `jaconv`: half → full width, short word | 1.6 µs | 0.10 µs | 17 × |
| `jaconv`: kana → romaji, short word | 6.2 µs | 0.7 µs | 9 × |
| `jaconv.normalize`, short word | 1.9 µs | 1.2 µs | 1.5 × |
| `jaconv.normalize`, 10,000 letters | 1.0 ms | 1.0 ms | the same |

About half of the remaining `cutlet` time is the analyser MeCab, which was already compiled.

**What this means for the books:** little. A Vocabulary build takes several seconds, and most of it is other work. The real gain is the easy installation.

What makes it faster:

- **`jaconv`, `mojimoji`:** a table gives the result for each character directly. The program reads the text once, and writes into memory of the right size.
- **`cutlet`:** it reads the dictionary entry of a word only the first time the word appears.

## Reproducible wheels

`wheel/` has one file for each system: 64-bit Windows and Linux (glibc 2.17 or newer). **The same source always gives the same bytes**, on Windows and on Linux. So anyone can prove that the files in `wheel/` really come from the source in this repository.

[build_wheels.py](../n5_n4/vendor/build_wheels.py) fixes everything that could change the result:

| Fixed | How |
|---|---|
| Cython and compiler | exact versions in `pyproject.toml`; the compiler is Zig, installed by pip, and it builds for both systems on any computer |
| Python headers | fixed downloads, checked with SHA-256 |
| Paths of the computer | only short names go to the compiler |
| Dates, order, line ends | always 1980, sorted, LF |
| Compression | none, because it can differ between versions |

In the root of the repository:

```powershell
pip install --group wheels
python n5_n4/vendor/build_wheels.py            # build both files
python n5_n4/vendor/build_wheels.py --check    # build again and compare every byte
```

The first run takes longer, because Zig prepares its system files.

## Change kanakit

1. Edit it in `n5_n4/vendor/kanakit/`.
2. Give it a new version in its `pyproject.toml`, for example `1.1+n5n2`. Write the same version into the root `pyproject.toml`.
3. Run `build_wheels.py`. It also deletes the old files in `wheel/`.
4. Install and test:

   ```powershell
   pip install --group dev --find-links wheel
   pytest tests/vendor
   ```
5. Build both books. The pages must not change, unless you wanted it.

**Other systems** (macOS, ARM) need a C compiler: `pip install ./n5_n4/vendor/kanakit`. This was not tested.
