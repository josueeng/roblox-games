# tratamento de estudio da locucao: graves limpos, presenca, ar, de-esser, compressao leve e sala discreta
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, lfilter, fftconvolve
SR = 48000


def pico(x, f, g, q):
    A, w = 10 ** (g / 40), 2 * np.pi * f / SR; al = np.sin(w) / (2 * q); c = np.cos(w)
    b, a = [1 + al * A, -2 * c, 1 - al * A], [1 + al / A, -2 * c, 1 - al / A]
    return lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=0)


def prat(x, f, g, alto=True, s=.8):
    A, w = 10 ** (g / 40), 2 * np.pi * f / SR; c = np.cos(w); al = np.sin(w) / 2 * np.sqrt((A + 1 / A) * (1 / s - 1) + 2); r = 2 * np.sqrt(A) * al; k = 1 if alto else -1
    b = [A * ((A + 1) + k * (A - 1) * c + r), -2 * k * A * ((A - 1) + k * (A + 1) * c), A * ((A + 1) + k * (A - 1) * c - r)]
    a = [(A + 1) - k * (A - 1) * c + r, 2 * k * ((A - 1) - k * (A + 1) * c), (A + 1) - k * (A - 1) * c - r]
    return lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=0)


def corta(x, f, tipo, o=4):
    return sosfilt(butter(o // 2, f, tipo, fs=SR, output='sos'), x, axis=0)


def segue(e, at, re):
    """envelope em dB com ataque e soltura (s), em passos de 1 ms"""
    a, r, o, v = np.exp(-.001 / at), np.exp(-.001 / re), np.empty_like(e), e[0]
    for i, z in enumerate(e):
        c = a if z > v else r
        v = c * v + (1 - c) * z
        o[i] = v
    return o


def env(x, jan=.005):
    h, w = SR // 1000, int(jan * SR); c = np.cumsum(np.pad(x ** 2, (w, 0))); n = len(x) // h
    i = np.arange(n) * h
    return 10 * np.log10((c[i + w] - c[i]) / w + 1e-10)


def aplica(x, g):
    """ganho em dB por ms"""
    t = np.arange(len(x)) / (SR / 1000)
    g = 10 ** (np.interp(t, np.arange(len(g)), g) / 20)
    return x * (g if x.ndim == 1 else g[:, None])


def comp(x, lim, raz, at, re, joelho=6):
    e = segue(env(x, .010), at, re); d = e - lim
    y = np.where(d < -joelho / 2, 0, np.where(d > joelho / 2, d * (1 - 1 / raz), (1 - 1 / raz) * (d + joelho / 2) ** 2 / (2 * joelho)))
    return aplica(x, -y), y


def sala(x, seg=.16, corte=6500):
    """reflexoes curtas de um estudio tratado"""
    r = np.random.default_rng(5); n = int(seg * SR); t = np.arange(n) / SR
    o = []
    for c in range(2):
        h = r.standard_normal(n) * np.exp(-t / .030) * .25
        for a in (.0031, .0047, .0069, .0093, .0127, .0171, .0229):
            i = int((a + r.uniform(-.0004, .0004)) * SR); h[i:i + 3] += r.choice([-1, 1]) * np.exp(-a / .012) * 2.2
        h[:int(.0022 * SR)] = 0
        h = corta(corta(h, corte, 'low'), 220, 'high'); o.append(fftconvolve(x, h / np.sqrt((h ** 2).sum()))[:len(x)])
    return np.stack(o, 1)


def trata(x, pres=5., ar=6., grave=-5., exc=.0, sal=-26.):
    x = corta(x, 72, 'high'); x = pico(x, 112, grave, .8); x = pico(x, 290, 1.2, .9); x = pico(x, 880, -1.6, .9)
    x = pico(x, 4600, pres, .75); x = prat(x, 7200, ar, True, .8)
    if exc:  # harmonicos discretos acima de 6 kHz, como a saturacao de um pre-amplificador
        b = sosfiltfilt(butter(4, [2400, 6000], 'band', fs=SR, output='sos'), x); k = np.abs(b).max() + 1e-9
        h = np.tanh(3.2 * b / k + .25) * k; h = sosfiltfilt(butter(4, 6200, 'high', fs=SR, output='sos'), h); x = x + h * exc
    # de-esser: segura so o excesso de sibilancia
    s = sosfiltfilt(butter(4, [5200, 10500], 'band', fs=SR, output='sos'), x); es, ev = env(s, .008), env(x, .020)
    d = segue(np.clip(es - (np.percentile(es[ev > np.percentile(ev, 60)], 93)), 0, 9), .002, .040) * .8
    x = x - s + aplica(s, -d)
    r = env(x, .010); alvo = np.percentile(r, 90)
    x, g1 = comp(x, alvo - 9, 2.4, .010, .130)
    # segundo estagio, rapido: segura so os picos das silabas fortes
    r = env(x, .002); x, g2 = comp(x, np.percentile(r, 97) - 1.0, 5., .0008, .060, 5)
    x = x / np.sqrt((x[np.abs(x) > .02 * np.abs(x).max()] ** 2).mean()) * .12
    k = .12 * 10 ** (11.5 / 20)  # arredonda o que sobra acima de 11,5 dB da media
    x = np.where(np.abs(x) < k * .7, x, np.sign(x) * (k * .7 + k * .3 * np.tanh((np.abs(x) - k * .7) / (k * .3))))
    y = np.stack([x, x], 1)
    if sal: y = y + sala(x) * 10 ** (sal / 20)
    return y, float(np.percentile(g1, 95)), float(d.max())


if __name__ == '__main__':
    import sys
    V = dict(v0=None, v1=dict(pres=3.5, ar=4., grave=-4.), v2=dict(pres=6., ar=7.5, grave=-5.), v3=dict(pres=6., ar=6., grave=-5., exc=.5), v4=dict(pres=8., ar=10., grave=-6.))
    x, sr = sf.read('../voz3/locucao.wav'); x = x[:int(29.6 * SR)]
    for k, p in V.items():
        y, a, b = trata(x, **p) if p else (np.stack([x, x], 1) * .3, 0, 0)
        y = y / np.abs(y).max() * .8; sf.write(f'{k}.wav', y.mean(1), SR); print(k, 'compressao p95 %.1f dB, de-esser max %.1f dB' % (a, b))
