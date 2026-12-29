# cython: language_level=3
"""The one compiled module of kanakit. What all three parts use is here; each part has its own file."""
import pathlib
import re
import sys
import unicodedata
import warnings
from dataclasses import dataclass

import fugashi

from . import rules as _r
from .conv_table import (H2HK_TABLE, H2K_TABLE, H2Z_A, H2Z_AD, H2Z_AK, H2Z_ALL, H2Z_D, H2Z_DK, H2Z_K, HEP2KANA,
                         K2H_TABLE, KANA2HEP, SMALL_KANA2NORMAL_KANA,
                         Z2H_A, Z2H_AD, Z2H_AK, Z2H_ALL, Z2H_D, Z2H_DK, Z2H_K)
from .mapping import HEPBURN, KUNREISHIKI, NIHONSHIKI, add_dakuten

cimport cython
from cpython.mem cimport PyMem_Calloc, PyMem_Free, PyMem_Malloc, PyMem_Realloc
from libc.stdint cimport uint16_t, uint32_t
from libc.string cimport memset

cdef extern from "Python.h":
    int PyUnicode_1BYTE_KIND
    int PyUnicode_2BYTE_KIND
    int PyUnicode_4BYTE_KIND
    int PyUnicode_KIND(object)
    void* PyUnicode_DATA(object)
    Py_ssize_t PyUnicode_GET_LENGTH(object)
    str PyUnicode_FromKindAndData(int, const void*, Py_ssize_t)
    Py_UCS4* PyUnicode_AsUCS4(object, Py_UCS4*, Py_ssize_t, int) except NULL

ctypedef unsigned char uchar

ctypedef fused char_in:
    uchar
    uint16_t
    uint32_t

cdef enum:
    BMP = 0x10000
    HALF_KANA = 0xFF61   # first half-width kana
    TEN = 0xFF9E         # ﾞ, followed by ﾟ

# kana with a mark: one full-width character, two half-width characters
_MARKED = (('ガギグゲゴザジズゼゾダヂヅデドバビブベボヴ', 'ｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾊﾋﾌﾍﾎｳ', 'ﾞ'),
           ('パピプペポ', 'ﾊﾋﾌﾍﾎ', 'ﾟ'))
cdef uint16_t joined[2][64]  # [mark][half-width kana] -> full-width kana with that mark, or 0


cdef inline int option(bint ascii, bint digit, bint kana) noexcept:
    """The number of the table for these options."""
    return (4 if ascii else 0) | (2 if digit else 0) | (1 if kana else 0)


include "mojimoji.pxi"
include "jaconv.pxi"
include "cutlet.pxi"

del _MARKED
