"""Builds _kanakit.pyx as an optimised release version for any 64-bit PC (no debug data, no CPU-specific code)."""
import sys

from Cython.Build import cythonize
from setuptools import Extension, setup

if sys.platform == 'win32':
    compile_args, link_args = ['/O2', '/GL', '/DNDEBUG'], ['/LTCG', '/OPT:REF', '/OPT:ICF']
else:
    compile_args, link_args = ['-O3', '-DNDEBUG', '-g0', '-fvisibility=hidden'], ['-Wl,-s'] if sys.platform == 'linux' else []

setup(ext_modules=cythonize([Extension('kanakit._kanakit', ['kanakit/_kanakit.pyx'], extra_compile_args=compile_args,
                                       extra_link_args=link_args)], build_dir='build'))
