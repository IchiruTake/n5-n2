"""The published files, the lists, the README files and pyproject.toml must fit together."""
import csv
import re
import subprocess
import tomllib
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

import finish
import pytest

ROOT = Path(__file__).resolve().parents[2]
N5_N4 = ROOT / 'n5_n4'
README = (ROOT / 'README.md').read_text(encoding='utf-8')


def rows(name):
    with open(N5_N4 / 'knowledge/vocabulary' / name, encoding='utf-8-sig', newline='') as file:
        return list(csv.DictReader(file))


def test_published_files(capsys):
    assert finish.check(), capsys.readouterr().out


def test_word_list():
    words = rows('Word list.csv')
    assert [int(w['No.']) for w in words] == list(range(1, len(words) + 1))
    assert all(w['Word'] and w['Reading'] and w['Meaning'] and w['Example'] and w['Example (English)'] for w in words)
    level = Counter(w['Level (estimate)'] for w in words)
    assert f'**{len(words):,}** ({level["N5"]} N5, {level["N4"]:,} N4, {level["N3"]} N3)' in README


def test_kanji_list():
    kanji = rows('Kanji list.csv')
    assert len({k['Kanji'] for k in kanji}) == len(kanji)
    level = Counter(k['Level (Basic Kanji)'] for k in kanji)
    assert f'**{len(kanji)}** ({level["N5"]} N5, {level["N4"]} N4)' in README


def anchors(path):
    headings = re.findall(r'^#+ (.+)$', path.read_text(encoding='utf-8'), re.M)
    return {re.sub(r'[^\w\- ]', '', h.lower()).replace(' ', '-') for h in headings}


DOCUMENTS = ['README.md', 'LICENSE-CONTENT.md', 'n5_n4/README.md', 'n5_n4/CLAUDE.md', 'tests/vendor/README.md']
DOCUMENTS += [p.relative_to(ROOT).as_posix() for p in sorted((ROOT / 'docs').rglob('*.md'))]


@pytest.mark.parametrize('name', DOCUMENTS)
def test_links_in_documents(name):
    path = ROOT / name
    text = re.sub(r'```.*?```|`[^`\n]+`', '', path.read_text(encoding='utf-8'), flags=re.S)
    links = re.findall(r'\]\(((?:[^()\s]|\([^()]*\))+)\)', text) + re.findall(r'(?:href|src)="([^"]+)"', text)
    for link in links:
        if link.startswith(('http://', 'https://')):
            continue
        file, _, anchor = unquote(link).partition('#')
        target = path.parent / file if file else path
        assert target.exists(), link
        assert not anchor or target.suffix != '.md' or anchor in anchors(target), link


class Links(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.links, self.ids = [], set()
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key == 'id':
                self.ids.add(value)
            elif key in ('href', 'src') and value:
                self.links.append(value)


@pytest.mark.parametrize('name', ['index.html', '404.html', 'licenses/index.html', 'html/Grammar N5-N4.html', 'html/Vocabulary N5-N4.html'])
def test_links_on_the_website(name):
    path = ROOT / 'release' / name
    page = Links(path.read_text(encoding='utf-8'))
    broken = []
    for link in set(page.links):
        if re.match(r'https?:|data:|mailto:', link):
            continue
        file, _, anchor = unquote(link).partition('#')
        base = ROOT / 'release' if file.startswith('/') else path.parent
        if file and not (base / file.lstrip('/')).exists() or not file and anchor and anchor not in page.ids:
            broken.append(link)
    assert not broken


def groups():
    return tomllib.loads((ROOT / 'pyproject.toml').read_text(encoding='utf-8'))['dependency-groups']


def test_every_version_is_fixed():
    packages = [p for group in groups().values() for p in group if isinstance(p, str)]
    assert packages and not [p for p in packages if not re.fullmatch(r'[\w-]+==[\w.+]+', p)]


def test_wheels_fit_pyproject():
    project = tomllib.loads((N5_N4 / 'vendor/kanakit/pyproject.toml').read_text(encoding='utf-8'))['project']
    assert f'kanakit=={project["version"]}' in groups()['release']
    wheels = sorted(p.name for p in (ROOT / 'wheel').glob('*.whl'))
    assert wheels == [f'kanakit-{project["version"]}-cp313-cp313-{s}.whl' for s in ('manylinux2014_x86_64.manylinux_2_17_x86_64', 'win_amd64')]


def test_no_private_files_in_git():
    files = subprocess.run(['git', 'ls-files', '-z', '--cached', '--others', '--exclude-standard'], cwd=ROOT, capture_output=True, check=True).stdout.decode().split('\0')
    assert not [f for f in files if re.search(r'^(books|secret)/|\.(p12|pfx|key)$|password.*\.txt$', f, re.I)]
