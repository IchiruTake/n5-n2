"""Conjugation engine. Every form = (stem, stem kana, changed part, changed kana); the changed part is what gets highlighted."""
G = {'う':'わいえおう','く':'かきけこく','ぐ':'がぎげごぐ','す':'さしせそす','つ':'たちてとつ','ぬ':'なにねのぬ','ぶ':'ばびべぼぶ','む':'まみめもむ','る':'らりれろる'}
TE = {'う':'って','つ':'って','る':'って','む':'んで','ぶ':'んで','ぬ':'んで','く':'いて','ぐ':'いで','す':'して'}
VF = ['ます','ない','て','た','can',"let's",'ば','command','passive','causative']
def verb(w, k, T):
    """dict form name -> (stem, stem_kana, tail, tail_kana) or None"""
    nov = T.endswith('x') or T == '1h'
    if T in ('3','3x'):
        s, sk = w[:-2], k[:-2]
        t = dict(zip(VF, ['します','しない','して','した','できる','しよう','すれば','しろ','される','させる']))
    elif T == '3k':
        s, sk = w[:-2], k[:-2]
        f = dict(zip(VF, ['ます','ない','て','た','られる','よう','れば','い','られる','させる']))
        r = dict(zip(VF, 'きこききここくこここ'))
        h = w[-2]
        return {n: (s, sk, h+f[n], r[n]+f[n]) for n in VF}
    elif T in ('2','2x'):
        s, sk = w[:-1], k[:-1]
        t = dict(zip(VF, ['ます','ない','て','た','られる','よう','れば','ろ','られる','させる']))
        if k == 'くれる': t['command'] = ''
    else:
        e = k[-1]; a,i,ee,o,u = G[e]; s, sk = w[:-1], k[:-1]
        te = TE[e]
        if k.endswith('いく') and w.endswith('行く'): te = 'って'
        t = dict(zip(VF, [i+'ます', a+'ない', te, te[:-1]+('だ' if te[-1]=='で' else 'た'), ee+'る', o+'う', ee+'ば', ee, a+'れる', a+'せる']))
        if T == '1h': t['ます'] = 'います'; t['command'] = 'い'
        if k == 'ある': return {**{n:(s,sk,v,v) for n,v in t.items()}, 'ない':('','','ない','ない'), 'can':None, "let's":None, 'command':None, 'passive':None, 'causative':None}
    out = {n: (s, sk, v, v) for n, v in t.items()}
    if nov:
        for n in ('can', "let's", 'command', 'passive', 'causative'): out[n] = None
        if T == '1h': out['command'] = (s, sk, 'い', 'い')
    return out
AF = ['+ noun','not','was',"wasn't",'and','adverb','if']
def adj(w, k, T):
    if T == 'i':
        if k.endswith('いい') and k != 'かわいい':
            s, sk, y = w[:-2], k[:-2], 'よ'
        else: s, sk, y = w[:-1], k[:-1], ''
        d = {n:(s,sk,y+v,y+v) for n,v in zip(AF[1:], ['くない','かった','くなかった','くて','く','ければ'])}
        return {'+ noun': (w, k, '', ''), **d}
    return {n:(w,k,v,v) for n,v in zip(AF, ['な','じゃない','だった','じゃなかった','で','に','なら'])}
if __name__ == '__main__':
    def j(f): return '—' if f is None else f[1]+'['+f[3]+']'
    for a in [('書く','かく','1'),('泳ぐ','およぐ','1'),('話す','はなす','1'),('待つ','まつ','1'),('死ぬ','しぬ','1x'),('呼ぶ','よぶ','1'),('飲む','のむ','1'),('会う','あう','1'),('帰る','かえる','1'),('行く','いく','1'),('食べる','たべる','2'),('する','する','3'),('来る','くる','3k'),('くださる','くださる','1h'),('ある','ある','1x')]:
        print(a[0], ' '.join(j(f) for f in verb(*a).values()))
    for a in [('高い','たかい','i'),('いい','いい','i'),('かっこいい','かっこいい','i'),('かわいい','かわいい','i'),('静か','しずか','na')]:
        print(a[0], ' '.join(j(f) for f in adj(*a).values()))
