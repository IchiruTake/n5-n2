# Tests of kanakit

| Folder | Tests |
|---|---|
| `cutlet/` | from [cutlet](https://github.com/polm/cutlet) 0.5.2 by Paul O'Leary McCann; only the import line is changed (MIT License, see `n5_n4/vendor/kanakit/licenses/cutlet.txt`) |
| `jaconv/` | from [jaconv](https://github.com/ikegami-yukino/jaconv) 0.5.0 by Yukino Ikegami; only the import line is changed (MIT License, see `n5_n4/vendor/kanakit/licenses/jaconv.txt`) |
| `mojimoji/` | from [mojimoji](https://github.com/studio-ousia/mojimoji) by Studio Ousia; only the import line is changed (Apache License 2.0, see `n5_n4/vendor/kanakit/licenses/mojimoji.txt`) |
| `test_same_as_original.py` | our own: `kanakit` must give the same results as the originals |

`test_same_as_original.py` needs the original packages. Without them it is skipped:

```powershell
pip install --no-deps --target n5_n4/build/originals cutlet==0.5.2 jaconv==0.5.0
```

The original `mojimoji` has no ready-made version for Python 3.13, so it is compared with a simple Python version of its rules.
