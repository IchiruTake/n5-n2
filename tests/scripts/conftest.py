import importlib
import sys
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[2] / 'n5_n4/src'
sys.path.insert(0, str(SRC / 'common'))


@pytest.fixture(scope='module', params=['grammar', 'vocabulary'])
def romaji(request):
    """romaji.py as each book uses it: with the furigana of that book."""
    names = 'romaji', 'jp', 'build'
    for name in names:
        sys.modules.pop(name, None)
    sys.path.insert(0, str(SRC / request.param))
    importlib.invalidate_caches()
    yield importlib.import_module('romaji')
    sys.path.remove(str(SRC / request.param))
    for name in names:
        sys.modules.pop(name, None)
