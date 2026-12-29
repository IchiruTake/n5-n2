"""Build kanakit for Windows and Linux: the same source always gives the same files, byte for byte.

    pip install --group wheels                                 (in the root of the repository)
    python n5_n4/vendor/build_wheels.py            build both wheels into wheel/
    python n5_n4/vendor/build_wheels.py --check    build them again and compare them with wheel/

Works on Windows and Linux, and always builds for both. Everything that could change the result is fixed: Cython and the
compiler (Zig) in pyproject.toml, the Python headers below. The wheels have no dates and are not compressed.
"""
import base64
import hashlib
import io
import os
import subprocess
import sys
import tarfile
import tempfile
import tomllib
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / 'kanakit'
ROOT = SOURCE.parents[2]
WHEELS = ROOT / 'wheel'
CACHE = ROOT / 'n5_n4/build/headers'
PYTHON = 'cp313'
FLAGS = ['-O3', '-DNDEBUG', '-g0', '-s', '-shared', '-fno-sanitize=all', '-fvisibility=hidden', '-I.']

# name: (wheel tag, ending of the module, compiler options, Python headers: address, SHA-256, folders to take)
SYSTEMS = {
    'windows': ('win_amd64', '.cp313-win_amd64.pyd',
                ['-target', 'x86_64-windows-gnu', 'libs/python313.lib'],
                'https://api.nuget.org/v3-flatcontainer/python/3.13.17/python.3.13.17.nupkg',
                'dce409744b088f94c6e37ba41f8100c384c27e029e843237364c602d30d475e5',
                {'tools/include/': 'include/', 'tools/libs/': 'libs/'}),
    'linux': ('manylinux2014_x86_64.manylinux_2_17_x86_64', '.cpython-313-x86_64-linux-gnu.so',
              ['-target', 'x86_64-linux-gnu.2.17', '-fPIC'],
              'https://github.com/astral-sh/python-build-standalone/releases/download/20261215/'
              'cpython-3.13.18%2B20261215-x86_64-unknown-linux-gnu-install_only_stripped.tar.gz',
              'ff74eb4cbfedf13968cb04545b4626bbcd1c05bf976f7dbaa625cb5143ef44b7',
              {'python/include/python3.13/': 'include/'}),
}


def headers(system):
    """Folder with the Python headers for this system, downloaded once."""
    *_, url, sha256, folders = SYSTEMS[system]
    target = CACHE / f'{system}-{sha256[:12]}'
    if target.exists():
        return target
    with urllib.request.urlopen(url, timeout=120) as answer:
        data = answer.read()
    if hashlib.sha256(data).hexdigest() != sha256:
        sys.exit(f'wrong checksum: {url}')
    if url.endswith('.nupkg'):
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            files = {n: archive.read(n) for n in archive.namelist() if n.startswith(tuple(folders))}
    else:
        with tarfile.open(fileobj=io.BytesIO(data)) as archive:
            files = {m.name: archive.extractfile(m).read() for m in archive if m.isfile() and m.name.startswith(tuple(folders))}
    CACHE.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=CACHE) as tmp:
        for name, content in files.items():
            old = next(f for f in folders if name.startswith(f))
            path = Path(tmp, 'new', folders[old] + name.removeprefix(old))
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        os.replace(Path(tmp, 'new'), target)
    return target


def text(path):
    return path.read_bytes().replace(b'\r\n', b'\n')


def compile_module(system, tmp):
    """The compiled module. Short relative names only, so that no path of this computer gets into it."""
    for source in (SOURCE / 'kanakit').glob('*.p[yx][xi]'):
        (tmp / source.name).write_bytes(text(source))
    subprocess.run([sys.executable, '-m', 'cython', '-3', '--module-name', 'kanakit._kanakit', '_kanakit.pyx', '-o', '_kanakit.c'], cwd=tmp, check=True)
    folder = headers(system)
    options = [str(folder / o) if o.startswith('libs/') else o for o in SYSTEMS[system][2]]
    out = f'_kanakit{SYSTEMS[system][1]}'
    subprocess.run([sys.executable, '-m', 'ziglang', 'cc', '_kanakit.c', '-o', out, *FLAGS, '-I', str(folder / 'include'), *options],
                   cwd=tmp, check=True)
    return out, (tmp / out).read_bytes()


def wheel(system):
    """(file name, bytes) of the wheel for one system."""
    project = tomllib.loads((SOURCE / 'pyproject.toml').read_text(encoding='utf-8'))['project']
    tag = f'{PYTHON}-{PYTHON}-{SYSTEMS[system][0]}'
    dist = f'kanakit-{project["version"]}'
    files = {f'kanakit/{p.name}': text(p) for pattern in ('*.py', '*.tsv') for p in (SOURCE / 'kanakit').glob(pattern)}
    licences = sorted(SOURCE.glob('licenses/*.txt'))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        name, code = compile_module(system, Path(tmp))
    files[f'kanakit/{name}'] = code
    meta = ['Metadata-Version: 2.4', 'Name: kanakit', f'Version: {project["version"]}', f'Summary: {project["description"]}',
            f'License-Expression: {project["license"]}', *(f'License-File: licenses/{p.name}' for p in licences), f'Requires-Python: {project["requires-python"]}']
    meta += [f'Author: {a["name"]}' for a in project['authors']]
    meta += [f'Project-URL: {k}, {v}' for k, v in project['urls'].items()]
    meta += [f'Requires-Dist: {d}' for d in project.get('dependencies', [])]
    files[f'{dist}.dist-info/METADATA'] = ('\n'.join(meta) + '\n').encode()
    tags = ''.join(f'Tag: {PYTHON}-{PYTHON}-{t}\n' for t in SYSTEMS[system][0].split('.'))
    files[f'{dist}.dist-info/WHEEL'] = f'Wheel-Version: 1.0\nGenerator: build_wheels.py\nRoot-Is-Purelib: false\n{tags}'.encode()
    if scripts := project.get('scripts'):
        files[f'{dist}.dist-info/entry_points.txt'] = ('[console_scripts]\n' + ''.join(f'{k} = {v}\n' for k, v in scripts.items())).encode()
    files |= {f'{dist}.dist-info/licenses/licenses/{p.name}': text(p) for p in licences}
    record = ''.join(f'{n},sha256={base64.urlsafe_b64encode(hashlib.sha256(c).digest()).rstrip(b"=").decode()},{len(c)}\n'
                     for n, c in sorted(files.items()))
    files[f'{dist}.dist-info/RECORD'] = (record + f'{dist}.dist-info/RECORD,,\n').encode()
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_STORED) as archive:
        for name in sorted(files, key=lambda n: ('.dist-info/' in n, n)):
            entry = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            entry.create_system, entry.external_attr = 3, 0o100644 << 16
            archive.writestr(entry, files[name])
    return f'{dist}-{tag}.whl', out.getvalue()


def main(check):
    for system in SYSTEMS:
        headers(system)
    with ThreadPoolExecutor() as pool:
        built = dict(pool.map(wheel, SYSTEMS))
    WHEELS.mkdir(exist_ok=True)
    there = {p.name: p.read_bytes() for p in WHEELS.glob('*.whl')}
    good = True
    for name in sorted(built.keys() | there.keys()):
        same = built.get(name) == there.get(name)
        good &= same
        state = 'same' if same else 'not built from this source' if name not in built else 'new' if name not in there else 'different'
        print(f'{state:10} {hashlib.sha256(built.get(name, b"")).hexdigest()[:16]} {name}')
        if not check and not same:
            (WHEELS / name).write_bytes(built[name]) if name in built else (WHEELS / name).unlink()
    return good or not check


if __name__ == '__main__':
    if sys.argv[1:] not in ([], ['--check']):
        sys.exit(__doc__)
    sys.exit(not main(bool(sys.argv[1:])))
