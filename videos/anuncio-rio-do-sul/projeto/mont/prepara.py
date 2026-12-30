# separa os quadros usados de cada clipe (conformados quadro a quadro para 24 fps) e grava planos.json
import cv2, json, os, sys, subprocess
import numpy as np
import aviso
from scipy.ndimage import gaussian_filter1d
from concurrent.futures import ThreadPoolExecutor
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
M = S + 'mont/'
T = json.load(open(S + 'ui/tempo.json'))
FPS = 24
q = lambda a, b, folga=0: int(round((b - a) * FPS)) + folga
C = 'coding-on-a-laptop-rxf1hyrfkk'


def segue(arq, t0, n):
    """enquadramento que acompanha a cabeca da cliente sem trancos (posicoes medidas por rosto.py)"""
    R = np.load(M + arq)
    i = int(round((t0 - R[0, 0]) / (R[1, 0] - R[0, 0])))
    h = R[i:i + n, 1]
    h = np.pad(h, (0, n - len(h)), mode='edge')
    s = gaussian_filter1d(np.pad(h, 30, mode='reflect', reflect_type='odd'), 9)[30:-30]
    return [[k, round(float(s.mean() + (v - s.mean()) * .8 - 360), 1)] for k, v in enumerate(s)]


T0S = min(5.47, 8.05 - (T['m1'] - T['cliente']))  # termina com ela sorrindo
PL = {
    # nome: clipe, inicio (s), quadros, enquadramento, cor
    'procura': dict(clipe='a-woman-smiling-while-using-her-smartphone-5kfvzwrrni', t0=1.20, n=q(0, T['s1b'], 2), esc=1.35, x0=segue('rosto_a.npy', 1.20, q(0, T['s1b'], 2)), cor=dict(ev=1.05, wb=(1.02, 1., .97), sat=1.10, con=.20)),
    'confeiteira': dict(clipe='valentines-day-cake-a7fvwsm2ui', t0=5.30, n=q(T['s1b'], T['prisma'], 2), esc=1.35, x0=650, cor=dict(ev=.62, wb=(1.03, 1., .96), sat=1.02)),
    'design': dict(clipe='sketching-an-iphone-jvaozc3ciu', t0=6.10, n=q(T['faixas'], T['texto'], 12), esc=1.10, x0=560, faixa=dict(esc=.66, x0=250, y0=0), cor=dict(ev=.34, wb=(1., 1., 1.02), sat=.98)),
    'texto': dict(clipe='typing-on-a-laptop-keyboard-wy1qd1rw2k', t0=.20, n=q(T['faixas'], T['fotos'], 12), esc=1.10, x0=150, faixa=dict(esc=.60, x0=60, y0=330), cor=dict(ev=.02, wb=(1.01, 1., .98), sat=1.04)),
    'fotos': dict(clipe='taking-photos-of-cupcakes-zzzaw46qiu', t0=.20, n=q(T['faixas'], T['codigo'], 12), esc=1.10, x0=380, faixa=dict(esc=.60, x0=100, y0=330), cor=dict(ev=.62, wb=(1.03, 1., .96), sat=1.05)),
    'tela': dict(clipe=C, t0=2.0, n=q(T['faixas'], T['design'], 14), esc=1.0, x0=0, faixa=dict(esc=.60, x0=100, y0=190), cor=dict(ev=.42, wb=(1., 1., 1.), sat=1.10)),
    'codigo': dict(clipe='a-man-working-on-a-laptop-at-the-office-ateyvbvtie', t0=4.0, n=q(T['codigo'], T['mao'], 2), esc=1.0, x0=170, cor=dict(ev=.44, wb=(1.02, 1., .97), sat=1.03)),
    'sorriso': dict(clipe='a-woman-smiling-while-using-her-smartphone-5kfvzwrrni', t0=T0S, n=q(T['cliente'], T['m1'], 0), esc=1.35, x0=segue('rosto_b.npy', T0S, q(T['cliente'], T['m1'], 0)), cor=dict(ev=1.05, wb=(1.02, 1., .97), sat=1.10, con=.20)),
    'm1': dict(clipe='putting-frosting-on-cupcakes-pi0pedcram', t0=11.3, n=q(T['m1'], T['m2'], 2), esc=1.35, x0=656, cor=dict(ev=.60, wb=(1.04, 1., .96), sat=1.02)),
    'm2': dict(clipe='barista-gives-coffee-to-a-customer-o0v2li1o0w', t0=1.3, n=q(T['m2'], T['m3'], 2), esc=1.35, x0=464, cor=dict(ev=.16, wb=(1.03, 1., .95), sat=1.08, con=.26)),
    'm3': dict(clipe='cutting-hair-in-the-barbershop-iv8kbspqpf', t0=13.6, n=q(T['m3'], T['m4'], 2), esc=1.35, x0=790, cor=dict(ev=.45, wb=(1.01, 1., .98), sat=1.0)),
    'm4': dict(clipe='chef-cooking-in-a-restaurant-d7i8bxpc5k', t0=4.7, n=q(T['m4'], T['preco'], 12), esc=1.35, x0=840, cor=dict(ev=.40, wb=(1.02, 1., .97), sat=1.05, con=.20)),
    'prisma': dict(n=q(T['prisma'], T['faixas'], 18)),
    'mao': dict(n=q(T['mao'], T['cliente'], 0), x0=803., toque=57, cor=dict(ev=.55, wb=(1., 1., 1.), sat=1.04, con=.18)),
}
# o toque real do polegar acontece no quadro 57 da filmagem: o resto da cena mostra a conversa abrindo
PL['mao']['ini'] = 57 - 24  # o toque cai 1 s depois do corte, na batida da trilha


def um(k):
    p = PL[k]
    if 'clipe' not in p:
        return k + ' ' + str(p['n'])
    d = f'{M}cache/{k}'
    os.makedirs(d, exist_ok=True)
    marca = f"{p['clipe']}|{p['t0']:.3f}" + ('|sem aviso' if k == 'fotos' else '')
    if os.path.exists(d + '/marca.txt') and open(d + '/marca.txt').read() == marca and os.path.exists(f"{d}/{p['n'] - 1:04d}.jpg"):
        return f'{k} pronto {p["n"]}'
    v = cv2.VideoCapture(f"{S}clipes/{p['clipe']}.mp4")
    f = v.get(cv2.CAP_PROP_FPS)
    passo = max(1, int(round(f / FPS))) if f > 40 else 1
    a = int(round(p['t0'] * f))
    v.set(cv2.CAP_PROP_POS_FRAMES, a)
    grava = lambda i, x: cv2.imwrite(f'{d}/{i:04d}.jpg', x, [cv2.IMWRITE_JPEG_QUALITY, 98, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    u, Q = None, []
    for i in range(p['n']):
        ok, im = v.read()
        for _ in range(passo - 1):
            v.read()
        if ok:
            u = im
        elif u is None:
            return k + ' SEM QUADRO'
        if k == 'fotos':
            Q.append(u)
        else:
            grava(i, u)
    if Q:  # a camera do celular filmado mostra um aviso em ingles: sai quadro a quadro
        for i, x in enumerate(aviso.limpa(Q)[0]):
            grava(i, x)
    open(d + '/marca.txt', 'w').write(marca)
    return f"{k} {p['n']} quadros a partir de {p['t0']:.2f}s (fonte {f:.2f} fps)"


json.dump(PL, open(M + 'planos.json', 'w'), indent=1)
with ThreadPoolExecutor(3) as e:
    for r in e.map(um, PL):
        print(r, flush=True)
