# apaga o aviso em ingles que a camera do celular mostra na cena das fotos, quadro a quadro
# o aviso e seguido pelo desenho das letras; o vao recebe a imagem logo acima e logo abaixo dele, com o mesmo grao
import cv2
import numpy as np

REF = 125  # quadro em que os cantos do aviso foram marcados
CANTOS = np.array([[1142.4, 293.6], [1292.4, 353.6], [1279., 382.], [1127., 321.]], 'f4')  # sup. esq., sup. dir., inf. dir., inf. esq.
CAIXA = (1118, 282, 184, 110)  # janela das letras no quadro de referencia
W, H, B = 176, 44, 12  # tamanho do aviso visto de frente e a borda de amostra


def cinza(im):
    return cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), 1.).astype('f4')


def segue(Q):
    """leva o aviso, visto de frente, a sua posicao em cada quadro (precisao menor que um pixel)"""
    w, h = 161, 31
    A0 = cv2.getAffineTransform(np.array([[0, 0], [w, 0], [0, h]], 'f4'), CANTOS[[0, 1, 3]])
    R = cinza(Q[REF])
    mol = cv2.warpAffine(R, A0, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP)
    x, y, lw, lh = CAIXA
    letras = R[y:y + lh, x:x + lw]
    mar = np.zeros_like(letras)
    cv2.fillConvexPoly(mar, np.round(CANTOS - (x, y)).astype('i4'), 1.)
    crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 100, 1e-6)
    out, conf = [None] * len(Q), [0.] * len(Q)
    for ordem in (range(REF, len(Q)), range(REF - 1, -1, -1)):
        M = A0.astype('f4') if ordem[0] == REF else out[REF]
        for k in ordem:
            g = cinza(Q[k])
            # posicao aproximada: procura as letras perto de onde estavam no quadro vizinho
            cx, cy = np.round(M[:, 2] - A0[:, 2]).astype(int) + (x, y)
            j = 20
            X0, Y0 = max(cx - j, 0), max(cy - j, 0)
            r = cv2.matchTemplate(g[Y0:cy + lh + j, X0:cx + lw + j], letras, cv2.TM_CCORR_NORMED, mask=mar)
            p = cv2.minMaxLoc(np.nan_to_num(r, posinf=0, neginf=0))[3]
            melhor = None
            for d in ((X0 + p[0] - x, Y0 + p[1] - y), None):  # parte da busca e, se nao servir, do quadro vizinho
                N = M.copy()
                if d is not None:
                    N[:, 2] = A0[:, 2] + d
                try:
                    c, N = cv2.findTransformECC(mol, g, N, cv2.MOTION_AFFINE, crit, None, 1)
                except cv2.error:
                    continue
                if melhor is None or c > melhor[0]:
                    melhor = c, N
            conf[k] = melhor[0] if melhor else 0.
            out[k] = M = (melhor[1] if melhor else M).copy()
    return out, conf


def linha(x):
    """tira o ruido da amostra e guarda so a linha da grade da camera, que atravessa o aviso"""
    base = cv2.GaussianBlur(cv2.medianBlur(x[None].astype('f4'), 5), (0, 0), 5.)[0]
    d = x - base
    f = np.abs(d).max(-1, keepdims=True)
    return base + d * np.clip((f - 7) / 6, 0, 1)


def limpa(Q):
    Ms, conf = segue(Q)
    w, h = 161, 31
    ex, ey = 5., 4.  # folga em volta do aviso
    alvo = np.array([[B + ex, B + ey], [B + W - ex, B + ey], [B + W - ex, B + H - ey], [B + ex, B + H - ey]], 'f4')
    tam = (W + 2 * B, H + 2 * B)
    v = np.linspace(0, 1, H, dtype='f4')[:, None, None]
    v = v * v * (3 - 2 * v)
    # mascara com beirada macia
    m = np.zeros((tam[1], tam[0]), 'f4')
    m[B:B + H, B:B + W] = 1
    m = cv2.GaussianBlur(m, (0, 0), 1.2)
    sai = []
    for k, im in enumerate(Q):
        c = np.array([[0, 0], [w, 0], [w, h], [0, h]], 'f4') @ Ms[k][:, :2].T + Ms[k][:, 2]
        P = cv2.getPerspectiveTransform(c.astype('f4'), alvo)
        f = cv2.warpPerspective(im.astype('f4'), P, tam, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        cima, baixo = linha(f[B - 5:B - 1].mean(0)), linha(f[B + H + 1:B + H + 7].mean(0))
        o = f.copy()
        o[B:B + H] = cima[None] * (1 - v) + baixo[None] * v
        # grao: o que sobra da faixa de baixo sem as formas grandes
        fx = cv2.warpPerspective(im.astype('f4'), np.array([[1, 0, 0], [0, 1, -(H + 2.)], [0, 0, 1]], 'f4') @ P, tam, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        g = fx - cv2.GaussianBlur(fx, (0, 0), 1.6)
        forte = cv2.dilate((np.abs(g).max(-1) > 5).astype('f4'), np.ones((5, 5)))  # so grao, sem riscos nem objetos
        o[B:B + H] += (g * (1 - cv2.GaussianBlur(forte, (0, 0), 1.))[..., None])[B:B + H]
        volta = np.linalg.inv(P)
        d = im.shape[1], im.shape[0]
        O = cv2.warpPerspective(o, volta, d, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        A = cv2.warpPerspective(m, volta, d, flags=cv2.INTER_LINEAR)[..., None]
        sai.append(np.clip(im * (1 - A) + O * A + .5, 0, 255).astype('u1'))
    return sai, conf


if __name__ == '__main__':
    import sys
    D, n, O = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    import os
    os.makedirs(O, exist_ok=True)
    Q = [cv2.imread(f'{D}/{k:04d}.jpg') for k in range(n)]
    s, conf = limpa(Q)
    print('menor confianca %.3f no quadro %d' % (min(conf), int(np.argmin(conf))))
    for k, im in enumerate(s):
        cv2.imwrite(f'{O}/{k:04d}.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 98, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
