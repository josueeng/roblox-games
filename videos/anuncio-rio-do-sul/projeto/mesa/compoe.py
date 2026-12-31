# composicao da cena da mesa em luz linear: madeira filmada + sombras + luz do prisma + vidro e celular em 3D + tela do celular
import sys, os, json, glob, numpy as np, cv2
D = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [D]
import geo as g, exr, luzmapa
from texturas_ext import EXT
W, H, FPS = 1080, 1920, 24
T = json.load(open(D + '/../filme/tempo.json'))
COR_AMB = np.array([.90, .975, 1.10], 'f4')
AMB0, SOL0 = .42, 2.6                      # valores usados no render 3D
_c = {}


def suave(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def pir(nome, img=None):
    """piramide (1, 1/2, 1/4, 1/8) para reduzir sem serrilhar"""
    if nome not in _c:
        p = [img]
        for _ in range(4):
            p.append(cv2.resize(p[-1], (p[-1].shape[1] // 2, p[-1].shape[0] // 2), interpolation=cv2.INTER_AREA))
        _c[nome] = p
    return _c[nome]


def deforma(p, M, tam=(W, H), borda=cv2.BORDER_REPLICATE, modo=cv2.INTER_LINEAR):
    """p: piramide; M: pixel do nivel 0 -> tela. escolhe o nivel pela reducao no centro"""
    h, w = p[0].shape[:2]
    Mi = np.linalg.inv(M)
    a = Mi @ np.array([[tam[0] / 2, tam[0] / 2 + 1, tam[0] / 2], [tam[1] / 2, tam[1] / 2, tam[1] / 2 + 1], [1, 1, 1.]])
    a = a[:2] / a[2]
    red = max(np.hypot(*(a[:, 1] - a[:, 0])), np.hypot(*(a[:, 2] - a[:, 0])))
    n = int(np.clip(np.floor(np.log2(max(red, 1e-6)) + .35), 0, len(p) - 1))
    k = 2 ** n
    N = np.array([[k, 0, (k - 1) / 2.], [0, k, (k - 1) / 2.], [0, 0, 1.]])
    return cv2.warpPerspective(p[n], M @ N, tam, flags=modo, borderMode=borda)


def placa():
    if 'placa' not in _c:
        pir('placa', ((cv2.imread(D + '/placa.png')[..., ::-1].astype('f4') / 255) ** 2.2).astype('f4'))
    return _c['placa']


# pixel da placa -> mesa
P2M = np.linalg.inv(g.Hz(g.P(g.K0, g.R0, g.C0))) @ np.array([[.25, 0, 1100], [0, .25, 0], [0, 0, 1.]])
F2M = np.linalg.inv(g.Hz(g.P(g.K0, g.R0, g.C0)))   # pixel da filmagem -> mesa


def sombras():
    if 'som' not in _c:
        z = np.load(D + '/sombra/sombra.npz')
        k = float(z['ppc'])
        a = np.clip(z['cel'] * z['pri'], 0, 1.05).astype('f4')
        a = cv2.GaussianBlur(a, (0, 0), .8)
        _c['som'] = a
        _c['somM'] = np.array([[1 / k, 0, EXT[0] + .5 / k], [0, -1 / k, EXT[3] - .5 / k], [0, 0, 1.]])
    return _c['som'], _c['somM']


def luz(n):
    """mapa da luz do quadro n (ou o ultimo) e matriz mapa -> mesa"""
    if 'nl' not in _c:
        _c['nl'] = max(int(f[-8:-4]) for f in glob.glob(D + '/luz/*.npz'))
        _c['n0'] = min(int(f[-8:-4]) for f in glob.glob(D + '/luz/*.npz'))
    n = min(max(n, _c['n0']), _c['nl'])
    if _c.get('ln') != n:
        m = luzmapa.le(f'{D}/luz/{n:04d}.npz')
        px = m.shape[1] / 34.
        _c['lm'], _c['ln'] = m, n
        _c['lM'] = g.m2t() @ np.array([[1 / px, 0, luzmapa.luz2d.EXT[0] + .5 / px], [0, -1 / px, luzmapa.luz2d.EXT[3] - .5 / px], [0, 0, 1.]])
    return _c['lm'], _c['lM']


def luz_no_celular(n):
    """luz colorida que chega na borda de cima do aparelho e raspa no vidro; em pixels do corpo (40 por cm)"""
    k = 40
    if _c.get('cn') != min(max(n, 0), 10 ** 6) or 'cl' not in _c:
        full = exr.luz(f'{D}/luz/{min(max(n, _c["n0"]), _c["nl"]):04d}.npz')
        px = full.shape[1] / 34.
        A = g.m2t() @ np.array([[1 / px, 0, luzmapa.luz2d.EXT[0] + .5 / px], [0, -1 / px, luzmapa.luz2d.EXT[3] - .5 / px], [0, 0, 1.]])
        w, h = int(g.FW * k), int(g.FL * k)
        a = g.EIX - np.pi / 2
        u, v = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
        o = g.CE - u * g.FW / 2 + v * g.FL / 2
        C = np.array([[u[0] / k, -v[0] / k, o[0]], [u[1] / k, -v[1] / k, o[1]], [0, 0, 1.]])     # pixel do corpo -> mesa
        l = cv2.warpPerspective(full, np.linalg.inv(A) @ C, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
        y = (np.arange(h, dtype='f4')[:, None] + .5) / k
        X = np.abs((np.arange(w, dtype='f4')[None] + .5) / k - g.FW / 2)
        r = g.FR
        topo = np.where(X > g.FW / 2 - r, r - np.sqrt(np.maximum(r * r - (X - (g.FW / 2 - r)) ** 2, 0)), 0.)
        s = y - topo                                                    # distancia ate a borda de cima, seguindo o canto
        l = cv2.GaussianBlur(l, (0, 0), .06 * k)
        aro = np.exp(-((s - .07) / .085) ** 2) * (s > -.02)
        vid = np.clip((s - .30) / .25, 0, 1) * np.exp(-np.maximum(s - .3, 0) / 2.6)
        larga = cv2.GaussianBlur(l, (0, 0), .35 * k)
        _c['cl'] = ((l * aro[..., None] * 1.25 + larga * vid[..., None] * .20) * (s > -.02)[..., None]).astype('f4')
        _c['cC'], _c['cn'] = C, min(max(n, 0), 10 ** 6)
    return _c['cl'], _c['cC']


def pagina_M(M):
    """px da pagina (390 de largura) -> tela, na altura do vidro"""
    s = np.array([[0, 0], [390, 0], [390, 859], [0, 859]], 'f4')
    d = g.proj(M, np.array([g.folha(*q) for q in s])).astype('f4')
    return cv2.getPerspectiveTransform(s, d)


def mascara_tela(k=2):
    if 'mt' not in _c:
        w, h = 390 * k, 859 * k
        m = np.zeros((h, w), 'f4')
        r = int(47 * k)
        cv2.rectangle(m, (r, 0), (w - r - 1, h), 1., -1)
        cv2.rectangle(m, (0, r), (w, h - r - 1), 1., -1)
        for x, y in ((r, r), (w - r - 1, r), (r, h - r - 1), (w - r - 1, h - r - 1)):
            cv2.circle(m, (x, y), r, 1., -1, cv2.LINE_AA)
        _c['mt'] = m
    return _c['mt']


def cena(n, tela=None, base=None, amb=.42, sol=2.6, brilho=.92, sub=None, tresd=None, e=None, luzc=1., vid=1., apaga=1., vidro=.62):
    """quadro n da cena. tela: pagina do celular (linear RGB, 780x1718). base: piramide da filmagem viva (senao, a placa)"""
    t0 = n / FPS
    ea, eb = (g.anda(t0, T), g.anda(t0 + .5 / FPS, T)) if e is None else (e, e)
    ca, cb = g.proj(g.Mt(ea), g.cantos_cel()), g.proj(g.Mt(eb), g.cantos_cel())
    mv = np.abs(ca - cb).max()
    N = sub or (1 if mv < .35 else int(min(24, max(3, np.ceil(mv / 3.) + 1))))
    pl = base[0] if base else placa()
    PM = base[1] if base else P2M
    so, sM = sombras()
    lm, lM = luz(n)
    cl, cC = luz_no_celular(n)
    b = np.zeros((H, W, 3), 'f4')
    tl = np.zeros((H, W, 3), 'f4')
    ma = np.zeros((H, W), 'f4')
    lc = np.zeros((H, W, 3), 'f4')
    for j in range(N):
        ee = ea + (eb - ea) * (j / max(N - 1, 1) if N > 1 else 0)
        M = g.Mt(ee)
        Z0, Zf = g.Hz(M), g.Hz(M, g.FA)
        q = deforma(pl, Z0 @ PM)
        s = cv2.warpPerspective(so, Z0 @ sM, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=1.)[..., None]
        l = cv2.warpPerspective(lm, Z0 @ lM, (W, H), flags=cv2.INTER_LINEAR)
        b += q * (amb * COR_AMB * (.12 + .88 * s) + l * np.array([1.05, 1., .93], 'f4') * sol * luzc)
        lc += cv2.warpPerspective(cl, Zf @ cC, (W, H), flags=cv2.INTER_LINEAR)
        if tela is not None:
            Q = pagina_M(M) @ np.diag([.5, .5, 1.])
            tl += deforma(pir_solta(tela), Q, borda=cv2.BORDER_REPLICATE, modo=cv2.INTER_CUBIC)
            ma += deforma(pir('mt2', mascara_tela()), Q, borda=cv2.BORDER_CONSTANT)
    b, lc, tl, ma = b / N, lc / N, np.maximum(tl / N, 0), np.clip(ma / N, 0, 1)[..., None]
    r = tresd if tresd is not None else exr.le(f'{D}/q3/{n:04d}.npz')
    if r.shape[0] != H:
        r = cv2.resize(r, (W, H), interpolation=cv2.INTER_CUBIC)
    a = np.clip(r[..., 3:], 0, 1)
    c = r[..., :3]
    # reflexo do vidro do celular mais discreto; o resto acompanha a luz do ambiente
    c = c * (1 - ma * vidro)
    x = b * (1 - a) + c * COR_AMB ** .6 * (amb / AMB0) ** .8 * apaga
    x = x + lc * sol * luzc * vid * np.minimum(a + .0, 1)
    if tela is not None:
        x = x * (1 - ma * .0) + tl * ma * brilho
    _c['ma'] = ma
    return x


def pir_solta(img):
    if _c.get('ti') is not img:
        p = [img]
        for _ in range(3):
            p.append(cv2.resize(p[-1], (p[-1].shape[1] // 2, p[-1].shape[0] // 2), interpolation=cv2.INTER_AREA))
        _c['ti'], _c['tp'] = img, p
    return _c['tp']


def revela(x, exp=1.45, halo=.5, k=1., con=.34, sat=1.10):
    """halo da luz forte e resposta de filme; devolve linear 0..1"""
    r = cv2.resize(np.maximum(x - .55, 0), (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    gl = cv2.resize(cv2.GaussianBlur(r, (0, 0), 5.5 * k), (W, H), interpolation=cv2.INTER_LINEAR)
    g2 = cv2.resize(cv2.GaussianBlur(cv2.resize(r, (W // 16, H // 16), interpolation=cv2.INTER_AREA), (0, 0), 6 * k), (W, H), interpolation=cv2.INTER_LINEAR)
    y = 1 - np.exp(-(x + gl * halo + g2 * halo * .5) * exp)
    v = np.clip(y, 0, 1) ** (1 / 2.2)                          # contraste e cor no fim, como no resto do filme
    v = v + con * (v * v * (3 - 2 * v) - v)
    l = (v @ np.array([.2126, .7152, .0722], 'f4'))[..., None]
    v = l + (v - l) * sat
    return np.clip(v, 0, 1) ** 2.2


if __name__ == '__main__':                 # compoe.py saida.jpg pasta3d n1 n2 ...
    o, p, ns = sys.argv[1], sys.argv[2], [int(a) for a in sys.argv[3:]]
    foto = (cv2.imread(D + '/../clique/bruta.png')[..., ::-1].astype('f4') / 255)
    tela = np.zeros((1718, 780, 3), 'f4')
    tela[216:216 + 1040] = cv2.resize(foto, (780, 1040), interpolation=cv2.INTER_AREA) ** 2.2 * 1.5
    R = []
    for n in ns:
        x = revela(cena(n, tela, tresd=exr.le(f'{p}/{n:04d}.npz'), amb=float(os.environ.get('AM', '.36')), sol=float(os.environ.get('SO', '3.2'))))
        x = x * (1 - .34 * suave((np.hypot((np.arange(W)[None] - 560) / 760, (np.arange(H)[:, None] - 1010) / 1240) - .45) / .8)[..., None])
        i = (np.clip(x, 0, 1) ** (1 / 2.2) * 255)[..., ::-1].astype('u1')
        R.append(cv2.resize(i, (W * 420 // 1080, H * 420 // 1080), interpolation=cv2.INTER_AREA))
    while len(R) % 4:
        R.append(R[0] * 0)
    cv2.imwrite(o, np.vstack([np.hstack(R[i:i + 4]) for i in range(0, len(R), 4)]), [1, 90])
