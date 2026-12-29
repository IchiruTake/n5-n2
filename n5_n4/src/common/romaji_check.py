"""Check every Japanese / romaji pair of the finished page: python romaji_check.py index.html
Writes romaji_pairs.tsv (section, kana, romaji) with the pairs whose romaji does not match the furigana,
and prints how many pairs were compared. は, へ and を may be particles (wa, e, o)."""
import sys,re,collections,json
from bs4 import BeautifulSoup, NavigableString
from kanakit import Cutlet
src=sys.argv[1]; name="this book"
s=BeautifulSoup(open(src,encoding='utf-8').read(),'lxml')
kc=Cutlet()
SK={'ro','en','ty','lv','vb','no'}
def walk(c,ka,su):
    if isinstance(c,NavigableString): ka.append(str(c)); su.append(str(c)); return
    if c.name in('script','style','svg','rp','small'): return
    cl=c.get('class') or []
    if SK&set(cl): return
    if c.name=='ruby':
        ka.append(''.join(x.get_text() for x in c.find_all('rt')))
        su.append(''.join(str(x) for x in c.children if isinstance(x,NavigableString))); return
    if c.name=='br': ka.append(' '); su.append(' ')
    for x in c.children: walk(x,ka,su)
rows=[]
for r in s.select('.ro'):
    nodes=[]
    for p in r.previous_siblings:
        if not isinstance(p,NavigableString) and 'ro' in (p.get('class') or []): break
        nodes.append(p)
    ka,su=[],[]
    for p in reversed(nodes): walk(p,ka,su)
    ka=re.sub(r'\s+',' ',''.join(ka)).strip(); su=re.sub(r'\s+',' ',''.join(su)).strip()
    rows.append((su,ka,r.get_text().strip(),(r.find_previous(['h3','h2']) or {}).get('id','')))
rows=list(dict.fromkeys(rows))
n=lambda x:re.sub(r'[^a-z]','',x.lower())
def hira(k): return ''.join(chr(ord(c)-96) if 'ァ'<=c<='ヶ' else c for c in k)
def k2(k): return n(''.join(kc.map_kana(p) for p in re.findall('[ぁ-ゖー]+',k)))
def same(k,r):
    r=n(r); k=re.sub('[^ぁ-ゖー]','',hira(k)).replace('を','お')
    if k2(k)==r: return 1
    rx=''.join('(?:ha|wa)' if p=='は' else '(?:he|e)' if p=='へ' else re.escape(k2(p)) for p in re.split('(は|へ)',k))
    return bool(re.fullmatch(rx,r))
def strip(k,r):
    for t in re.findall('[A-Za-z]+',k): r=re.sub(r'(?i)(?<![a-z])'+re.escape(t)+r'(?![a-z])','',r,count=1)
    return r
bad=[x for x in rows if not same(x[1],x[2]) and not same(x[1],strip(x[1],x[2]))]
open('romaji_pairs.tsv','w',encoding='utf-8').write(''.join(f'{i}\t{k}\t{r}\n' for j,k,r,i in bad))
print(name,len(rows),'distinct pairs; reading differs',len(bad))
