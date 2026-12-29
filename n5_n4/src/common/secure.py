"""Content-Security-Policy for the two web pages: add(page) -> page.
Only the scripts that are in the page when it is built may run (each one is named by its SHA-256 hash). The page cannot send data, load other scripts,
open plug-ins or submit forms; from the internet it may load only its fonts; pictures and spare fonts come from the folder of the book. Call it last: any later change to a script breaks its hash."""
import base64, hashlib, re
SCRIPT = re.compile(r'<script([^>]*)>(.*?)</script>', re.S)
def policy(page):
    # a browser reads CRLF as LF, so the hash is made from LF
    code = [m[2].replace('\r\n', '\n') for m in SCRIPT.finditer(page) if 'application/json' not in m[1]]
    no = "'none'"; h = ' '.join(sorted({"'sha256-" + base64.b64encode(hashlib.sha256(c.encode()).digest()).decode() + "'" for c in code}))
    return f"default-src 'none'; script-src {h or no}; style-src 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com 'self' file:; img-src data: 'self' file:; base-uri 'none'; form-action 'none'"
def meta(page): return f'<meta http-equiv="Content-Security-Policy" content="{policy(page)}">\n<meta name="referrer" content="no-referrer">\n'
def add(page):
    bad = re.findall(r'<[a-z][^<>]*\son[a-z]+=|javascript:|<script[^>]*\ssrc=', SCRIPT.sub(lambda m: f'<script{m[1]}></script>', page))
    assert not bad, ('not allowed by the policy', bad[:3])
    m = re.search(r'<meta charset="utf-8"\s*/?>\n?', page, re.I); assert m and '<script' not in page[:m.end()] and 'Content-Security-Policy' not in page
    return page[:m.end()] + meta(page) + page[m.end():]
def ok(page): return meta(page) in page.replace('\r\n', '\n')
