# Mixagem de uma aula: voz + música com paradas nas piadas + sons gravados + ambiente. uso: som.py N saida.wav [musica.wav]
import sys, os, json, numpy as np, soundfile as sf, librosa
from scipy.signal import butter, sosfilt, fftconvolve, sosfiltfilt
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ); import direcao; SR = 48000; B = os.environ.get('SONS', AQ + '/sons')
db = lambda x: 10 ** (x / 20); r0 = np.random.default_rng(11)
def le(n, a=0., d=None):
    y, s = librosa.load(f'{B}/{n}.mp3', sr=SR, mono=True, offset=a, duration=d); return y.astype('f4')
def ponta(y, e=.002, s=.03):
    y = y.copy(); a, b = int(e * SR), int(s * SR); y[:a] *= np.linspace(0, 1, a); y[-b:] *= np.linspace(1, 0, b) ** 1.6; return y
def alto(y, lv=-6): return y * db(lv) / max(1e-6, np.abs(y).max())
def passa(y, f, t): return sosfilt(butter(2, f, t, fs=SR, output='sos'), y).astype('f4')
def banco():
    k = le('2842', .16, .22); teclas = [ponta(alto(librosa.effects.pitch_shift(k, sr=SR, n_steps=float(s)), -9)) for s in (-1.5, -.7, 0, .6, 1.3)]
    sino = ponta(alto(le('2844', .07, 1.3), -8), s=.6); moeda = le('0193', .10, 1.1); gav = le('1500', .80, .45)
    caixa = np.zeros(int(1.3 * SR), 'f4'); caixa[:len(gav)] += alto(gav, -8); z = alto(le('0479', 0.02, 1.2), -9); caixa[int(.10 * SR):int(.10 * SR) + len(z)] += z[:len(caixa) - int(.10 * SR)]; m = alto(moeda, -13); i = int(.26 * SR); caixa[i:i + len(m)] += m[:len(caixa) - i]
    pen = np.zeros(int(.5 * SR), 'f4'); w = alto(le('0362', .02, .30), -15); pen[:len(w)] += w; g = alto(passa(le('1588', 0, .3), 3500, 'low'), -11); pen[int(.10 * SR):int(.10 * SR) + len(g)] += g
    puxa = ponta(alto(le('1819', .22, .5), -14), s=.2); lata = ponta(alto(le('0248', 0, .7), -9), s=.3); porta = ponta(alto(le('1339', 0, .8), -3), s=.3)
    t = np.arange(int(.09 * SR)) / SR; pop = (np.sin(2 * np.pi * (380 * t + 2400 * t ** 2)) * np.exp(-t * 46)).astype('f4') * db(-12)
    t = np.arange(int(.42 * SR)) / SR; soco = (np.sin(2 * np.pi * (52 * t + 34 * (1 - np.exp(-t * 26)) / 26 * 3)) * np.exp(-t * 11)).astype('f4') * db(-5); h = passa(le('1588', 0, .25), 1800, 'low'); soco[:len(h)] += alto(h, -9)
    t = np.arange(int(.5 * SR)) / SR; erro = (np.sign(np.sin(2 * np.pi * 98 * t)) * .5 + np.sin(2 * np.pi * 49 * t)) * np.exp(-t * 5.5); erro = passa(erro.astype('f4'), 1400, 'low'); erro = alto(erro, -12)
    return dict(tecla=teclas, ding=[sino], caixa=[ponta(caixa, s=.3)], pendura=[ponta(pen, s=.1)], puxa=[puxa], papel=[ponta(alto(le('0362', .02, .30), -9), s=.12)], lata=[lata, ponta(alto(le('0249', 0, .6), -9), s=.3)], porta=[porta], pop=[pop], soco=[soco], erro=[erro],
                conta=[ponta(alto(le('3527', 0, .16), -20))], corta=[ponta(alto(le('2862', .08, .55), -7), s=.1)], risco=[ponta(alto(le('2862', .08, .5), -13), s=.1)], jumento=[ponta(alto(le(*direcao.ZURRO[k]), -5), e=.02, s=.18) for k in (0, 1)])
GA = {'tecla': -10, 'pop': -6, 'pendura': 0, 'puxa': -5, 'papel': -5, 'ding': -8, 'caixa': -3, 'erro': -2, 'jumento': -2, 'soco': -5, 'lata': -4, 'porta': -5, 'corta': -6, 'conta': -6}
def sala(y, m=.10):   # bodega pequena: poucas reflexões curtas
    n = int(.32 * SR); t = np.arange(n) / SR; h = r0.normal(0, 1, n) * np.exp(-t * 17); h[:int(.006 * SR)] = 0; h = passa(h.astype('f4'), 5200, 'low'); h /= np.sqrt((h ** 2).sum()); return y + m * fftconvolve(y, h)[:len(y)].astype('f4')
def comprime(y, lim=-21, razao=2.6, at=.004, so=.11, ganho=0.):
    e = np.abs(y); a, b = np.exp(-1 / (at * SR / 16)), np.exp(-1 / (so * SR / 16)); q = e[:len(e) // 16 * 16].reshape(-1, 16).max(1); g = np.zeros_like(q); v = 0.
    for i, x in enumerate(q): v = a * v + (1 - a) * x if x > v else b * v + (1 - b) * x; g[i] = v
    d = 20 * np.log10(g + 1e-9) - lim; r = np.where(d > 0, -d * (1 - 1 / razao), 0) + ganho; r = np.interp(np.arange(len(y)), np.arange(len(r)) * 16 + 8, r); return y * db(r).astype('f4')
def pico_eq(y, f, g, q=1.):
    w = 2 * np.pi * f / SR; A = 10 ** (g / 40); al = np.sin(w) / (2 * q); b = np.array([1 + al * A, -2 * np.cos(w), 1 - al * A]); a = np.array([1 + al / A, -2 * np.cos(w), 1 - al / A]); from scipy.signal import lfilter; return lfilter(b / a[0], a / a[0], y).astype('f4')
def lufs(y):
    import pyloudnorm as pl; return pl.Meter(SR).integrated_loudness(y)
def voz(y, q):
    if np.abs(y).max() < 1e-5: return y
    y = passa(passa(y, 75 if q == 'SP' else 105, 'high'), 75 if q == 'SP' else 105, 'high'); y = pico_eq(y, 260, -2.2, .9); y = pico_eq(y, 3200, 2.4, .8); y = pico_eq(y, 7800, -1.5, 1.2); y = comprime(y); y = y * db(-17.5 - lufs(y)); return sala(comprime(y, -16, 2.2, .002, .08), .085)
def mixa(n, mus):
    L = json.load(open(f'{AQ}/voz/a{n}/linha.json')); D = direcao.dirige(n, L); N = int(L['fim'] * SR); V = np.zeros(N, 'f4')
    for q in ('SP', 'J'):
        y, _ = sf.read(f'{AQ}/voz/a{n}/voz_{q}.wav', dtype='float32'); y = voz(y, q); V[:min(N, len(y))] += y[:N]
    S = np.zeros((N + 4 * SR, 2), 'f4'); K = banco(); cont = {}
    for s in sorted(D['sons'], key=lambda z: z[0]):
        t, nm = s[0], s[1]; g = s[2] if len(s) > 2 else 0; L_ = K[nm]; c = cont.get(nm, 0); cont[nm] = c + 1; y = L_[int(r0.integers(len(L_))) if nm == 'tecla' else (n + c) % len(L_)]; ga = GA.get(nm, -6) + g + (r0.uniform(-2, 1) if nm == 'tecla' else 0)
        i = max(0, int(t * SR)); pan = r0.uniform(-.25, .25) if nm in ('tecla', 'pop') else 0; S[i:i + len(y), 0] += (y * db(ga) * (1 - max(0, pan)))[:len(S) - i]; S[i:i + len(y), 1] += (y * db(ga) * (1 + min(0, pan)))[:len(S) - i]
    # música: cada trecho começa num compasso e para seco na piada
    M = np.zeros((N + SR, 2), 'f4'); info = {}
    if mus:
        x, s0 = sf.read(mus, dtype='float32', always_2d=True); assert s0 == SR; J = json.load(open(mus[:-4] + '.json')); comp = J['compassos']; pos = J.get('entrada', comp[0])
        for k, (a, b) in enumerate(D['musica']):
            a, b = max(0, a), min(L['fim'], b); d = b - a
            if d < .3: continue
            if pos + d + .1 > len(x) / SR: pos = comp[0]
            c = min(comp, key=lambda z: abs(z - pos)); i0 = int(c * SR); y = x[i0:i0 + int((d + .02) * SR)].copy(); f1, f2 = int(.012 * SR), int((.045 if k < len(D['musica']) - 1 else .25) * SR); y[:f1] *= np.linspace(0, 1, f1)[:, None]; y[-f2:] *= np.linspace(1, 0, f2)[:, None] ** 1.3; i = int(a * SR); M[i:i + len(y)] += y[:len(M) - i]; pos = c + d
            if k < len(D['musica']) - 1 and not any(abs(z[0] - b) < .25 and z[1] in ('erro', 'caixa', 'porta', 'corta') for z in D['sons']): r = K['risco'][0] * db(-13); j = max(0, int((b - .05) * SR)); S[j:j + len(r)] += r[:len(S) - j, None]
        M *= db(-20.5 - lufs(M[np.abs(M).max(1) > 1e-4])); M = np.stack([pico_eq(pico_eq(M[:, c], 2600, -3.5, .7), 350, -1.5, .8) for c in (0, 1)], 1)
        e = np.abs(V); w = int(.02 * SR); e = np.convolve(e, np.ones(w) / w, 'same')[::480]; at = np.zeros_like(e); v = 0.
        for i, z in enumerate(e): alvo = 1. if z > .012 else 0.; v += (alvo - v) * (.35 if alvo > v else .045); at[i] = v
        du = np.interp(np.arange(len(M)), np.arange(len(at)) * 480, at); fala_ = du[:N] > .8; g = 10.
        for _ in range(3): d = float(lufs((M[:N] * db(-g * du[:N])[:, None].astype('f4'))[fala_]) - lufs(V[fala_])); g = float(np.clip(g + d + 14, 4, 20))   # música 14 dB abaixo da voz
        M *= db(-g * du)[:, None].astype('f4'); info.update(musica_sob_voz=round(float(lufs(M[:N][fala_]) - lufs(V[fala_])), 1), abaixa=round(g, 1))
    am = le('0097', 0, 40); am = np.tile(passa(am, 180, 'high'), 1 + N // len(am))[:N]; am = am * db(-47 - lufs(am)); O = np.stack([V, V], 1) + S[:N] + M[:N] + np.stack([am, np.roll(am, 960)], 1)
    for t in D.get('estouro', ()):   # batida final
        y = K['soco'][0]; i = int(t * SR); z = min(len(y), N - i)
        if z > 0: O[i:i + z] += y[:z, None] * db(-6)
    if '--niveis' in sys.argv:   # volume momentâneo de cada efeito comparado com a voz
        rv = lufs(V[np.abs(V) > 1e-4]) if np.abs(V).max() > 0 else -20
        for k, v in K.items(): y = v[0]; y = np.tile(y, 1 + int(.45 * SR / len(y))) if len(y) < .45 * SR else y; print('   efeito %-8s %.1f dB em relação à voz' % (k, lufs(y) + GA.get(k, -6) - rv))
    return O, info, L
def limita(O, alvo=-14., teto=-1.6):
    from scipy.signal import resample_poly
    for _ in range(6):
        O = O * db(alvo - lufs(O)); p = np.abs(resample_poly(O, 4, 1, axis=0)).reshape(-1, 4, 2).max((1, 2)); lim = db(teto); g = np.minimum(1, lim / np.maximum(p, 1e-9)); w = int(.004 * SR); import scipy.ndimage as nd; g = nd.minimum_filter1d(g, 2 * w + 1); g = nd.uniform_filter1d(g, w); O = O * g[:, None].astype('f4')
        if abs(lufs(O) - alvo) < .15: break
    return O.astype('f4')
if __name__ == '__main__':
    n = int(sys.argv[1]); O, inf, L = mixa(n, sys.argv[3] if len(sys.argv) > 3 else None); f = int(.03 * SR); O[-f:] *= np.linspace(1, 0, f)[:, None]; O = limita(O); sf.write(sys.argv[2], O, SR, subtype='PCM_24'); print('aula', n, 'LUFS %.2f' % lufs(O), 'pico %.2f' % (20 * np.log10(np.abs(O).max())), inf)
