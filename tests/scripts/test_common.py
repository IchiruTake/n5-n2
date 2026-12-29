"""Page security, spare fonts, PDF lock and signature check."""
import base64
import hashlib

import finish
import fonts
import pikepdf
import pytest
import secure

PAGE = '<!DOCTYPE html>\n<meta charset="utf-8">\n<title>x</title>\n<script>let a = 1;\nlet b;</script>\n<script type="application/json">{}</script>\n'


def test_only_known_scripts_may_run():
    page = secure.add(PAGE)
    assert secure.ok(page)
    code = base64.b64encode(hashlib.sha256(b'let a = 1;\nlet b;').digest()).decode()
    assert f"script-src 'sha256-{code}';" in page
    assert "default-src 'none'" in page and 'connect-src' not in page  # it cannot send data
    assert not secure.ok(page.replace('let a = 1', 'let a = 2'))
    assert not secure.ok(page + '<script>alert(1)</script>')


def test_line_ends_do_not_matter():
    assert secure.policy(PAGE.replace('\n', '\r\n')) == secure.policy(PAGE)
    assert secure.ok(secure.add(PAGE).replace('\n', '\r\n'))


@pytest.mark.parametrize('bad', ['<b onclick="x()">x</b>', '<a href="javascript:x()">x</a>', '<script src="x.js"></script>'])
def test_unsafe_pages_are_refused(bad):
    with pytest.raises(AssertionError):
        secure.add(PAGE + bad)


def test_font_ranges():
    assert fonts.ranges({0x41, 0x42, 0x44}, set(range(0x41, 0x50))) == 'U+41-44'
    # 0x43 is used, but the font does not have it
    assert fonts.ranges({0x41, 0x42, 0x43, 0x44}, {0x41, 0x42, 0x44}) == 'U+41-42,U+44'
    assert fonts.ranges(set(), {0x41}) == ''


@pytest.fixture
def small_pdf(tmp_path):
    path = tmp_path / 'book.pdf'
    pdf = pikepdf.new()
    pdf.add_blank_page()
    pdf.save(path)
    return path


def test_archive_pdf(small_pdf, tmp_path):
    out = tmp_path / 'archive.pdf'
    finish.prepare(small_pdf, out, 'Title', True)
    with pikepdf.open(out) as pdf:
        assert not pdf.is_encrypted and pdf.open_metadata().pdfa_status == '2B'
        assert pdf.open_metadata()['dc:title'] == 'Title' and pdf.Root.Lang == 'en'


def test_locked_pdf(small_pdf, tmp_path):
    plain, out = tmp_path / 'plain.pdf', tmp_path / 'locked.pdf'
    finish.prepare(small_pdf, plain, 'Title', False)
    finish.lock(plain, out, 'owner password for this test')
    with pikepdf.open(out) as pdf:  # opens without a password
        allow = pdf.allow
        assert pdf.encryption.bits == 256
        assert allow.extract and allow.accessibility and allow.print_lowres and allow.print_highres
        assert not (allow.modify_other or allow.modify_annotation or allow.modify_form or allow.modify_assembly)


def valid(path):
    try:
        return finish.signature(path)
    except Exception:
        return False


def test_changed_pdf_is_noticed(tmp_path):
    original = finish.PDFS / 'Grammar N5-N4 (PDF-A).pdf'
    assert valid(original)
    data = bytearray(original.read_bytes())
    copy = tmp_path / 'copy.pdf'
    copy.write_bytes(data + b'\n% added later\n')
    assert not valid(copy)
    data[len(data) // 2] ^= 1
    copy.write_bytes(data)
    assert not valid(copy)
