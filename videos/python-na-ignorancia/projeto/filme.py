# Montador. uso: filme.py N saida.mp4 [quadro_ini quadro_fim]   |   filme.py N folha.jpg t1 t2 t3 ...  (quadros soltos para revisar)
import sys, os, json, math, subprocess as sp, functools, numpy as np, cv2
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
from quadro import lousa, folheto, letreiro, mini, fonte, COR, Image, ImageDraw, ImageFilter
from placas import PLACAS
cv2.setNumThreads(int(os.environ.get('T', '1')))
W, H, FPS = 1080, 1920, 25
suave = lambda x: 0. if x <= 0 else 1. if x >= 1 else x * x * (3 - 2 * x)
def mola(t, f=2.6, z=.32):   # resposta de mola amortecida: 0 -> 1 com balanço
    if t <= 0: return 0.
    w = 2 * math.pi * f; wd = w * math.sqrt(1 - z * z); return 1 - math.exp(-z * w * t) * (math.cos(wd * t) + z * w / wd * math.sin(wd * t))
def mao(t, s):   # câmera na mão: soma de ondas lentas, em pixels e graus
    f = lambda a, b, c: math.sin(2 * math.pi * a * t + b * s) * c
    return (f(.31, 1.7, 3.6) + f(.73, 2.9, 1.7) + f(1.9, .7, .45), f(.27, 2.3, 3.0) + f(.67, 1.1, 1.7) + f(2.1, 3.1, .45), f(.23, 1.3, .13) + f(.59, 2.1, .07))
# --------------------------------------------------------------------------------------------- placas (cenário + pessoa)
class Placa:
    def __init__(s, n):
        d = PLACAS[n]; s.n = n; im = cv2.imread(f'{AQ}/imagens/{n}_2x.png'); assert im is not None, n; s.topo = d.get('topo', 0)
        s.im = im; s.h, s.w = im.shape[:2]; s.corte = [v * 2 for v in d['corte']]; x, y, l = s.corte; s.orig = im[y:y + l, x:x + l].astype('f4'); s.rosto = [v * 2 for v in d['rosto']]
        m = np.ones((l, l), 'f4'); b = int(l * .07); r = np.minimum(np.arange(l), np.arange(l)[::-1]) / b; r = np.clip(r, 0, 1); r = r * r * (3 - 2 * r); m = np.minimum(r[:, None], r[None]); s.masc = m[..., None]
        if y + l >= s.h - 4: k = np.clip(np.arange(l) / b, 0, 1); s.masc = np.minimum(np.minimum(r[None], k[:, None]), 1)[..., None].astype('f4')
        if 'segura' in d: k = np.zeros((l, l), 'f4'); cv2.fillPoly(k, [np.int32([(2 * u - x, 2 * v - y) for u, v in d['segura']])], 1.); s.masc = s.masc * (1 - np.clip(cv2.GaussianBlur(k, (0, 0), 9) * 1.15, 0, 1))[..., None]   # parte que fica parada na foto (dedos na borda)
        p = f'{AQ}/imagens/{n}_prof.png'; z = cv2.imread(p, 0); s.prof = cv2.resize(z, (s.w // 8, s.h // 8), interpolation=cv2.INTER_AREA).astype('f4') / 255 if z is not None else np.ones((s.h // 8, s.w // 8), 'f4')
        s.ult = None
    def fala(s, q):   # encaixa o quadro da fala no lugar da cabeça
        x, y, l = s.corte
        if q is None: s.im[y:y + l, x:x + l] = s.orig.astype('u1'); return
        if q.shape[0] != l: q = cv2.resize(q, (l, l), interpolation=cv2.INTER_CUBIC)
        s.im[y:y + l, x:x + l] = (s.orig + (q.astype('f4') - s.orig) * s.masc + .5).astype('u1')
    def ve(s, t, z, cx, cy, sem, par=1.0, resp=1.0):
        """z: zoom (1 = largura da placa na largura da tela); (cx, cy): ponto da placa que fica no centro da tela"""
        dx, dy, rot = mao(t, sem); e = W / s.w * z; q = 4; X, Y = np.meshgrid(np.arange(0, W + q, q, dtype='f4'), np.arange(0, H + q, q, dtype='f4')); a = math.radians(rot); u, v = X - W / 2 - dx, Y - H / 2 - dy
        px, py = (u * math.cos(a) + v * math.sin(a)) / e + cx, (-u * math.sin(a) + v * math.cos(a)) / e + cy
        k = cv2.remap(s.prof, px / 8, py / 8, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        fx, fy = dx * 1.5 * par / e, dy * 1.2 * par / e; px = px + (1 - k) * fx * .8; py = py + (1 - k) * fy * .8
        br = math.sin(2 * math.pi * .27 * t + sem) * 1.3 * resp / e; py = py + k * br * np.clip((s.rosto[1] + s.rosto[2] * 2.2 - py) / (s.rosto[2] * 2.2), 0, 1)
        if s.topo: yt = 2. * s.topo; py = np.where(py < yt, yt * np.exp(np.minimum(0, py - yt) / yt), py).astype('f4')   # a parede de cima estica sem espelhar os objetos
        MX, MY = (cv2.resize(m.astype('f4'), (W + q, H + q), interpolation=cv2.INTER_LINEAR)[:H, :W] for m in (px, py))
        return cv2.remap(s.im, MX, MY, cv2.INTER_CUBIC if e > .8 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
@functools.lru_cache(5)
def placa(n): return Placa(n)
def bilin(im, mx, my): return cv2.remap(im, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
class Jumento:   # deboche de boca fechada; no zurro, abre a boca e o queixo segue o volume
    def __init__(s, n):
        import librosa
        s.A, s.B = (cv2.imread(f'{AQ}/imagens/{k}_2x.png') for k in ('jumento', 'jumento2')); h, w = s.A.shape[:2]; s.X, s.Y = np.meshgrid(np.arange(w, dtype='f4'), np.arange(h, dtype='f4')); y, x = s.Y / 2, s.X / 2; f = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1); g = lambda t: t * t * (3 - 2 * t)
        s.q = (g(f(y, 728, 812)) * (1 - g(f(y, 872, 1000))) * (1 - g(f(np.abs(x - 417), 72, 150)))).astype('f4')   # peso do queixo
        s.cab = ((1 - g(f(np.hypot((x - 402) / 190, (y - 700) / 330), .75, 1.05)))).astype('f4')   # cabeça inteira
        from direcao import ZURRO; arq, ini, d_ = ZURRO[n % 2]; z, sr = librosa.load(f"{os.environ.get('SONS', AQ + '/sons')}/{arq}.mp3", sr=16000, offset=ini, duration=d_); e = librosa.feature.rms(y=z, frame_length=640, hop_length=160)[0]; e = e / e.max(); s.e = np.clip((cv2.GaussianBlur(e[None].astype('f4'), (0, 0), 2.2)[0] - .10) / .55, 0, 1); s.l = cv2.GaussianBlur(e[None].astype('f4'), (0, 0), 6)[0]
        on = np.flatnonzero(s.l > .13) / 100; s.a, s.b = (float(on[0]), float(on[-1])) if len(on) else (0., 1.5)
    def _w(s, im, dy, sub): return bilin(im, s.X, s.Y + dy * 2 * s.q + sub * 2 * s.cab)
    def em(s, k):   # k: segundos desde o começo do zurro
        ab = suave((k - s.a + .02) / .05) * (1 - suave((k - s.b) / .07)); v = float(np.interp(k * 100, np.arange(len(s.e)), s.e))
        if ab <= .01: return s.A
        B = s._w(s.B, 46 * (1 - v), 7 * v)   # queixo sobe quando o som cai; a cabeça levanta no grito
        return B if ab >= .99 else cv2.addWeighted(s._w(s.A, 0, 16 * ab), 1 - ab, s._w(s.B, 46 * (1 - v), -18 * (1 - ab)), ab, 0)
@functools.lru_cache(1)
def jumento(n): return Jumento(n)
@functools.lru_cache(4)
def _nome_lata(txt, w, h, curva_):   # nome escrito à mão, acompanhando a curva do rótulo
    t = 40
    while fonte('pincel', t + 4).getlength(txt) < w * .74 and t < h * .8: t += 4
    im = Image.new('L', (w, h), 0); ImageDraw.Draw(im).text((w / 2, h / 2), txt, font=fonte('pincel', t), fill=255, anchor='mm'); a = np.asarray(im).astype('f4') / 255; X, Y = np.meshgrid(np.arange(w, dtype='f4'), np.arange(h, dtype='f4')); u = (X - w / 2) / (w / 2); xs = np.arcsin(np.clip(u, -1, 1)) / (np.pi / 2) * (w / 2) * 1.12 + w / 2; return cv2.remap(a, xs.astype('f4'), Y - curva_ * (np.sqrt(np.clip(1 - u ** 2, 0, 1)) - .5), cv2.INTER_LINEAR)
@functools.lru_cache(4)
def _valor(v, l=300):   # papelzinho com o valor escrito; palavra comprida ganha papel deitado
    from quadro import papel; w = l if len(v) < 3 else int(l * 1.75); h = l if len(v) < 3 else int(l * .72); im = papel(w, h, (240, 226, 190), 77); d = ImageDraw.Draw(im); tm = int(l * .82)
    while fonte('pincel', tm).getlength(v) > w * .86: tm -= 4
    d.text((w / 2, h / 2 + 4), v, font=fonte('pincel', tm), fill=(32, 24, 20, 255), anchor='mm'); return np.asarray(im)
def lata(pc, t, D, ef):
    d = PLACAS['lata']; lx, ly, lw, lh, cv_ = (int(2 * v) for v in d['rotulo']); bx, by, rx, ry = (2 * v for v in d['boca'])
    if not hasattr(pc, 'base'): pc.base = pc.im.copy()
    im = pc.base.copy(); a = _nome_lata(D.get('txt', 'preco'), lw, lh, cv_); k = 1. if ef != 'lata1' else np.clip((t - D['nome']) / .55, 0, 1); m = a * np.clip((k * 1.15 - np.arange(lw) / lw) / .06, 0, 1)[None]; r = im[ly - lh // 2:ly - lh // 2 + lh, lx - lw // 2:lx - lw // 2 + lw]; r[:] = (r * (1 - .88 * m[..., None]) + np.array([26, 24, 30.]) * .88 * m[..., None]).astype('u1')
    esc = 1. if ef == 'lata1' else .84; y0 = by - _valor(D.get('novo', '8')).shape[0] / 2 * esc - 26   # y0: papel parado acima da boca; tudo em pixels da foto ampliada
    ida = lambda q: 1 - (1 - min(max(q, 0.), 1.)) ** 3
    def p5a(q):   # aula 2, começo: desce, para um instante e cai dentro
        if q < -.65 or q >= .22: return None
        if q < 0: k = ida((q + .65) / .5); return bx + 14 * math.sin(9 * q), y0 - 1250 * (1 - k) + 5 * math.sin(11 * q), -18 + 20 * k + 3 * math.sin(8 * q), False
        k = (q / .20) ** 2; return bx, y0 + (by + 175 - y0) * k, 2 + 7 * k, True
    def p5b(q):   # troca: o valor velho pula para fora e sai pela direita
        if q < 0 or q >= .66: return None
        if q < .34: k = ida(q / .24); return bx, by + 175 - (by + 175 - y0) * k, -8 + 10 * k, True
        k = (q - .34) / .32; return bx + 1150 * k ** 1.4, y0 - 150 * math.sin(math.pi * k * .8) + 260 * k * k, 2 + 70 * k, False
    def p8b(q):   # e o novo entra pela esquerda e cai na lata
        if q < .48 or q >= 1.24: return None
        if q < 1.02: k = ida((q - .48) / .42); return bx - 1050 * (1 - k), y0 - 170 * math.sin(math.pi * (1 - k) * .8) + 5 * math.sin(11 * q), -46 + 48 * k + 3 * math.sin(8 * q) * k, False
        k = ((q - 1.02) / .20) ** 2; return bx, y0 + (by + 175 - y0) * k, 2 + 6 * k, True
    def poe(v, rota, q):   # borrão de movimento: média de 6 posições dentro do quadro; a borda da frente da lata cobre o papel
        S = [s for s in (rota(q + (k - 2.5) / 6 * .55 / FPS) for k in range(6)) if s]
        if not S: return
        xs = [s[0] for s in S]; ys = [s[1] for s in S]; a0, b0, c0, d0 = max(0, int(min(ys)) - 300), min(im.shape[0], int(max(ys)) + 300), max(0, int(min(xs)) - 300), min(im.shape[1], int(max(xs)) + 300)
        if a0 >= b0 or c0 >= d0: return
        A = np.zeros((b0 - a0, d0 - c0, 4), 'f4'); g = _valor(v).astype('f4'); hy, hx = g.shape[0] / 2, g.shape[1] / 2; g = np.dstack([g[..., 2::-1] * g[..., 3:4] / 255, g[..., 3]])
        for x, y, ang, dentro in S:
            M = cv2.getRotationMatrix2D((hx, hy), ang, esc); M[:, 2] += (x - hx - c0, y - hy - a0); r_ = cv2.warpAffine(g, M, (d0 - c0, b0 - a0), flags=cv2.INTER_LINEAR)
            if dentro: X = np.arange(c0, d0); lim_ = by + ry * np.sqrt(np.clip(1 - ((X - bx) / rx) ** 2, 0, 1)); r_ *= np.clip((lim_[None] - np.arange(a0, b0)[:, None]) / 3, 0, 1)[..., None]
            A += r_ / 6
        z = im[a0:b0, c0:d0]; z[:] = np.clip(z * (1 - A[..., 3:4] / 255) + A[..., :3], 0, 255).astype('u1')
    if ef == 'lata1': poe('5', p5a, t - D['valor'])
    elif ef == 'lata2': poe('5', p5b, t - D['troca']); poe('8', p8b, t - D['troca'])
    else: poe(D['novo'], p8b, t - D['troca'])
    return im
class Clipe:   # vídeo da fala, lido em ordem
    def __init__(s, p):
        s.c = cv2.VideoCapture(p); s.n = int(s.c.get(7)); assert s.n > 0, p; s.i = -1; s.q = None
    def em(s, i):
        i = max(0, min(s.n - 1, i))
        if i < s.i or i > s.i + 40: s.c.set(1, i); s.i = i - 1
        while s.i < i:
            ok, q = s.c.read(); s.i += 1
            if ok: s.q = q
        return s.q
@functools.lru_cache(4)
def clipe(p): return Clipe(p)
# --------------------------------------------------------------------------------------------- camadas
def cola(tela, sp_, x, y, al=1.0):   # sp_: RGBA; (x, y): canto
    h, w = sp_.shape[:2]; x, y = int(round(x)), int(round(y)); a, b, c, d = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if a >= c or b >= d: return
    s = sp_[b - y:d - y, a - x:c - x]; m = s[..., 3:4].astype('f4') * (al / 255); r = tela[b:d, a:c]; r[:] = (r + (s[..., 2::-1].astype('f4') - r) * m + .5).astype('u1')
def gira(im, ang, piv, folga=70):   # gira em volta do ponto de cima (varal)
    h, w = im.shape[:2]; pm = im.astype('f4'); pm[..., :3] *= pm[..., 3:4] / 255; M = cv2.getRotationMatrix2D((piv[0], piv[1]), ang, 1); M[:, 2] += folga
    o = cv2.warpAffine(pm, M, (w + 2 * folga, h + 2 * folga), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0); a = np.maximum(o[..., 3:4], 1e-3); o[..., :3] = np.where(a > .5, o[..., :3] * 255 / a, 0); return np.clip(o, 0, 255).astype('u1')
YV = 196; XP = (94, 986); XQ, YQ = 48, 232   # varal, prendedores, canto da lousa
@functools.lru_cache(1)
def prendedor():
    p = f'{AQ}/imagens/prendedor.png'
    if os.path.exists(p): im = Image.open(p).convert('RGBA'); k = 146 / im.height; a = np.asarray(im.resize((max(1, int(im.width * k)), 146), Image.LANCZOS)).astype('f4'); a[..., :3] = np.clip((a[..., :3] - 120) * 1.12 + 128, 0, 255); return a.astype('u1')
    k = 4; im = Image.new('RGBA', (34 * k, 118 * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for (a, b, c) in ((0, 16, (196, 150, 96)), (18, 34, (176, 130, 80))): d.rounded_rectangle((a * k, 0, b * k, 118 * k - 1), 5 * k, fill=c + (255,)); d.line(((a + 3) * k, 6 * k, (a + 3) * k, 112 * k), fill=(222, 180, 126, 255), width=2 * k)
    d.rounded_rectangle((-2 * k, 46 * k, 36 * k, 56 * k), 4 * k, fill=(150, 150, 150, 255)); d.line((0, 49 * k, 34 * k, 49 * k), fill=(215, 215, 215, 255), width=2 * k); return np.asarray(im.resize((34, 118), Image.LANCZOS))
def varal(tela, t, peso, bal, desce=0.):   # corda com barriga; peso 0..1 = lousa pendurada
    x = np.linspace(-20, W + 20, 120); y = YV - 26 + 30 * (1 - ((x - W / 2) / (W / 2 + 20)) ** 2) * (.55 + .45 * peso) + math.sin(t * 1.3) * 1.2 + bal * np.sin(np.pi * (x + 20) / (W + 40)) * 5 + desce * np.interp(x, [-20, XP[0], XP[1], W + 20], [0, 1, 1, 0])   # a corda acompanha o peso
    P = np.stack([x, y], 1); f = lambda d, c, g: cv2.polylines(tela, [np.round((P + d) * 16).astype('i4')], False, c, g, cv2.LINE_AA, 4)
    s = tela[int(y.min()):int(y.max()) + 26]; f((3, 9), (20, 26, 24), 7); f((0, 0), (60, 92, 122), 8); f((0, -1.6), (120, 168, 204), 3)
    return lambda xx: float(np.interp(xx, x, y))
def sombra_de(im):   # sombra macia
    a = cv2.GaussianBlur(cv2.copyMakeBorder(im[..., 3], 40, 40, 40, 40, cv2.BORDER_CONSTANT, value=0), (0, 0), 15); o = np.zeros(a.shape + (4,), 'u1'); o[..., 3] = (a * .55).astype('u1'); return o
def borra_mov(im, v):   # borrão de movimento vertical (obturador de meio quadro); v em pixels por quadro
    L = int(abs(v) * .55); 
    if L < 5: return im
    pm = im.astype('f4'); pm[..., :3] *= pm[..., 3:4] / 255; pm = cv2.copyMakeBorder(pm, L, L, 0, 0, cv2.BORDER_CONSTANT, value=0); pm = cv2.blur(pm, (1, L | 1))[L:-L]; a = np.maximum(pm[..., 3:4], 1e-3); pm[..., :3] = np.where(a > .5, pm[..., :3] * 255 / a, 0); return np.clip(pm, 0, 255).astype('u1')
def pendura(tela, t, im, t0, t1, treme=(), sem=0., bal0=1.):
    """im: RGBA do quadro; entra em t0 caindo do alto, sai em t1 puxado para cima; balança como pêndulo"""
    def alt(t):
        k = t - t0; y = -760 * (1 - mola(k + .02, 1.9, .62)) if k < 2 else 0.; q = suave((t - t1) / .30) if t1 is not None and t > t1 else 0.; return y - 900 * q ** 1.6, q
    k = t - t0; y, sai = alt(t); vel = (alt(t + .02)[0] - alt(max(t0, t - .02))[0]) * (.04 / (.02 + min(.02, t - t0) + 1e-6))
    ang = bal0 * 3.2 * math.exp(-1.5 * max(0, k)) * math.sin(2 * math.pi * .95 * max(0, k) + .5) + .22 * math.sin(2 * math.pi * .21 * t + sem)
    for a in treme:
        z = t - a
        if 0 <= z < .7: ang += 2.1 * math.exp(-5.5 * z) * math.sin(2 * math.pi * 9 * z); y += 12 * math.exp(-6 * z) * math.sin(2 * math.pi * 11 * z)
    yc = varal(tela, t, 1 - sai, ang * .4 + (y * .01 if -200 < y < 60 else 0), max(0., y) * (1 - sai)); h, w = im.shape[:2]; g = borra_mov(gira(im, ang, (w / 2, -30)), vel)
    m = cv2.GaussianBlur(cv2.resize(g[..., 3], (g.shape[1] // 6, g.shape[0] // 6), interpolation=cv2.INTER_AREA), (0, 0), 3.2); m = cv2.resize(m, (g.shape[1], g.shape[0]), interpolation=cv2.INTER_LINEAR); sb = np.zeros(g.shape, 'u1'); sb[..., 3] = (m * .5).astype('u1')
    cola(tela, sb, XQ - 70 + 10, YQ - 70 + y + 26); cola(tela, g, XQ - 70, YQ - 70 + y); p = prendedor(); a = math.radians(-ang)
    for x in XP:
        ox, oy = x - (XQ + w / 2), YQ - (YQ - 30); px, py = XQ + w / 2 + ox * math.cos(a) - oy * math.sin(a), YQ - 30 + ox * math.sin(a) + oy * math.cos(a); pr = gira(p, ang, (p.shape[1] / 2, 0), 12); cola(tela, pr, px - pr.shape[1] / 2, py + y - 80)
@functools.lru_cache(8)
def _mini(a, v): return np.asarray(mini(a, v))
def varalzinho(tela, t, M):   # os cinco folhetos da série, um por palavra
    if not M or t < M[0][0] - .25: return
    y = varal(tela, t, .5, 0); p = prendedor()
    for k, (t0, a, v) in enumerate(M):
        z = t - t0
        if z < 0: continue
        im = _mini(a, v); h, w = im.shape[:2]; x = 114 + 213 * k; dy = -520 * (1 - mola(z + .03, 2.2, .5)) if z < 2 else 0; ang = 7 * math.exp(-1.9 * z) * math.sin(2 * math.pi * 1.25 * z + .4) + .5 * math.sin(1.7 * t + k * 1.3); g = borra_mov(gira(im, ang, (w / 2, -14), 40), 520 * (mola(z + .05, 2.2, .5) - mola(z + .01, 2.2, .5)) if z < 1 else 0); yy = y(x) + 6 + dy
        m = cv2.GaussianBlur(g[..., 3], (0, 0), 9); sb = np.zeros(g.shape, 'u1'); sb[..., 3] = (m * .45).astype('u1'); cola(tela, sb, x - g.shape[1] / 2 + 6, yy - 40 + 14); cola(tela, g, x - g.shape[1] / 2, yy - 40); q = cv2.resize(p, None, fx=.6, fy=.6, interpolation=cv2.INTER_AREA); cola(tela, q, x - q.shape[1] / 2, yy - 34)
@functools.lru_cache(1)
def _rec():
    import onnxruntime as ort; o = ort.SessionOptions(); o.intra_op_num_threads = int(os.environ.get('T', '1')); return ort.InferenceSession(os.environ.get('MODNET', '/tmp/claude-0/s/656662862081/scratchpad/prof/baixado/modelos/modnet.onnx'), o, providers=['CPUExecutionProvider'])
def pessoa(tela):   # recorte da pessoa no quadro atual, para pôr letra atrás dela
    m = _rec(); x = cv2.resize(tela, (512, 896), interpolation=cv2.INTER_AREA)[..., ::-1].astype('f4') / 127.5 - 1; a = m.run(None, {m.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0][0, 0]; return cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
# --------------------------------------------------------------------------------------------- legendas
COD = dict(print='fun', input='fun', int='fun', range='fun')
def blocos(falas, larg=880, tam=86):   # agrupa em linhas curtas, quebrando na pontuação
    O = []
    for f in falas:
        g = []; 
        def solta():
            if g: O.append(dict(q=f['q'], pal=list(g), a=g[0]['a'], b=g[-1]['b'])); g.clear()
        for p in f['pal']:
            if g and (_larg([z['w'] for z in g] + [p['w']], tam) > larg or p['a'] - g[-1]['b'] > .5): solta()
            g.append(p)
            if p['w'][-1] in '.!?:' or (p['w'][-1] == ',' and _larg([z['w'] for z in g], tam) > larg * .42): solta()
        solta()
    for i, b in enumerate(O): b['fim'] = min(b['b'] + .30, O[i + 1]['a'] - .02 if i + 1 < len(O) else 1e9); b['ini'] = b['a'] - .06
    return O
def _fw(w, tam): return (fonte('monox', int(tam * .74)), w.replace('`', '')) if '`' in w else (fonte('cordel', tam), w)
def _larg(ws, tam): return sum(_fw(w, tam)[0].getlength(_fw(w, tam)[1]) for w in ws) + tam * .24 * (len(ws) - 1)
@functools.lru_cache(400)
def _leg(ws, i, q, tam):
    im = Image.new('RGBA', (W, 170), (0, 0, 0, 0)); sb = Image.new('RGBA', (W, 170), (0, 0, 0, 0)); d, ds = ImageDraw.Draw(im), ImageDraw.Draw(sb); x = (W - _larg(ws, tam)) / 2; hot = (255, 212, 72) if q == 'SP' else (120, 232, 214); base = (255, 252, 244); L = []
    for k, w in enumerate(ws):
        f, s = _fw(w, tam); c = hot if k == i else (base if k > i else (226, 218, 200)); 
        if '`' in w and k != i: c = (150, 214, 252)
        L.append((x, f, s, c)); x += f.getlength(s) + tam * .24
    for x, f, s, c in L: ds.text((x, 96), s, font=f, fill=(0, 0, 0, 200), anchor='ls', stroke_width=11, stroke_fill=(0, 0, 0, 200))
    im.alpha_composite(sb.filter(ImageFilter.GaussianBlur(7)), (0, 5))
    for x, f, s, c in L: d.text((x, 96), s, font=f, fill=(18, 13, 10, 255), anchor='ls', stroke_width=8, stroke_fill=(18, 13, 10, 255))
    for x, f, s, c in L: d.text((x, 96), s, font=f, fill=c + (255,), anchor='ls')
    return np.asarray(im)
def legenda(tela, t, B, y=1440, tam=86):
    for b in B:
        if b['ini'] <= t < b['fim']:
            i = max([k for k, p in enumerate(b['pal']) if p['a'] - .03 <= t] or [0]); ws = tuple(p['w'] for p in b['pal']); tm = tam
            while _larg(ws, tm) > 940: tm -= 3
            im = _leg(ws, i, b['q'], tm); e = min(1., .86 + .14 * suave((t - b['ini']) / .09)) 
            if e < .999: im = cv2.resize(im, None, fx=e, fy=e, interpolation=cv2.INTER_LINEAR)
            cola(tela, im, (W - im.shape[1]) / 2, y - 96 * e); return
# --------------------------------------------------------------------------------------------- acabamento
@functools.lru_cache(1)
def vinheta():
    Y, X = np.mgrid[0:H, 0:W]; r = np.sqrt(((X - W / 2) / (W * .72)) ** 2 + ((Y - H * .52) / (H * .66)) ** 2); return np.repeat((255 * (1 - .30 * np.clip(r - .45, 0, 1) ** 1.6))[..., None], 3, 2).astype('u1')
@functools.lru_cache(1)
def curva():   # contraste suave, sombras levemente frias e luz quente (BGR)
    x = np.arange(256) / 255.; c = np.clip(x + .055 * np.sin(2 * np.pi * (x - .5)) * 1.0, 0, 1); L = np.stack([c * 255 * (1 - .035 * x) + 3 * (1 - x) ** 3, c * 255, c * 255 * (1 + .03 * x) - 1.5 * (1 - x) ** 3], 1); return np.clip(L, 0, 255).astype('u1')[None]
@functools.lru_cache(1)
def graos():
    r = np.random.default_rng(5); g = r.normal(0, 1, (6, H // 2 + 40, W // 2 + 40)).astype('f4'); return [np.repeat(np.clip(cv2.GaussianBlur(cv2.resize(x, (W + 80, H + 80), interpolation=cv2.INTER_CUBIC), (0, 0), .7) * 3.4 + 128, 0, 255).astype('u1')[..., None], 3, 2) for x in g]
def poeira(tela, t, sem):   # poeira na luz da janela
    r = np.random.default_rng(int(sem * 100) + 7)
    for _ in range(16):
        x0, y0, vx, vy, s, a, f = r.uniform(0, W), r.uniform(200, 1500), r.uniform(-14, 22), r.uniform(-16, 6), r.uniform(2.2, 6.5), r.uniform(.10, .34), r.uniform(0, 6)
        x, y = (x0 + vx * t + 9 * math.sin(t * .8 + f)) % W, 150 + (y0 + vy * t) % 1500; k = int(s * 3); X, Y = np.mgrid[-k:k + 1, -k:k + 1]; m = np.exp(-(X ** 2 + Y ** 2) / (2 * (s * .8) ** 2)) * a * (.6 + .4 * math.sin(t * 1.1 + f)); xi, yi = int(x), int(y)
        if k < xi < W - k - 1 and k < yi < H - k - 1: z = tela[yi - k:yi + k + 1, xi - k:xi + k + 1]; z[:] = np.clip(z + m[..., None] * np.array([150, 205, 235.]), 0, 255).astype('u1')
def acaba(tela, i):
    g = graos()[i % 6]; r = np.random.default_rng(i); x, y = r.integers(0, 80, 2); return cv2.addWeighted(tela, 1, g[y:y + H, x:x + W], .55, -.55 * 128)
def tinge_tela(tela, cor, a): tela[:] = cv2.addWeighted(tela, 1 - a, np.full_like(tela, cor), a, 0)
# --------------------------------------------------------------------------------------------- filme
class Filme:
    def __init__(s, n):
        import direcao; s.n = n; s.L = json.load(open(f'{AQ}/voz/a{n}/linha.json')); s.N = s.L['quadros']; s.D = direcao.dirige(n, s.L); s.B = blocos(s.L['falas']); s.pl = s.D['planos']
        for i, p in enumerate(s.pl): p['t1'] = s.pl[i + 1]['t0'] if i + 1 < len(s.pl) else s.L['fim'] + 1; p['i'] = i
        some = s.D.get('sem_legenda', lambda t: False); s.B = [b for b in s.B if not (some(b['a'] + .01) and some(b['b'] - .01))]
        for p in s.pl[1:]:   # a legenda troca junto com o corte: a antiga some no corte e a nova entra com ele
            c = math.ceil(p['t0'] * FPS - 1e-4) / FPS
            for b in s.B:
                if b['b'] - .04 <= c < b['fim']: b['fim'] = c - .001
                if c - .10 <= b['ini'] < c: b['ini'] = c - .001
    def letras(s, tela, t, atras):
        V = [l for l in s.D.get('letras', ()) if l['a'] <= t < l['b'] and bool(l.get('atras')) == atras]
        if not V: return
        orig = tela.copy() if atras else None; m = pessoa(tela) if atras else None
        for l in V:
            im = l['im']; e = 1 + .42 * math.exp(-13 * (t - l['a'])) - .10 * math.exp(-5 * (t - l['a'])) * math.sin(22 * (t - l['a'])); sai = suave((t - l['b'] + .12) / .12); g = cv2.resize(im, None, fx=e, fy=e, interpolation=cv2.INTER_AREA if e < 1 else cv2.INTER_LINEAR); g = gira(g, l['ang'], (g.shape[1] / 2, g.shape[0] / 2), 40) if l.get('ang') else g
            dx, dy, _ = mao(t, 9.); cola(tela, g, l['x'] - g.shape[1] / 2 + dx * .5, l['y'] - g.shape[0] / 2 + dy * .5, 1 - sai)
        if atras: tela[:] = (tela + (orig.astype('f4') - tela) * m + .5).astype('u1')
    def quadro(s, i):
        t = i / FPS; p = [q for q in s.pl if q['t0'] <= t + 1e-6][-1]; k = t - p['t0']; dur = p['t1'] - p['t0']; pc = placa(p['placa']); f = p.get('clipe') or f"{AQ}/fala/a{s.n}_{p['nome']}.mp4"
        if p['placa'] == 'jumento': pc.im = jumento(s.n).em(k)
        elif p['placa'] == 'lata': pc.im = lata(pc, t, s.D['lata'], p.get('efeito'))
        elif os.path.exists(f): pc.fala(clipe(f).em(int(round((t - p['t0'] + min(round(p['t0'] * 25) / 25, .32)) * FPS))))
        else: pc.fala(None)
        z = p['z'][0] + (p['z'][1] - p['z'][0]) * (k / max(dur, .01)); 
        z *= PLACAS[p['placa']].get('zoom', 1.)
        for (a, dz) in p.get('soco', ()):   # aproximações secas em palavras fortes
            if t >= a: z *= dz * (1 + .05 * math.exp(-14 * (t - a)))
        rx, ry, rl = pc.rosto; alvo = p.get('alvo', (540, 900)); e = W / pc.w * z; cx, cy = rx + (W / 2 - alvo[0]) / e, ry + (H / 2 - alvo[1]) / e
        tr = p.get('tranco'); 
        if tr is not None and 0 <= t - tr < .6: g = math.exp(-7 * (t - tr)); cx += 26 * g * math.sin(70 * (t - tr)) / e; cy += 18 * g * math.sin(83 * (t - tr)) / e
        tela = pc.ve(t, z, cx, cy, p.get('sem', p['i'] * 1.37 + s.n), p.get('par', 1.)); tela = cv2.multiply(cv2.LUT(cv2.merge([tela]), curva()), vinheta(), scale=1 / 255); poeira(tela, t, 1.)
        for (a, b, cor, forca) in s.D.get('clarao', ()):
            if a <= t < b: tinge_tela(tela, cor, forca * (1 - (t - a) / (b - a)))
        s.letras(tela, t, True); varalzinho(tela, t, s.D.get('minis'))
        for q in s.D['quadros']:   # lousa e folhetos no varal
            if q['t0'] <= t < (q['t1'] + .32 if q['t1'] is not None else 1e9): pendura(tela, t, q['im'](t), q['t0'], q['t1'], q.get('treme', ()), q.get('sem', 0.), q.get('bal', 1.))
        s.letras(tela, t, False)
        tela = acaba(tela, i); 
        if not s.D.get('sem_legenda', lambda t: False)(t): legenda(tela, t, s.B, s.D.get('y_leg', lambda t: 1440)(t))
        return tela
def abre(p, crf='13', pre='veryfast'):
    return sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', pre, '-crf', crf, '-g', '25', '-keyint_min', '25', '-sc_threshold', '0', '-bf', '0',
                     '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', p], stdin=sp.PIPE)
if __name__ == '__main__':
    n = int(sys.argv[1]); F = Filme(n)
    if sys.argv[2].endswith('.jpg'):
        T = [float(x) for x in sys.argv[3:]]; c = int(os.environ.get('COL', '4')); lw = int(os.environ.get('LW', '360')); Q = []
        for t in T: q = F.quadro(min(F.N - 1, int(round(t * FPS)))); q = cv2.resize(q, (lw, lw * H // W), interpolation=cv2.INTER_AREA); cv2.putText(q, '%.2f' % t, (6, 20), 0, .55, (0, 0, 0), 3); cv2.putText(q, '%.2f' % t, (6, 20), 0, .55, (255, 255, 255), 1); Q.append(q)
        while len(Q) % c: Q.append(np.zeros_like(Q[0]))
        cv2.imwrite(sys.argv[2], np.vstack([np.hstack(Q[i:i + c]) for i in range(0, len(Q), c)]), [1, 90]); print('folha', len(T)); sys.exit()
    a = int(sys.argv[3]) if len(sys.argv) > 3 else 0; b = min(F.N, int(sys.argv[4]) if len(sys.argv) > 4 else F.N); o = abre(sys.argv[2])
    for i in range(a, b): o.stdin.write(F.quadro(i).tobytes())
    o.stdin.close(); assert o.wait() == 0; print('PARTE_OK', a, b, flush=True)
