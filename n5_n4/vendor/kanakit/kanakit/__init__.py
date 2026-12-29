"""Romaji, kana and character width for Japanese text: cutlet, jaconv and mojimoji in one compiled module.

    from kanakit import Cutlet
    from kanakit import cutlet, jaconv, mojimoji    # the functions of each original
"""
from . import cutlet, jaconv, mojimoji
from .cutlet import Cutlet

__all__ = ['Cutlet', 'cutlet', 'jaconv', 'mojimoji']
