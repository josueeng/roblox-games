# montagem do anuncio: filmagens, prisma, tela do celular, camada grafica e acabamento.
# uso: filme.py q  t1 t2 ...          -> quadros soltos em mont/prova/
#      filme.py r  q0 q1 saida         -> trecho codificado, quadros q0 a q1-1 (para juntar depois)
import os, sys, json, subprocess, cv2, numpy as np
cv2.setNumThreads(1)
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
M, U = S + 'mont/', S + 'ui/'
T = json.load(open(U + 'tempo.json'))
PL = json.load(open(M + 'planos.json'))
FPS, W, H = 24, 1080, 1920
N = int(round(T['fim'] * FPS))
NAVY = (np.array([12, 28, 42], 'f4') / 255 * .62) ** 2.2  # linear, RGB
LUM = np.array([.2126, .7152, .0722], 'f4')
D2L = ((np.arange(256) / 255.) ** 2.2).astype('f4')
AGCOR = {k: (np.array(v, 'f4') / 255) for k, v in dict(design=(98, 87, 242), texto=(15, 163, 127), fotos=(229, 138, 11), codigo=(226, 70, 58)).items()}
YY = np.arange(H, dtype='f4')[:, None]
XX = np.arange(W, dtype='f4')[None]


def P(t, a, d):
    return min(1., max(0., (t - a) / d))


def io(x):
    return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2


def o3(x):
    return 1 - (1 - x) ** 3


def ss(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


# ---------- cor ----------
def cor(x, ev=0., wb=(1, 1, 1), sat=1.04, con=.16, **_):
    """x linear -> linear revelado: exposicao, balanco, ombro suave, contraste, sombras frias e luzes quentes"""
    x = x * (np.array(wb, 'f4') * 2 ** ev)
    x = x * (1 + x * .10) / (1 + x * .24)
    g = np.maximum(x, 0) ** (1 / 2.2)
    g = np.clip(g, 0, 1)
    g = g + con * (g * g * (3 - 2 * g) - g)
    l = (g @ LUM)[..., None]
    g = l + (g - l) * sat
    s, h = (1 - l) ** 3, l * l
    g = g + s * np.array([-.010, .002, .014], 'f4') + h * np.array([.010, .003, -.012], 'f4')
    return np.clip(g, 0, 1) ** 2.2


_cap = {}


def fonte(nome, k):
    """quadro k do plano, linear RGB (1920x1080)"""
    p = PL[nome]
    k = int(min(max(k, 0), p['n'] - 1))
    i = cv2.imread(f"{M}cache/{nome}/{k:04d}.jpg")
    if i is None:
        raise SystemExit(f'falta {nome} {k}')
    return D2L[i[..., ::-1]]


def recorte(img, esc, x0, y0, w=W, h=H, nit=.35):
    """janela da filmagem: escala e canto superior esquerdo na fonte"""
    f = cv2.INTER_LANCZOS4 if esc > .95 else cv2.INTER_AREA
    if esc <= .95:  # reducao limpa antes do deslocamento fino
        r = cv2.resize(img, None, fx=esc, fy=esc, interpolation=cv2.INTER_AREA)
        o = cv2.warpAffine(r, np.array([[1, 0, -x0 * esc], [0, 1, -y0 * esc]], 'f4'), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    else:
        o = cv2.warpAffine(img, np.array([[esc, 0, -x0 * esc], [0, esc, -y0 * esc]], 'f4'), (w, h), flags=f, borderMode=cv2.BORDER_REPLICATE)
        o = np.maximum(o, 0)
    if nit:
        b = cv2.GaussianBlur(o, (0, 0), 1.3 * max(esc, 1))
        o = np.maximum(o + (o - b) * nit, 0)
    return o


def interp(kf, k):
    """quadros-chave [(quadro, valor)...] com interpolacao suave"""
    if k <= kf[0][0]:
        return kf[0][1]
    for (a, x), (b, y) in zip(kf, kf[1:]):
        if k <= b:
            u = (k - a) / (b - a)
            return x + (y - x) * (u * u * (3 - 2 * u))
    return kf[-1][1]


def topo(nome, k, fade, zoom=.035, dur=60, topoesc=.30, **o):
    """filmagem na parte de cima, desaparecendo no azul da marca"""
    p = {**PL[nome], **o}
    z = 1 + zoom * min(k / dur, 1.4)
    e = p['esc'] * z
    cx, cy = p.get('cx', .5), p.get('cy', .4)
    x0 = interp(p['x0'], k) if isinstance(p['x0'], list) else p['x0']
    x0 = x0 + (W / p['esc']) * cx * (1 - 1 / z)
    y0 = p.get('y0', 0) + (1080 * .8) * cy * (1 - 1 / z)
    a, b = fade
    h = min(H, b + 2)
    x = cor(recorte(fonte(nome, k), e, x0, y0, W, h, p.get('nit', .35)), **p.get('cor', {}))
    m = ss((YY[:h] - a) / (b - a))[..., None]
    g = 1 - topoesc * ss(1 - YY[:h] / 520)[..., None]
    r = np.empty((H, W, 3), 'f4')
    r[:] = NAVY
    r[:h] = x * g * (1 - m) + NAVY * m
    return r


# ---------- luz do prisma ----------
_ESP = np.array([[.36, .16, .80], [.20, .34, .95], [.13, .66, .90], [.22, .78, .36], [.98, .86, .22], [.98, .50, .12], [.86, .13, .11]], 'f4')


def espectro(u):
    """0..1 -> cor do espectro (linear aproximado)"""
    u = np.clip(u, 0, 1) * 6
    i = np.clip(u.astype(int), 0, 5)
    f = (u - i)[..., None]
    return _ESP[i] * (1 - f) + _ESP[i + 1] * f


def risca_v(img, x, y0, y1, cor_=None, forca=1., esp=5):
    """linha vertical de luz (borda da passagem)"""
    a, b = max(0, int(x) - 130), min(W, int(x) + 131)
    if a >= b or forca <= 0:
        return
    d = np.abs(XX[:, a:b] - x)
    l = np.exp(-(d / esp) ** 2) * 1.1 + np.exp(-d / 34) * .20
    c = espectro((YY[y0:y1, 0] - y0) / max(y1 - y0, 1))[:, None] if cor_ is None else (cor_ ** 2.2)[None, None]
    img[y0:y1, a:b] += l[..., None] * c * forca


def risca_h(img, y, forca=1., esp=5):
    a, b = max(0, int(y) - 150), min(H, int(y) + 151)
    if a >= b or forca <= 0:
        return
    d = np.abs(YY[a:b] - y)
    l = np.exp(-(d / esp) ** 2) * 1.2 + np.exp(-d / 40) * .24
    img[a:b] += l[..., None] * espectro(XX[0] / W)[None] * forca


_pr = {}


def prisma(k):
    k = int(min(max(k, 0), PL['prisma']['n'] - 1))
    x = np.load(f'{S}cena/fim/{k:04d}.npy').astype('f4')
    x = np.maximum(cv2.resize(x, (W, H), interpolation=cv2.INTER_LANCZOS4), 0)
    b1, r = cv2.GaussianBlur(np.maximum(x - .55, 0), (0, 0), 9), cv2.resize(np.maximum(x - .30, 0), (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    b2 = cv2.resize(cv2.GaussianBlur(r, (0, 0), 11), (W, H), interpolation=cv2.INTER_LINEAR)
    x = x * np.array([.86, .97, 1.12], 'f4') * (1 - .0) + b1 * .22 + b2 * .20
    l = (x @ LUM)[..., None]
    amb = np.clip(1 - l / .30, 0, 1)
    x = x * (1 - .42 * amb)
    return cor(x, ev=.18, sat=1.10, con=.30)


# ---------- celular real com o site ----------
_mao = {}


def mao(k):
    if not _mao:
        _mao['F'] = np.load(M + 'mao/fonte.npy', mmap_mode='r')
        _mao['C'] = np.load(M + 'mao/cantos.npy')
        _mao['A'] = np.load(M + 'mao/dedo.npz')['a']  # recorte do polegar, 0 a 255
        for n in ('pagina', 'toque', 'conversa'):
            _mao[n] = D2L[cv2.imread(f'{M}mao/{n}.png')[..., ::-1]]
    p = PL['mao']
    q = p['ini'] + int(min(max(k, 0), p['n'] - 1))
    e = H / 1080. * (1 + .03 * k / p['n'])
    x0 = p['x0'] + (W / (H / 1080.)) * .5 * (1 - (H / 1080.) / e)
    y0 = 1080 * .5 * (1 - (H / 1080.) / e)
    f = recorte(D2L[_mao['F'][q][..., ::-1]], e, x0, y0, nit=.5)
    f = cor(f, **p['cor'])
    # tela: pagina -> botao pressionado -> conversa
    tq = p['toque'] - p['ini']
    s = _mao['pagina']
    if k >= tq:
        s = _mao['toque']
    h, w = s.shape[:2]
    if k > tq + 3:
        u = o3(P(k, tq + 3, 7))
        s = s.copy()
        d = int(round((1 - u) * w))
        s *= (1 - .35 * u)
        if d < w:
            s[:, d:] = _mao['conversa'][:, :w - d]
    c = ((_mao['C'][q] - [x0, y0]) * e).astype('f4')
    s = cv2.GaussianBlur(s, (0, 0), 1.1)
    Hm = cv2.getPerspectiveTransform(np.array([[0, 0], [w, 0], [w, h], [0, h]], 'f4'), c)
    t = cv2.warpPerspective(s, Hm, (W, H), flags=cv2.INTER_AREA)
    m = np.zeros((h, w), 'f4')
    r = int(w * .098)
    cv2.rectangle(m, (r, 0), (w - r, h), 1., -1)
    cv2.rectangle(m, (0, r), (w, h - r), 1., -1)
    for X, Y in ((r, r), (w - r, r), (r, h - r), (w - r, h - r)):
        cv2.circle(m, (X, Y), r, 1., -1, cv2.LINE_AA)
    cv2.circle(m, (int(w * 30.5 / 390), int(w * 25 / 390)), int(w * 10.4 / 390), 0., -1, cv2.LINE_AA)  # camera frontal verdadeira
    m = cv2.warpPerspective(m, Hm, (W, H), flags=cv2.INTER_AREA)
    m = cv2.GaussianBlur(m, (0, 0), .8)[..., None]
    t = t * np.array([.80, .84, .90], 'f4') * .88 + .004
    # brilho leve do vidro, no sentido da luz da janela
    vx = XX / W + YY / H
    t = t + .018 * ss(1 - np.abs(vx - .42) / .22)[..., None]
    # dedo na frente
    A = _mao['A'][q - 33].astype('f4') / 255  # o recorte comeca no quadro 33 da filmagem
    A = cv2.warpAffine(A, np.array([[e, 0, (820 - x0) * e], [0, e, (40 - y0) * e]], 'f4'), (W, H), flags=cv2.INTER_LINEAR)
    A = np.clip((A - .10) / .80, 0, 1)[..., None]
    luz = cv2.resize(cv2.GaussianBlur(cv2.resize(t * m, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 7), (W, H), interpolation=cv2.INTER_LINEAR)
    b = f * (1 + .42 * np.clip(luz, 0, .7)) + luz * .035
    m = m * (1 - A)
    return np.clip(b * (1 - m) + t * m, 0, 1.2)


# ---------- parede clara do final ----------
_pa = {}


def parede(t):
    if not _pa:
        a = cv2.imread(S + 'cena/tex/gp_diffuse.jpg').astype('f4') / 255
        n = cv2.imread(S + 'cena/tex/gp_nor_gl.jpg').astype('f4')[..., ::-1] / 255 * 2 - 1
        a, n = [cv2.resize(i[352:1952, 704:1604], (W, H), interpolation=cv2.INTER_CUBIC) for i in (a, n)]  # trecho liso, sem riscos
        g = a.mean(-1)
        g = g / cv2.GaussianBlur(g, (0, 0), 90)
        _pa['a'] = np.clip(1 + (g - 1) * .16, .8, 1.1)[..., None]
        _pa['r'] = (n[..., 0] * -.55 + n[..., 1] * .60)[..., None]
    # sol suave vindo de cima a esquerda, com a sombra de um caixilho; faixa de cores embaixo
    dx = 26 * (t - T['preco'])
    u = (XX * .52 + YY * .86)
    luz = ss((u - 120 - dx * .5) / 420) * (1 - .55 * ss((u - 1500 - dx) / 520))
    luz = luz[..., None]
    amb = np.array([.600, .628, .662], 'f4')
    sol = np.array([.235, .205, .150], 'f4')
    w = (amb + sol * luz) * _pa['a'] * (1 + _pa['r'] * (.05 + .07 * luz))
    ent = o3(P(t, T['preco'] + .25, 1.6))
    c, s_ = np.cos(np.radians(-17)), np.sin(np.radians(-17))
    v = (-(XX - 540) * s_ + (YY - (1742 - dx * .5)) * c) / 205 + .5
    v = v + .035 * np.sin((XX + dx) / 260)
    al = (XX - 540) * c + (YY - 1742) * s_
    f = ss(v / .16) * ss((1 - v) / .16) * (.62 + .38 * ss((al + 700) / 900)) * ent
    esp = espectro(1 - v) * f[..., None]
    w = w * (1 - .46 * f[..., None]) + esp * .56 * f[..., None] * 0 + esp * .60 * _pa['a']
    return np.clip(w, 0, 1.)


# ---------- faixas simultaneas ----------
FX = ['design', 'texto', 'fotos', 'tela']
FH, FG = 315, 10


def faixas(t):
    """quatro trabalhos ao mesmo tempo; a primeira faixa cresce e vira a tela de design"""
    kt = int((t - T['faixas']) * FPS + 1e-4)
    g = io(P(t, T['design'] - .08, .46))
    r = np.empty((H, W, 3), 'f4')
    r[:] = NAVY
    if g < 1:
        for i, n in enumerate(FX):
            y = i * (FH + FG) + (0 if i == 0 else g * (H + 200 - 325))
            if i == 0 or y >= H:
                continue
            f = PL[n]['faixa']
            z = f['esc'] * (1 + .03 * kt / 40)
            x = cor(recorte(fonte(n, kt), z, f['x0'] + (W / f['esc']) * .5 * (1 - f['esc'] / z), f['y0'], W, FH, .25), **PL[n].get('cor', {}))
            a, b = int(round(y)), min(int(round(y)) + FH, H)
            r[a:b] = x[:b - a]
    # faixa 1 -> tela de design
    p, f = PL['design'], PL['design']['faixa']
    k0 = kt
    z = 1 + .035 * min(max((t - T['design']) * FPS, 0) / 60, 1.4)
    e = f['esc'] * (1 + .03 * kt / 40) * (1 - g) + p['esc'] * z * g
    xa = f['x0'] + (W / f['esc']) * .5 * (1 - 1 / (1 + .03 * kt / 40))
    xb = p['x0'] + (W / p['esc']) * .5 * (1 - 1 / z)
    ya, yb = f['y0'], 1080 * .8 * .4 * (1 - 1 / z)
    h = int(round(FH * (1 - g) + 1190 * g))
    x = cor(recorte(fonte('design', k0), e, xa * (1 - g) + xb * g, ya * (1 - g) + yb * g, W, h, .30), **p.get('cor', {}))
    m = ss((YY[:h] - 640) / 520)[..., None] * g
    q = 1 - .30 * g * ss(1 - YY[:h] / 520)[..., None]
    r[:h] = x * q * (1 - m) + NAVY * m
    return r


SEQ = ['design', 'texto', 'fotos', 'codigo']


def agentes(t):
    i = max(j for j, n in enumerate(SEQ) if t >= T[n]) if t >= T['design'] else 0
    n = SEQ[i]

    def tela(n):
        if n == 'design':
            return faixas(t)
        base = T['faixas'] if n in FX else T[n]
        return topo(n, int((t - base) * FPS + 1e-4), (640, 1160), dur=60)
    b = tela(n)
    u = P(t, T[n], .32)
    if i > 0 and u < 1:
        a = tela(SEQ[i - 1])
        x = io(u) * (W + 160) - 80
        m = ss((x - XX) / 36 + .5)[..., None]
        b = a * (1 - m) + b * m
        fz = np.sin(np.pi * u) ** .6
        tmp = np.zeros((1160, W, 3), 'f4')
        risca_v(tmp, x, 0, 1160, AGCOR[n], 1.3 * fz)
        b[:1160] += tmp * (1 - ss((YY[:1160] - 640) / 520))[..., None]
    return b


# ---------- quadro completo ----------
def fundo(t):
    if t < T['s1b']:
        return topo('procura', int(t * FPS + 1e-4), (820, 1400), zoom=.05, dur=84, cx=.45, cy=.35)
    if t < T['prisma']:
        return topo('confeiteira', int((t - T['s1b']) * FPS + 1e-4), (820, 1400), zoom=.04, dur=48)
    if t < T['faixas'] + .75:
        a = prisma(int((t - T['prisma']) * FPS + 1e-4))
        if t < T['faixas']:
            return a
        b = faixas(t)
        for i in range(5):
            y0, y1 = (i * 325, i * 325 + 325) if i < 4 else (1300, H)
            u = P(t, T['faixas'] + i * .07, .42)
            x = io(u) * (W + 160) - 80
            m = ss((x - XX) / 30 + .5)[..., None]
            a[y0:y1] = a[y0:y1] * (1 - m) + b[y0:y1] * m
            risca_v(a, x, y0, y1, _ESP[[0, 2, 4, 6, 6][i]] ** (1 / 2.2), 1.25 * np.sin(np.pi * u) ** .6)
        return a
    if t < T['design']:
        return faixas(t)
    if t < T['mao']:
        return agentes(t)
    if t < T['cliente']:
        return mao(int((t - T['mao']) * FPS + 1e-4))
    if t < T['m1']:
        return topo('sorriso', int((t - T['cliente']) * FPS + 1e-4), (800, 1380), zoom=.04, dur=58, cx=.45, cy=.35)
    if t < T['preco'] + .36:
        k = max(j for j in (1, 2, 3, 4) if t >= T[f'm{j}'])
        a = topo(f'm{k}', int((t - T[f'm{k}']) * FPS + 1e-4), (840, 1420), zoom=.05, dur=20)
        if t < T['preco']:
            return a
        b = parede(t)
        u = P(t, T['preco'], .36)
        y = H * (1 - io(u))
        m = ss((YY - y) / 30 + .5)[..., None]
        a = a * (1 - m) + b * m
        risca_h(a, y, 1.3 * np.sin(np.pi * u) ** .6)
        return a
    return parede(t)


CAPS = [U + c + '/' for c in os.environ.get('CAP', 'cap3,cap2').split(',')]  # a captura mais nova vem primeiro


def ui(n):
    """camada grafica do quadro: media dos subquadros (desfoque de movimento)"""
    CAP = next((c for c in CAPS if os.path.exists(f'{c}{n:05d}.n')), None)
    if CAP is None:
        raise SystemExit(f'falta camada {n}')
    m = f'{CAP}{n:05d}.n'
    c = int(open(m).read())
    s = np.zeros((H, W, 4), 'f4')
    for j in range(c):
        a = cv2.imread(f'{CAP}{n:05d}_{j:02d}.png', -1).astype('f4')
        a[..., :3] = a[..., 2::-1] * (a[..., 3:] / 255)
        s += a
    return s / (255. * c)


VIN = 1 - .20 * ss((np.hypot((XX - 540) / 760, (YY - 900) / 1240) - .55) / .75)[..., None]


def quadro(n, com_ui=True):
    t = n / FPS + 1e-6
    x = fundo(t)
    claro = P(t, T['preco'], .36)
    x = x * (VIN * (1 - claro) + claro)
    if com_ui:
        u = ui(n)
        ap = max(0., t - T['cartao'] - .95)
        if ap > 0:  # cartao final: avanco lento e continuo de camera
            z = 1 + .0052 * ap * ap / (ap + .8)
            u = cv2.warpAffine(u, np.array([[z, 0, 540 * (1 - z)], [0, z, 930 * (1 - z)]], 'f4'), (W, H), flags=cv2.INTER_CUBIC)
            u = np.clip(u, 0, 1)
        if T['design'] <= t < T['mao']:  # luz da tela do celular no ambiente
            q = cv2.resize(u[..., :3] ** 2.2, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
            q = cv2.resize(cv2.GaussianBlur(q, (0, 0), 13), (W, H), interpolation=cv2.INTER_LINEAR)
            x = x + q * .13
        g = np.clip(x, 0, 1) ** (1 / 2.2)
        g = g * (1 - u[..., 3:]) + u[..., :3]
    else:
        g = np.clip(x, 0, 1) ** (1 / 2.2)
    # grao fino, mais presente nos meios-tons
    r = np.random.default_rng(9000 + n)
    z = r.standard_normal((H, W), 'f4')
    z = cv2.GaussianBlur(z, (0, 0), .62)
    z *= 1.75
    l = (g @ LUM)
    g = g + (z * (.0085 - .0045 * claro) * (.45 + 1.1 * np.sqrt(np.clip(l * (1 - l), 0, .25))))[..., None]
    return np.clip(g, 0, 1)


if __name__ == '__main__':
    if sys.argv[1] == 'q':
        os.makedirs(M + 'prova', exist_ok=True)
        lim = sys.argv[2] == 'sem'
        for t in sys.argv[3 if lim else 2:]:
            n = int(round(float(t) * FPS))
            g = quadro(n, not lim)
            cv2.imwrite(f'{M}prova/{float(t):05.2f}.png', (g[..., ::-1] * 255 + .5).astype('u1'))
            print(t, 'ok', flush=True)
    else:
        a, b, o = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        i = f'{a}-{b}'
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '5', '-threads', '2', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', o], stdin=subprocess.PIPE)
        for n in range(a, b):
            ff.stdin.write((quadro(n) * 255 + .5).astype('u1').tobytes())
            if n % 24 == 0:
                print(n, '/', b, flush=True)
        ff.stdin.close()
        ff.wait()
        print('TRECHO_OK', i, ff.returncode, flush=True)
