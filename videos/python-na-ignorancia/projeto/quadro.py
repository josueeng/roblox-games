# Lousa com código, folheto de cordel, varal e letreiros. Tudo sai como imagem RGBA (numpy, BGRA pré-multiplicado não: reta).
import re, os, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
AQ = os.path.dirname(os.path.abspath(__file__)); FT = os.environ.get('FONTES', AQ + '/fontes'); TX = os.environ.get('TEXTURAS', AQ + '/imagens')
COR = dict(txt=(245, 240, 224), num=(182, 227, 136), str=(250, 205, 92), fun=(128, 206, 250), chave=(255, 142, 112), op=(214, 206, 190), linha=(122, 138, 130),
           erro=(255, 98, 84), saida=(170, 240, 170), entra=(255, 255, 255), aviso=(255, 214, 92))
SL = ['-liga', '-calt', '-dlig']   # sem ligaduras: >= aparece como se digita
@functools.lru_cache(None)
def fonte(n, t):
    return ImageFont.truetype({'mono': FT + '/JetBrainsMono-Bold.woff2', 'monox': FT + '/JetBrainsMono-ExtraBold.woff2', 'cordel': FT + '/LondrinaSolid-Black.woff2', 'cordelr': FT + '/LondrinaSolid-Regular.woff2', 'pincel': FT + '/PermanentMarker.woff2'}[n], t)
REG = re.compile(r'(?P<str>"[^"]*"?)|(?P<chave>\b(?:if|else|elif|for|in|while)\b)|(?P<fun>\b(?:print|input|int|range)\b)|(?P<num>\b\d+\b)|(?P<op>[=<>*+\-:(),]+)|(?P<txt>\w+)|(?P<esp>\s+)')
def tinge(s, cru=False):   # (texto, cor) de cada pedaço da linha
    if cru: return [(s, COR['txt'])]
    o = []; i = 0
    for m in REG.finditer(s):
        if m.start() > i: o.append((s[i:m.start()], COR['txt']))
        o.append((m.group(0), COR.get(m.lastgroup, COR['txt']))); i = m.end()
    if i < len(s): o.append((s[i:], COR['txt']))
    return o
def _textura(n, w, h, padrao):
    p = f'{TX}/{n}.png'
    if os.path.exists(p):
        t = Image.open(p).convert('RGB'); k = max(w / t.width, h / t.height); t = t.resize((max(w, int(t.width * k + .5)), max(h, int(t.height * k + .5))), Image.LANCZOS)
        x, y = (t.width - w) // 2, (t.height - h) // 2; return t.crop((x, y, x + w, y + h))
    r = np.random.default_rng(3); z = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype('f4'), (0, 0), 14) * 22 + r.normal(0, 1.6, (h, w)); return Image.fromarray(np.clip(np.array(padrao)[None, None] + z[..., None], 0, 255).astype('u1'))
@functools.lru_cache(8)
def moldura(w, h):   # lousa vazia com moldura de madeira
    b = 20; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 9, fill=255)
    a = np.asarray(_textura('tx_madeira', w, h, (150, 104, 62))).astype('f4'); v = np.asarray(_textura('tx_madeira', h, w, (150, 104, 62)).transpose(Image.ROTATE_90)).astype('f4')
    Y, X = np.mgrid[0:h, 0:w]; lado = np.minimum(X, w - 1 - X) < np.minimum(Y, h - 1 - Y); a = np.where(lado[..., None], v, a)
    d = np.minimum(np.minimum(X, w - 1 - X), np.minimum(Y, h - 1 - Y)).astype('f4'); luz = np.where(Y < h / 2, 1.10, .86) if True else 1; luz = np.where(lado, np.where(X < w / 2, 1.02, .90), luz)
    a = a * luz[..., None] * (1 - .35 * np.exp(-d / 2.2))[..., None]; fundo = np.asarray(_textura('tx_lousa', w, h, (31, 44, 40))).astype('f4')
    g = fundo.mean((0, 1), keepdims=True); fundo = np.array([25., 48., 40.])[None, None] + (fundo - g) * .62; dentro = np.clip(d - b, 0, 60); fundo *= (.62 + .38 * np.clip(dentro / 26, 0, 1))[..., None]
    a = np.where((d < b)[..., None], a, fundo); r = Image.fromarray(np.clip(a, 0, 255).astype('u1')); im.paste(r, (0, 0), m); return im
def lousa(linhas, ini=1, saida=(), arq='bodega.py', w=984, h=560, tam=None, caneta=None, realce=(), erro=None, apaga=(), cru=(), maxc=None, rotulo='TELA', recuo=()):
    """linhas: textos do código; caneta: (linha, coluna) do cursor; realce: linhas em destaque; erro: linhas sublinhadas {i:(c0,c1)};
    apaga: linhas esmaecidas; saida: lista de (texto, cor)"""
    im = moldura(w, h).copy(); d = ImageDraw.Draw(im); nl = len(str(ini + len(linhas) - 1)); X0 = 46; util = w - X0 - 40; mc = max([maxc or 0] + [len(l) for l in linhas] + [12])
    tam = tam or int(min(58 if len(linhas) < 3 else 46, util / ((mc + nl + 1.4) * .6))); f = fonte('mono', tam); cw = f.getlength('M'); lh = int(tam * 1.42); y = 76 if len(linhas) > 2 else 90 + (2 - len(linhas)) * 14
    def veu(fn): g = Image.new('RGBA', im.size, (0, 0, 0, 0)); fn(ImageDraw.Draw(g)); im.alpha_composite(g)   # translúcido por cima, sem furar a lousa
    # etiqueta do arquivo
    fe = fonte('cordelr', 30); te = arq; le = fe.getlength(te) + 34; xe = 84; d.rounded_rectangle((xe, 30, xe + le, 68), 7, fill=(232, 206, 150, 255)); d.ellipse((xe + 9, 45, xe + 17, 53), fill=(120, 86, 50, 255)); d.text((xe + 24, 49), te, font=fe, fill=(58, 38, 22, 255), anchor='lm')
    xt = X0 + (nl + 1.0) * cw
    for i, l in enumerate(linhas):
        yy = y + i * lh
        if i in realce: veu(lambda g: g.rounded_rectangle((X0 - 12, yy + 1, w - 32, yy + lh - 1), 8, fill=(255, 226, 120, 58)))
        d.text((X0 + (nl - len(str(ini + i))) * cw, yy + lh / 2), str(ini + i), font=f, fill=(COR['txt'] if i in realce else COR['linha']) + (255,), anchor='lm'); x = xt; al = 95 if i in apaga else 255
        if i in recuo:   # mostra o espaço do começo
            k = len(l) - len(l.lstrip(' ')); veu(lambda g: g.rounded_rectangle((xt - 2, yy + 6, xt + k * cw - 4, yy + lh - 6), 6, fill=(255, 142, 112, 120), outline=(255, 142, 112, 255), width=3))
        for s, c in tinge(l, i in cru):
            if al == 255: d.text((x, yy + lh / 2), s, font=f, fill=c + (255,), anchor='lm', features=SL)
            else: veu(lambda g: g.text((x, yy + lh / 2), s, font=f, fill=c + (al,), anchor='lm', features=SL))
            x += cw * len(s)
        if erro and i in erro:
            a, b = erro[i]; xa, xb = xt + a * cw, xt + b * cw; pts = [(xa + k, yy + lh - 5 + (4 if (k // 7) % 2 else -1)) for k in range(0, int(xb - xa), 7)]; d.line(pts, fill=COR['erro'] + (255,), width=5, joint='curve')
    if caneta is not None:
        i, c = caneta; yy = y + i * lh; d.rounded_rectangle((xt + c * cw + 1, yy + lh * .16, xt + c * cw + max(4, cw * .16), yy + lh * .84), 2, fill=(255, 236, 160, 255))
    # tela: resultado do programa
    ys = max(y + len(linhas) * lh + 14, 0); 
    if saida is not None:
        ns = max(1, len(saida)); fs = fonte('mono', int(min(tam, 40))); lhs = int(fs.size * 1.36); hs = ns * lhs + 44; ys = h - 34 - hs
        d.rounded_rectangle((X0 - 14, ys, w - 32, h - 34), 12, fill=(9, 13, 12, 255), outline=(88, 104, 96, 255), width=2); fr = fonte('cordelr', 24); d.text((w - 46, ys + 19), rotulo, font=fr, fill=(128, 146, 136, 255), anchor='rm')
        for i, s in enumerate(saida):
            x = X0 + 4; ps = s if isinstance(s, list) else [s]
            for (t, c) in ps: d.text((x, ys + 26 + i * lhs + lhs / 2), t, features=SL, font=fs, fill=tuple(COR.get(c, c)) + (255,), anchor='lm'); x += fs.getlength(t)
    return im
def cresce(linhas, lin, col): return [l if i < lin else (l[:col] if i == lin else '') for i, l in enumerate(linhas)]
# --------------------------------------------------------------------------------------------- folheto de cordel
PAPEL = {1: (244, 190, 58), 2: (88, 190, 160), 3: (240, 138, 150), 4: (240, 146, 74), 5: (120, 182, 220), 0: (238, 222, 184)}
def tinta(im, forca=.5, seed=0):   # borda irregular e falhas de impressão em madeira
    a = np.asarray(im).astype('f4'); h, w = a.shape[:2]; r = np.random.default_rng(seed); n = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype('f4'), (0, 0), 1.6); n /= n.std(); g = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype('f4'), (0, 0), 5); g /= g.std()
    al = a[..., 3] / 255; bl = cv2.GaussianBlur(al, (0, 0), 1.3); m = np.clip((bl + n * .10 * forca * 2 - .5) * 5 + .5, 0, 1); m *= 1 - np.clip((n + g * .6) - 2.35, 0, 1) * .8 * forca * 2; a[..., 3] = 255 * np.clip(m, 0, 1); return Image.fromarray(a.astype('u1'), 'RGBA')
def papel(w, h, cor, seed=0):
    r = np.random.default_rng(seed); n = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype('f4'), (0, 0), 1.1) * 7 + cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (h // 8 + 2, w // 8 + 2)).astype('f4'), (0, 0), 5), (w, h), interpolation=cv2.INTER_CUBIC) * 60
    Y, X = np.mgrid[0:h, 0:w]; d = np.minimum(np.minimum(X, w - 1 - X), np.minimum(Y, h - 1 - Y)).astype('f4'); a = np.array(cor, 'f4')[None, None] + n[..., None]; a *= (1 - .16 * np.exp(-d / 16))[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype('u1')).convert('RGBA')
def gravura(n, W, H, cor):   # xilogravura: só a tinta preta, recortada no desenho e encaixada em W x H
    p = f'{TX}/{n}.png'
    if not os.path.exists(p): return None
    g = np.asarray(Image.open(p).convert('RGB')).astype('f4'); l = (g * [.299, .587, .114]).sum(2); claro = np.percentile(l, 80); esc = np.percentile(l, 2); al = np.clip((claro * .78 - l) / max(1, claro * .78 - esc) * 1.5, 0, 1).astype('f4')
    m = (cv2.boxFilter((al > .5).astype('f4'), -1, (9, 9)) > .12).astype('u1'); _, lb, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((21, 21), 'u1'))); ink = np.bincount(lb.ravel(), weights=m.ravel()); ink[0] = 0; ok = [i for i in range(1, len(st)) if ink[i] > ink.max() * .06]; m = m * np.isin(lb, ok); ys, xs = np.flatnonzero(m.sum(1) > 6), np.flatnonzero(m.sum(0) > 6); al = al[max(0, ys[0] - 4):ys[-1] + 5, max(0, xs[0] - 4):xs[-1] + 5]; k = min(W / al.shape[1], H / al.shape[0]); al = cv2.resize(al, (int(al.shape[1] * k), int(al.shape[0] * k)), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    o = np.zeros((H, W, 4), 'u1'); o[..., :3] = (28, 20, 16); y, x = (H - al.shape[0]) // 2, (W - al.shape[1]) // 2; o[y:y + al.shape[0], x:x + al.shape[1], 3] = (np.clip(al, 0, 1) * 255).astype('u1'); return Image.fromarray(o, 'RGBA')
def folheto(aula, verbo, cmd, w=984, h=560, cor=None, pequeno=False):   # deitado: gravura à esquerda, título à direita
    cor = cor or PAPEL[aula]; im = papel(w, h, cor, aula); t = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(t); P = (28, 20, 16, 255); d.rectangle((16, 16, w - 17, h - 17), outline=P, width=7); d.rectangle((28, 28, w - 29, h - 29), outline=P, width=2)
    lg = 512; g = gravura(f'x{aula}', lg, h - 90, cor)
    if g: t.alpha_composite(g, (46, 45))
    x0 = 46 + lg + 16; W = w - x0 - 58; cx = x0 + W / 2; d = ImageDraw.Draw(t)
    f1 = fonte('cordel', 74); d.text((cx, 92), 'PYTHON', font=_cabe('PYTHON', 'cordel', W, 150), fill=P, anchor='mm') ; f = _cabe('NA IGNORÂNCIA', 'cordel', W, 90); d.text((cx, 180), 'NA IGNORÂNCIA', font=f, fill=P, anchor='mm')
    d.rectangle((x0 + 4, 226, x0 + W - 4, 296), fill=P); d.text((cx, 262), f'AULA {aula}', font=fonte('cordel', 58), fill=cor + (255,), anchor='mm')
    d.text((cx, 382), verbo, font=_cabe(verbo, 'cordel', W, 140), fill=P, anchor='mm'); d.text((cx, 482), cmd, font=_cabe(cmd, 'monox', W, 52), fill=P, anchor='mm')
    im.alpha_composite(tinta(t, .5, aula)); return im
def _cabe(s, n, w, mx):
    t = mx
    while t > 12 and fonte(n, t).getlength(s) > w: t -= 2
    return fonte(n, t)
def mini(aula, verbo, w=188, h=262):   # folheto em pé, pequeno
    k = 3; W, H = w * k, h * k; cor = PAPEL[aula]; im = papel(W, H, cor, aula + 10); t = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(t); P = (28, 20, 16, 255); d.rectangle((12, 12, W - 13, H - 13), outline=P, width=8)
    g = gravura(f'x{aula}', W - 64, H - 290, cor)
    if g: t.alpha_composite(g, (32, 142))
    d = ImageDraw.Draw(t); d.rectangle((12, 40, W - 12, 128), fill=P); d.text((W / 2, 86), f'AULA {aula}', font=fonte('cordel', 76), fill=cor + (255,), anchor='mm'); d.text((W / 2, H - 88), verbo, font=_cabe(verbo, 'cordel', W - 76, 124), fill=P, anchor='mm')
    im.alpha_composite(tinta(t, .45, aula)); return im.resize((w, h), Image.LANCZOS)
# --------------------------------------------------------------------------------------------- letreiro
def letreiro(s, tam, cor=(255, 211, 74), borda=(24, 16, 12), larg=11, n='cordel', sombra=8):
    f = fonte(n, tam); x0, y0, x1, y1 = f.getbbox(s, stroke_width=larg); m = 26; w, h = x1 - x0 + 2 * m, y1 - y0 + 2 * m; im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    if sombra:
        z = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(z).text((m - x0, m - y0 + sombra), s, font=f, fill=(0, 0, 0, 170), stroke_width=larg, stroke_fill=(0, 0, 0, 170)); im.alpha_composite(z.filter(ImageFilter.GaussianBlur(5)))
    ImageDraw.Draw(im).text((m - x0, m - y0), s, font=f, fill=cor + (255,), stroke_width=larg, stroke_fill=borda + (255,)); return im
