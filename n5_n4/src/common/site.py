"""Start page and other small files of the website folder release/: index.html, 404.html, covers, licences. Run it before finish.py."""
import hashlib, shutil
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parents[0]))
from paths import ASSETS, BASE, COVER, RELEASE, TEMPLATE
import fonts, markdown, secure
def fingerprint(): h = hashlib.sha256((ASSETS/'certificate/signing-certificate.cer').read_bytes()).hexdigest().upper(); return ':'.join(h[i:i+2] for i in range(0, 64, 2))
if __name__ == '__main__':
    for n in ('index', '404'):
        t = (TEMPLATE/f'site/{n}.html').read_text(encoding='utf-8').replace('<!--FINGERPRINT-->', fingerprint())
        (RELEASE/f'{n}.html').write_text(secure.add(fonts.face(t, 'html/') if n == 'index' else t), encoding='utf-8', newline='\n')
    (RELEASE/'covers').mkdir(exist_ok=True); (RELEASE/'licenses').mkdir(exist_ok=True)
    for b in ('grammar', 'vocabulary'): shutil.copyfile(COVER/b/'cover-small.jpg', RELEASE/f'covers/{b}.jpg')
    for f in (BASE.parent/'LICENSES').iterdir(): (RELEASE/'licenses'/f.name).write_bytes(f.read_bytes().replace(b'\r\n', b'\n'))
    text = markdown.markdown((BASE.parent/'LICENSE-CONTENT.md').read_text(encoding='utf-8').replace('](LICENSES/', ']('), extensions=['tables'])
    (RELEASE/'licenses/index.html').write_text(secure.add((TEMPLATE/'site/licenses.html').read_text(encoding='utf-8').replace('<!--TEXT-->', text)), encoding='utf-8', newline='\n')
    shutil.copyfile(ASSETS/'certificate/signing-certificate.cer', RELEASE/'signing-certificate.cer'); print('site', fingerprint())
