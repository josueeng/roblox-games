# Nitidez da fala sem inventar pele: leva a textura fina da foto (em 2x) para cada quadro do vídeo, guiada por fluxo óptico.
# uso: detalhe.py a.mp4 b.mp4 ...   (entrada em fala/bruto, saída em fala/)
import sys, os, time, subprocess as sp, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import grade_local
AQ = os.path.dirname(os.path.abspath(__file__)); cv2.setNumThreads(int(os.environ.get('T', '1')))
def borra(x, s): return cv2.GaussianBlur(x, (0, 0), s)
def sem_grade(q, passo=8, r0=6, r1=9, r2=16, tol=1.6):   # tira a grade do decodificador (período de 8 px e harmônicos): só o que passa da vizinhança de cada ponto do espectro
    h, w = q.shape[:2]; f = np.fft.rfft2(q.astype('f4'), axes=(0, 1)); m = np.abs(f).mean(2) + 1e-3; pu, pv = h // passo, w // passo; tirou = 0.
    for u in range(0, h, pu):
        for v in range(0, w // 2 + 1, pv):
            if u == 0 and v == 0: continue
            ys = (np.arange(-r2, r2 + 1) + u) % h; xs = np.arange(max(0, v - r2), min(w // 2, v + r2) + 1); B = m[np.ix_(ys, xs)]; dy = np.arange(-r2, r2 + 1)[:, None]; dx = (xs - v)[None]; d = np.hypot(dy, dx)
            ref = np.maximum(np.median(B[(d > r1)]), np.maximum(np.median(B[:, np.abs(dx[0]) > r1], axis=1, keepdims=True), np.median(B[np.abs(dy[:, 0]) > r1], axis=0, keepdims=True)))
            g = np.minimum(1, tol * ref / B); s = np.clip((r1 - d) / (r1 - r0), 0, 1); g = 1 - (1 - g) * s; tirou += float((B ** 2 * (1 - g ** 2)).sum()); f[np.ix_(ys, xs)] *= g[..., None]
    return np.clip(np.fft.irfft2(f, s=(h, w), axes=(0, 1)) + .5, 0, 255).astype('u1'), (2 * tirou) ** .5 / (h * w)
class Textura:
    def __init__(s, alta, lado=1024):   # alta: recorte da foto em alta (BGR)
        s.L = lado; A = cv2.resize(alta, (lado, lado), interpolation=cv2.INTER_AREA if alta.shape[0] > lado else cv2.INTER_CUBIC).astype('f4'); s.k = lado / 512; s.b = cv2.resize(alta, (512, 512), interpolation=cv2.INTER_AREA); s.g = cv2.cvtColor(s.b, cv2.COLOR_BGR2GRAY)
        s.sg = 2.0 * s.k; s.fino = A - borra(A, s.sg); s.d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); s.d.setFinestScale(1); s.d.setVariationalRefinementIterations(5); s.X, s.Y = np.meshgrid(np.arange(lado, dtype='f4'), np.arange(lado, dtype='f4')); s.fl = None; s.c = None; s.base = s.b.astype('f4'); s.x, s.y = np.meshgrid(np.arange(512, dtype='f4'), np.arange(512, dtype='f4'))
    def quadro(s, q, forca=1.0):
        q = sem_grade(q)[0]
        g = cv2.cvtColor(q, cv2.COLOR_BGR2GRAY); f = s.d.calc(g, s.g, s.fl.copy() if s.fl is not None else None); s.fl = f; f = cv2.GaussianBlur(f, (0, 0), 2.0)
        w = cv2.remap(s.base, s.x + f[..., 0], s.y + f[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); r = np.abs(borra(w, 1.6) - borra(q.astype('f4'), 1.6)).max(2); r = borra(r, 3.0)
        gx = np.abs(cv2.Sobel(f[..., 0], cv2.CV_32F, 1, 0, scale=.125)) + np.abs(cv2.Sobel(f[..., 1], cv2.CV_32F, 0, 1, scale=.125)); c = np.clip(1.35 - r / 14., 0, 1) * np.clip(1.4 - borra(gx, 2.0) / .22, 0, 1); c = borra(c.astype('f4'), 2.0); s.c = c if s.c is None else .5 * s.c + .5 * c; c = s.c   # sem piscar entre quadros
        L = s.L; F = cv2.resize(f, (L, L), interpolation=cv2.INTER_LINEAR) * s.k; C = cv2.resize(c, (L, L), interpolation=cv2.INTER_LINEAR)[..., None] * forca; U = cv2.resize(q, (L, L), interpolation=cv2.INTER_CUBIC).astype('f4'); lo = borra(U, s.sg); hi = U - lo; t = cv2.remap(s.fino, s.X + F[..., 0], s.Y + F[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        return np.clip(lo + t * C + hi * 1.35 * (1 - C) + .5, 0, 255).astype('u1'), c
def grava(o, lado):
    return sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{lado}x{lado}', '-r', '25', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '10', '-pix_fmt', 'yuv444p', o], stdin=sp.PIPE)
def faz(f, alta, o, lado=1024):
    t = time.time(); c = cv2.VideoCapture(f); N = int(c.get(7)); X = Textura(alta, lado); e = grava(o + '.tmp.mp4', lado)
    Q = []
    while True:
        ok, q = c.read()
        if not ok: break
        Q.append(q)
    G = grade_local.quais(Q)   # emenda dos blocos: tira a grade só nesses quadros, por região
    for i, q in enumerate(Q): e.stdin.write(X.quadro(grade_local.limpa(q) if i in G else q)[0].tobytes())
    e.stdin.close(); assert e.wait() == 0; os.replace(o + '.tmp.mp4', o); print(os.path.basename(o), N, 'grade em', G, '%.0fs (%.2fs por quadro)' % (time.time() - t, (time.time() - t) / max(1, N)), flush=True)
if __name__ == '__main__':
    sys.path.insert(0, AQ); from placas import PLACAS
    for f in sys.argv[1:]:
        o = f.replace('/bruto/', '/')
        if os.path.exists(o): continue
        n = max((k for k in PLACAS if '_' + k + '_' in '_' + os.path.basename(f)), key=len); x, y, l = (2 * v for v in PLACAS[n]['corte']); faz(f, cv2.imread(f'{AQ}/imagens/{n}_2x.png')[y:y + l, x:x + l], o)
    print('DETALHE_OK')
