# divide os quadros 3D da mesa em cinco trabalhos: camera lenta com mais amostras, camera rapida com menos
import json, glob, numpy as np, geo as g
T = json.load(open('../filme/tempo.json'))
U = max(int(f[-8:-4]) for f in glob.glob('luz/*.npz'))
q = lambda n: dict(n=n, e=float(g.anda(n / 24, T)), e2=float(g.anda((n + .5) / 24, T)), luz='luz/%04d.npz' % min(n, U))
a, b, lento, rapido = round(T['mesa'] * 24), round(T['faz'] * 24), [], []
for n in range(a, b + 1):
    k = q(n)
    c = [g.proj(g.Mt(k[x]), g.cantos_cel()) for x in ('e', 'e2')]
    if n != b:
        (lento if np.abs(c[0] - c[1]).max() < 12 else rapido).append(k)
J = lambda o, larg, am, Q, **x: json.dump(dict(dict(larg=larg, am=am, amb=.42, sol=2.6, quadros=Q), **x), open(o, 'w'))
J('f_a.json', 1080, 56, lento[::2] + [q(b)], semente=1)
J('f_b.json', 1080, 56, lento[1::2], semente=1)
J('f_c.json', 720, 30, rapido[::2])
J('f_d.json', 720, 30, rapido[1::2])
J('f_e.json', 1080, 110, [dict(n=900, e=0., e2=0., luz='luz/%04d.npz' % U)], amb=.90, sol=2.2, semente=1, ceu=.75)
