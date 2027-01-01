# Capa e foto de perfil da página no Facebook. uso: capa_pagina.py capa saida.png | capa_pagina.py perfil saida.png
# A capa é 16:9 (2048x1152) e o que importa cabe na faixa do meio (2,7:1), porque o Facebook corta em 16:9, 2,4:1 e 2,7:1. O canto de baixo à esquerda fica livre para a foto de perfil.
import sys, os, math, numpy as np, cv2
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
from quadro import *; from quadro import _cabe
W, H = 2048, 1152; PRETO = (28, 20, 16); AMARELO = (250, 196, 52); CREME = (252, 244, 224)
CENA = dict(arq='capa_cena', escala=1.28, dx=368, dy=128, poste=1310, vareta=[(421.6, 281.9), (432.2, 272.4), (548.7, 393.4), (535.2, 405.5)])   # a foto entra reduzida, encostada embaixo à direita: sobra parede para o título e folga acima do chapéu; vareta: contorno na foto original; poste: onde acaba a madeira em pé da prateleira
MODNET = os.environ.get('MODNET', '/tmp/claude-0/s/656662862081/scratchpad/prof/baixado/modelos/modnet.onnx')
def pessoa(im):   # recorte de quem está na frente da parede
    import onnxruntime as ort
    M = ort.InferenceSession(MODNET, providers=['CPUExecutionProvider']); h, w = im.shape[:2]; L = int(round(w * 640 / h / 32) * 32); x = cv2.resize(im, (L, 640), interpolation=cv2.INTER_AREA)[..., ::-1].astype('f4') / 127.5 - 1
    return cv2.resize(M.run(None, {M.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0][0, 0], (w, h), interpolation=cv2.INTER_CUBIC).clip(0, 1)
def estende(f, D, T):   # continua a parede para a esquerda e para cima: luz suave da borda + textura de outro trecho da mesma parede
    h, w = f.shape[:2]; alta = f - cv2.GaussianBlur(f, (0, 0), 12); g = cv2.copyMakeBorder(f, 0, 0, D, 0, cv2.BORDER_REFLECT_101); m = np.clip((D + 26 - np.arange(w + D)) / 52, 0, 1).astype('f4')[None, :, None]
    lisa = cv2.GaussianBlur(cv2.copyMakeBorder(cv2.GaussianBlur(f, (0, 0), 26), 0, 0, D, 0, cv2.BORDER_REFLECT_101), (0, 0), 20); tx = np.zeros_like(g); L = D + 60; tx[:, :L] = np.roll(alta[:, 30:30 + L], h // 3, 0)[::-1]; g = g * (1 - m) + (lisa + tx) * m
    linha = cv2.GaussianBlur(g[:6].mean(0, keepdims=True), (0, 0), 1.6); topo = np.repeat(linha, T + 24, 0); p = CENA['poste']; macia = linha.copy(); macia[:, p:] = cv2.GaussianBlur(linha[:, p:], (0, 0), 90, borderType=cv2.BORDER_REPLICATE); k = np.clip((T + 8 - np.arange(T + 24)) / 62, 0, 1)[:, None, None].astype('f4') ** .8; topo = topo * (1 - k) + macia * k   # as sombras dos potes somem aos poucos para cima
    tx = np.tile(tx[200:200 + T + 24, 20:20 + 300], (1, (w + D) // 300 + 1, 1))[:, :w + D]; borda = np.clip((np.arange(T + 24)[:, None, None] - T) / 24, 0, 1).astype('f4')
    o = np.concatenate([np.zeros((T, w + D, 3), 'f4'), g], 0); o[:T + 24] = (topo + tx * .8) * (1 - borda) + o[:T + 24] * borda; return o
def cena(rapido=False):   # devolve a cena montada em 2048x1152 (RGB) e a máscara do que fica na frente do letreiro; a ampliação fica guardada
    c = f'{AQ}/imagens/{CENA["arq"]}'; im = cv2.imread(c + '.png'); E = CENA['escala']; h, w = (round(v * E) for v in im.shape[:2]); cub = cv2.resize(im, (w, h), interpolation=cv2.INTER_CUBIC).astype('f4')
    if rapido: f = cub
    else:
        if not os.path.exists(c + '_4x.png'):
            from nitidez import rede, sobe
            cv2.imwrite(c + '_4x.png', (sobe(rede(0.), im) * 255 + .5).astype('u1'))
        f = .62 * cv2.resize(cv2.imread(c + '_4x.png'), (w, h), interpolation=cv2.INTER_AREA).astype('f4') + .38 * cub
    a = cv2.resize(pessoa(im), (w, h), interpolation=cv2.INTER_CUBIC); s = np.zeros((h, w), 'u1')
    if CENA['vareta']: cv2.fillPoly(s, [np.int32([(round(x * E * 16), round(y * E * 16)) for x, y in CENA['vareta']])], 255, cv2.LINE_AA, 4)
    a = np.maximum(a, cv2.GaussianBlur(s, (0, 0), .8) / 255.).astype('f4'); f = estende(f, CENA['dx'], CENA['dy'])[:H, :W]; a = cv2.copyMakeBorder(a, CENA['dy'], 0, CENA['dx'], 0, cv2.BORDER_CONSTANT, value=0)[:H, :W]; assert f.shape[:2] == (H, W), f.shape
    r = cv2.GaussianBlur(np.random.default_rng(1).normal(0, 1, (H, W)).astype('f4'), (0, 0), .9); r /= r.std(); l = f.mean(2) / 255; f = np.clip(f + (r * 2.2 * (.5 + .9 * np.clip(1 - np.abs(l - .45) * 1.6, 0, 1)))[..., None], 0, 255); return f[..., ::-1].copy(), np.clip(a, 0, 1)
def camada(fn, forca, seed):   # uma cor só, com a tinta gasta da xilogravura
    t = Image.new('RGBA', (W, H), (0, 0, 0, 0)); fn(ImageDraw.Draw(t)); return np.asarray(tinta(t, forca, seed)).astype('f4')[..., 3:] / 255
def capa(chip=None, x0=88, L=884, topo=238, rapido=False):
    o, frente = cena(rapido); foto = o.copy(); l = o @ np.array([.299, .587, .114], 'f4'); luz = np.clip(cv2.GaussianBlur(l, (0, 0), 2) / np.median(l[230:740, x0:x0 + 700]), .35, 1.5)[..., None]   # a luz e as marcas da parede passam pela tinta
    def pinta(o, a, cor, luz, op): a = a * op; return o * (1 - a) + np.array(cor, 'f4')[None, None] * luz * a
    tag = 'PROGRAMAÇÃO DO ZERO, NO GRITO'; f1 = _cabe('PYTHON', 'cordel', L, 460); f2 = _cabe('NA IGNORÂNCIA', 'cordel', L, 320); f3 = _cabe(tag, 'cordel', L - 50, 120)
    alto = lambda f, s: -f.getbbox(s, anchor='ls')[1]; y1 = topo + alto(f1, 'PYTHON'); y2 = y1 + 52 + alto(f2, 'NA IGNORANCIA'); yf = y2 + 36; hf = alto(f3, 'H'); alt = hf + 44
    T = lambda k: (lambda d: (d.text((x0 + k, y1 + k), 'PYTHON', font=f1, fill=(0, 0, 0, 255), anchor='ls'), d.text((x0 + k, y2 + k), 'NA IGNORÂNCIA', font=f2, fill=(0, 0, 0, 255), anchor='ls')))
    for k in range(2, 16, 2): o = pinta(o, camada(T(k), .3, 4), PRETO, luz, .96)
    o = pinta(o, camada(T(0), .4, 5), AMARELO, np.clip(luz * 1.04, .4, 1.3), .98)
    o = pinta(o, camada(lambda d: d.rectangle((x0, yf, x0 + L, yf + alt), fill=(0, 0, 0, 255)), .45, 6), PRETO, luz, .96); o = pinta(o, camada(lambda d: d.text((x0 + L / 2, yf + alt / 2 + hf / 2), tag, font=f3, fill=(0, 0, 0, 255), anchor='ms'), .25, 7), CREME, np.clip(luz, .7, 1.15), .98)
    if chip:   # plaquinha creme com letra de código, como nas capas das aulas
        f4 = fonte('monox', 40); lc = f4.getlength(chip) + 52; xd = x0 + L - 6; y4 = yf + alt - 16; q = Image.fromarray(np.clip(o, 0, 255).astype('u1')).convert('RGBA'); z = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(z).rounded_rectangle((xd - lc + 5, y4 + 9, xd + 5, y4 + 77), 12, fill=(0, 0, 0, 120)); q.alpha_composite(z.filter(ImageFilter.GaussianBlur(5)))
        z = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(z).rounded_rectangle((xd - lc, y4, xd, y4 + 68), 12, fill=(250, 244, 228, 255), outline=PRETO + (255,), width=6); q.alpha_composite(z); ImageDraw.Draw(q).text((xd - lc / 2, y4 + 33), chip, font=f4, fill=PRETO + (255,), anchor='mm'); o = np.asarray(q.convert('RGB')).astype('f4')
    m = frente[..., None]; o = o * (1 - m) + foto * m   # vareta e pessoa na frente do letreiro
    return Image.fromarray(np.clip(o + .5, 0, 255).astype('u1'))
def perfil(placa='sp_dedo', cor=PAPEL[1], e=.98, px=590, py=540, lado=1080):
    from placas import PLACAS
    im = papel(lado, lado, cor, 41); t = Image.new('RGBA', (lado, lado), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    for k in range(0, 36, 2): a, b = (math.radians(k * 10 + 1.2), math.radians(k * 10 + 8.8)); d.polygon([(px, py), (px + 1700 * math.cos(a), py + 1700 * math.sin(a)), (px + 1700 * math.cos(b), py + 1700 * math.sin(b))], fill=(28, 20, 16, 40))
    im.alpha_composite(tinta(t, .5, 1)); f = cv2.imread(f'{AQ}/imagens/{placa}_2x.png'); a = cv2.resize(cv2.imread(f'{AQ}/imagens/{placa}_alfa.png', 0), (f.shape[1], f.shape[0]), interpolation=cv2.INTER_CUBIC); x, y, _ = (v * 2 for v in PLACAS[placa]['rosto']); M = np.float32([[e, 0, px - x * e], [0, e, py - y * e]])
    g = cv2.warpAffine(f, M, (lado, lado), flags=cv2.INTER_AREA if e < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)[..., ::-1]; m = cv2.warpAffine(a, M, (lado, lado)).astype('f4') / 255; m = np.clip((cv2.GaussianBlur(cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))), (0, 0), .9) - .06) / .88, 0, 1); g = np.clip(((g.astype('f4') / 255 - .5) * 1.08 + .5) * 255, 0, 255)   # borda encolhida: sem franja escura
    b = cv2.GaussianBlur(cv2.dilate((m * 255).astype('u1'), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))), (0, 0), 1.1).astype('f4') / 255; o = np.asarray(im.convert('RGB')).astype('f4'); s = np.roll(cv2.GaussianBlur(b, (0, 0), 20), 16, 0); s[:16] = 0; o *= (1 - .38 * s)[..., None]; o = o * (1 - b[..., None]) + np.array([250, 244, 228.]) * b[..., None]; o = o * (1 - m[..., None]) + g * m[..., None]; return Image.fromarray(np.clip(o, 0, 255).astype('u1'))
if __name__ == '__main__':
    {'capa': capa, 'perfil': perfil}[sys.argv[1]]().save(sys.argv[2], optimize=True); print(sys.argv[1], sys.argv[2])
