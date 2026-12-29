"""Last step: turn the printed books into the PDF files of release/pdf/, and sign all files of release/.
python src/common/finish.py grammar vocabulary   (one or both; needs the private key in secret/ and the internet for the timestamp)
    build/<book>/book.pdf -> <Book> N5-N4.pdf          the main file: signed, and encrypted, so that changing it needs the owner password
                          -> <Book> N5-N4 (PDF-A).pdf  PDF/A-2b for archives: signed, not encrypted (PDF/A forbids it); any change breaks the signature
    release/SHA256SUMS and SHA256SUMS.sig              checksums of all files, signed with the same key (this protects the web pages)
python src/common/finish.py --sums               only the checksums, after a change of a web page
python src/common/finish.py --check              check everything in release/ (needs no key)"""
import hashlib, logging, sys, warnings
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parents[0]))
from paths import ASSETS, BASE, BUILD, HTML, PDFS, RELEASE
import secure
warnings.filterwarnings('ignore'); logging.disable(logging.CRITICAL)
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
import pikepdf
from pikepdf import Array, Dictionary, Name
SECRET = BASE.parent/'secret'; CERT = ASSETS/'certificate/signing-certificate.cer'
TITLE = {'grammar': 'Irodori N5-N4 Grammar Book', 'vocabulary': 'Irodori & Genki N5-N4 Vocabulary Book'}
TSA = ['http://timestamp.digicert.com', 'http://timestamp.sectigo.com']  # free; they get only the SHA-256 of the signature, never the book
LICENCE = 'https://creativecommons.org/licenses/by-nc-nd/4.0/'
SUMS, SIG = RELEASE/'SHA256SUMS', RELEASE/'SHA256SUMS.sig'
def prepare(src, dst, title, archive):
    from PIL import ImageCms
    with pikepdf.open(src) as d:
        # signature fields that came along with a cover page of an older signed book
        for p in d.pages:
            if '/Annots' in p: p.Annots = d.make_indirect(Array([a for a in p.Annots if a.get('/Subtype') != Name.Widget]))
        if '/AcroForm' in d.Root: del d.Root.AcroForm
        # "Identity" is the default of PDF, but PDF/A wants it written down
        for o in d.objects:
            if isinstance(o, Dictionary) and o.get('/Subtype') == Name.CIDFontType2 and '/CIDToGIDMap' not in o: o.CIDToGIDMap = Name.Identity
        icc = d.make_stream(ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()); icc.N = 3
        d.Root.OutputIntents = Array([d.make_indirect(Dictionary(Type=Name.OutputIntent, S=Name.GTS_PDFA1, OutputConditionIdentifier='sRGB IEC61966-2.1', Info='sRGB IEC61966-2.1', DestOutputProfile=icc))])
        d.Root.Lang = 'en'
        with d.open_metadata(set_pikepdf_as_editor=False) as m:
            if archive: m['pdfaid:part'] = '2'; m['pdfaid:conformance'] = 'B'
            m['dc:title'] = title; m['dc:rights'] = f'Own parts: CC BY-NC-ND 4.0, {LICENCE}. Works of others in the book keep their own terms.'; m['xmpRights:Marked'] = 'True'; m['xmpRights:WebStatement'] = LICENCE
        d.remove_unreferenced_resources(); d.save(dst, min_version='1.7')
def lock(src, dst, owner):
    """Free: open, print, copy text, screen readers. Not without the owner password: edit, comment, fill in forms, insert / delete / rotate pages."""
    from pyhanko.pdf_utils.crypt.permissions import StandardPermissions as P
    from pyhanko.pdf_utils.reader import PdfFileReader
    from pyhanko.pdf_utils.writer import copy_into_new_writer
    with open(src, 'rb') as f, open(dst, 'wb') as o:
        w = copy_into_new_writer(PdfFileReader(f, strict=False))
        w.encrypt(owner, '', pdf_mac=False, perms=P.ALLOW_PRINTING | P.ALLOW_HIGH_QUALITY_PRINTING | P.ALLOW_CONTENT_EXTRACTION | P.ALLOW_ASSISTIVE_TECHNOLOGY | P.TOLERATE_MISSING_PDF_MAC); w.write(o)
def sign(src, dst, owner=None):
    from pyhanko.pdf_utils.incremental_writer import IncrementalPdfFileWriter
    from pyhanko.sign import fields, signers
    from pyhanko.sign.timestamps import HTTPTimeStamper
    import sign_pdf
    s = signers.SimpleSigner.load_pkcs12(str(SECRET/'key.p12'), passphrase=sign_pdf.keys()[0].encode()); tmp = BUILD/'signed.tmp'
    meta = signers.PdfSignatureMetadata(field_name='Signature', name=sign_pdf.NAME, reason='Original file. Reading and printing are allowed, changes are not.', certify=True, docmdp_permissions=fields.MDPPerm.NO_CHANGES, md_algorithm='sha256', subfilter=fields.SigSeedSubFilter.PADES)
    for u in TSA:
        try:
            with open(src, 'rb') as f, open(tmp, 'wb') as o:
                w = IncrementalPdfFileWriter(f)
                if owner: w.encrypt(owner)
                signers.PdfSigner(meta, signer=s, timestamper=HTTPTimeStamper(u, timeout=20)).sign_pdf(w, output=o)
        except Exception as e: print('no timestamp from', u, repr(e)[:120]); continue
        try: tmp.replace(dst)
        except PermissionError: sys.exit(f'{dst.name} is open in another program: close it and start again')
        print('signed', dst.name, 'timestamp', u); return
    sys.exit('no timestamp service answered; nothing was changed for ' + dst.name)
def sums(): return ''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(RELEASE).as_posix()}\n' for p in sorted(RELEASE.rglob('*'), key=lambda p: p.relative_to(RELEASE).as_posix()) if p.is_file() and p not in (SUMS, SIG))
def write_sums():
    from cryptography.hazmat.primitives.serialization import pkcs12
    import sign_pdf
    key = pkcs12.load_key_and_certificates((SECRET/'key.p12').read_bytes(), sign_pdf.keys()[0].encode())[0]
    SUMS.write_text(sums(), encoding='utf-8', newline='\n'); SIG.write_bytes(key.sign(SUMS.read_bytes(), padding.PKCS1v15(), hashes.SHA256()))
def signature(p):
    from asn1crypto import x509 as ax
    from pyhanko.pdf_utils.reader import PdfFileReader
    from pyhanko.sign.validation import validate_pdf_signature
    from pyhanko_certvalidator import ValidationContext
    import certifi, re, base64
    roots = [ax.Certificate.load(base64.b64decode(x)) for x in re.findall('-----BEGIN CERTIFICATE-----(.*?)-----END', open(certifi.where(), encoding='utf-8').read(), re.S)]
    with open(p, 'rb') as f:
        r = PdfFileReader(f, strict=False)
        if r.encrypted: r.decrypt(b'')
        g = r.embedded_signatures
        if len(g) != 1: return False
        s = validate_pdf_signature(g[0], ValidationContext(trust_roots=[ax.Certificate.load(CERT.read_bytes())]), ts_validation_context=ValidationContext(trust_roots=roots)); ts = s.timestamp_validity
        return bool(ts and ts.valid and ts.intact and ts.trusted and s.bottom_line and s.coverage.name == 'ENTIRE_FILE' and s.docmdp_ok)
def check():
    res = []
    for b in TITLE:
        n = f'{b.capitalize()} N5-N4'; lock, main = PDFS/f'{n}.pdf', PDFS/f'{n} (PDF-A).pdf'
        res += [(main.name, 'signature and timestamp', signature(main)), (lock.name, 'signature and timestamp', signature(lock))]
        with pikepdf.open(main) as d: res.append((main.name, 'marked as PDF/A-2b, no encryption', not d.is_encrypted and d.open_metadata().pdfa_status == '2B'))
        with pikepdf.open(lock) as d: res.append((lock.name, 'AES-256, no changes allowed', d.encryption.bits == 256 and not d.allow.modify_other and not d.allow.modify_annotation and not d.allow.modify_assembly and d.allow.extract and d.allow.print_highres))
    for p in (*HTML.values(), RELEASE/'index.html'): res.append((p.name, 'security policy', secure.ok(p.read_bytes().decode('utf-8'))))
    res.append(('SHA256SUMS', 'matches the files', SUMS.read_text(encoding='utf-8') == sums()))
    try: x509.load_der_x509_certificate(CERT.read_bytes()).public_key().verify(SIG.read_bytes(), SUMS.read_bytes(), padding.PKCS1v15(), hashes.SHA256()); good = True
    except Exception: good = False
    res.append(('SHA256SUMS', 'signature', good))
    for n, w, r in res: print('ok  ' if r else 'FAIL', n, '|', w)
    return all(r for *_, r in res)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['--check']: sys.exit(not check())
    if not a or a != ['--sums'] and set(a) - set(TITLE): sys.exit(__doc__)
    if not (SECRET/'key.p12').exists(): sys.exit('no private key in secret/: only the owner can sign')
    sys.path.insert(0, str(SECRET))
    for b in a if a != ['--sums'] else []:
        n = f'{b.capitalize()} N5-N4'; w = BUILD/b
        prepare(w/'book.pdf', w/'archive.pdf', TITLE[b], True); sign(w/'archive.pdf', PDFS/f'{n} (PDF-A).pdf')
        import sign_pdf; own = sign_pdf.keys()[1]
        prepare(w/'book.pdf', w/'plain.pdf', TITLE[b], False); lock(w/'plain.pdf', w/'locked.pdf', own); sign(w/'locked.pdf', PDFS/f'{n}.pdf', own)
    write_sums(); sys.exit(not check())
