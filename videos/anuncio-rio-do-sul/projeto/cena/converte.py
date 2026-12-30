# prisma: preenche os quadros intermediarios pelo movimento e limpa a cintilacao do vidro usando os vizinhos
# uso: converte.py [ultimo] [primeiro]  -> fim/%04d.npy (RGB linear, meia precisao)
import os, sys, numpy as np, cv2
from lexr import le_rgb
cv2.setNumThreads(2)
D = os.path.dirname(os.path.abspath(__file__)); ULT = int(sys.argv[1]) if len(sys.argv) > 1 else 95
INI = int(sys.argv[2]) if len(sys.argv) > 2 else 0
os.makedirs(D + '/fim', exist_ok=True)
PASTA = os.environ.get('PASTA', 'exr')
tem = {q for q in range(0, 110) if os.path.exists(f'{D}/{PASTA}/{q:04d}.exr')}
X = {q: np.maximum(le_rgb(f'{D}/{PASTA}/{q:04d}.exr'), 0) for q in sorted(tem) if INI - 3 <= q <= ULT + 3}
tom = lambda x: (x / (x + .35)) ** (1 / 2.2)
h, w = X[min(X)].shape[:2]
gx, gy = np.meshgrid(np.arange(w, dtype='f4'), np.arange(h, dtype='f4'))
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(1)
cin = lambda x: (np.clip(tom(x) @ np.array([.3, .59, .11], 'f4'), 0, 1) * 255).astype('u1')
G = {q: cin(x) for q, x in X.items()}
leva = lambda x, f, k: cv2.remap(x, gx + f[..., 0] * k, gy + f[..., 1] * k, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
suave = lambda f: cv2.GaussianBlur(f, (0, 0), 2.)
# quadros intermediarios
novos = 0
for q in range(max(INI - 2, 0), ULT + 3):
    if q in X or q - 1 not in X or q + 1 not in X: continue
    a, b = X[q - 1], X[q + 1]
    F = suave(dis.calc(G[q - 1], G[q + 1], None)); B = suave(dis.calc(G[q + 1], G[q - 1], None))
    ia, ib = leva(a, B, .5), leva(b, F, .5)  # cada vizinho anda meio caminho
    X[q] = np.maximum((ia + ib) * .5, 0); G[q] = cin(X[q]); novos += 1
# limpeza no tempo: media com os vizinhos alinhados, so onde eles concordam
som = 0
for q in range(INI, ULT + 1):
    if q not in X: print('falta', q); continue
    s, p = tom(X[q]) * 1., np.ones((h, w, 1), 'f4'); r = s.copy()
    # enquanto a fresta de luz anda (quadros 14 a 31), so os vizinhos colados ajudam
    for d, k in ((-1, .6), (1, .6)) if 13 <= q <= 32 else ((-1, .9), (1, .9), (-2, .6), (2, .6)):
        if q + d not in X: continue
        F = suave(dis.calc(G[q], G[q + d], None)); v = tom(np.maximum(leva(X[q + d], F, 1.), 0))
        e = cv2.GaussianBlur(np.abs(v - r).max(-1), (0, 0), 1.5)[..., None]
        m = k * np.exp(-(e / .045) ** 2); s += v * m; p += m
    o = np.clip(s / p, 0, .9995); o = o ** 2.2; o = .35 * o / (1 - o)
    np.save(f'{D}/fim/{q:04d}.npy', o.astype('f2')); som += 1
print('CONVERTIDO', som, 'intermediarios', novos)
