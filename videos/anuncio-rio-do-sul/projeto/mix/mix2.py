# mixagem do anuncio: locucao tratada, trilha editada no compasso e sons reais gravados (BigSoundBank)
# uso: mix2.py saida.wav        (le ui/tempo.json, voz3/locucao.wav, musica/mp3/our_world.mp3)
import os
import sys, json, subprocess as sp, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import resample_poly
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from voz import SR, trata, pico, prat, corta, env, segue, aplica, sala

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
T = json.load(open(S + 'ui/tempo.json'))
N = int(round(T['fim'] * SR))
sai = sys.argv[1] if len(sys.argv) > 1 else 'mix.wav'
db = lambda v: 10 ** (v / 20)


def le(f):
    b = sp.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(b, 'f4').reshape(-1, 2).astype('f8')


def rampa(x, a, b):
    x = x.copy()
    n, m = int(a * SR), int(b * SR)
    if n:
        x[:n] *= (np.sin(np.linspace(0, np.pi / 2, n)) ** 2)[:, None]
    if m:
        x[-m:] *= (np.cos(np.linspace(0, np.pi / 2, m)) ** 2)[:, None]
    return x


# ---------- voz ----------
v, _ = sf.read(S + 'voz3/locucao.wav')
v = np.pad(v, (0, max(0, N - len(v))))[:N]
voz, _, _ = trata(v, pres=6., ar=6., grave=-5., exc=.5, sal=-26.)

# ---------- trilha: 0 a 19,5 s = parte calma; 19,5 s em diante = parte cheia, no mesmo acorde ----------
m = le(S + 'musica/mp3/our_world.mp3')
V = T['m1']  # virada
X = int(.030 * SR)
a = m[int((32 - V) * SR):int(32 * SR) + X]
b = m[int(56 * SR) - X:int((56 + T['fim'] - V + .5) * SR)]
mus = np.zeros((N + SR, 2))
mus[:len(a)] += rampa(a, .25, 2 * X / SR)
k = int(V * SR) - X
mus[k:k + len(b)] += rampa(b, 2 * X / SR, 0)[:len(mus) - k]
# o prato que anuncia a virada, so os agudos
r = corta(m[int(54.4 * SR):int(56 * SR)], 3500, 'high')
k = int(V * SR) - len(r)
mus[k:k + len(r)] += rampa(r, .35, .01) * .9
mus = mus[:N]
mus = pico(mus, 2600, -3., .8)
mus = pico(mus, 260, -2., .9)
mus = prat(mus, 6500, 4., True)
mus = corta(mus, 38, 'high')
# equilibrio entre as partes e desenho de volume
tm = np.arange(N) / SR
aut = np.interp(tm, [0, 3.4, 5.4, 5.6, V - .02, V + .02, T['preco'], T['fim']], [4.5, 3.5, 2.5, 1.5, 1.0, -1.5, -1.5, -1.5])
mus *= db(aut)[:, None]
# a trilha abre espaco para a voz
e = segue(env(voz.mean(1), .030), .050, .380)
d = np.clip((e - (np.percentile(e, 80) - 26)) / 16, 0, 1)
abre = -7.5 * d
mus = aplica(mus, abre)
f = int(1.7 * SR)
mus[-f:] *= (np.cos(np.linspace(0, np.pi / 2, f)) ** 1.6)[:, None]

# ---------- sons reais ----------
fx = np.zeros((N + SR, 2))
_c = {}


def som(i, de, dur, em, nivel, pan=0., modo='pico', hp=90, lp=None, ent=.004, sai_=.03, vel=1., teto=-21.):
    """trecho 'de' a 'de+dur' da gravacao i, no instante 'em'; nivel em dBFS de pico ou de media"""
    if i not in _c:
        _c[i] = le(S + f'som/bsb/{i}.mp3')
    x = _c[i][int(de * SR):int((de + dur) * SR)]
    if vel != 1:
        q = np.arange(0, len(x) - 1, vel)
        x = np.stack([np.interp(q, np.arange(len(x)), x[:, c]) for c in range(2)], 1)
    x = corta(x, hp, 'high')
    if lp:
        x = corta(x, lp, 'low')
    x = rampa(x, min(ent, len(x) / SR / 2), min(sai_, len(x) / SR / 2))
    ref = np.abs(x).max() if modo == 'pico' else np.sqrt((x ** 2).mean())
    g = db(nivel) / (ref + 1e-9)
    if modo != 'pico':  # estalos nunca passam de um teto, para nao disputar com a voz
        g = min(g, db(teto) / (np.percentile(np.abs(x), 99.95) + 1e-9))
        t_ = db(teto)
        x = np.tanh(x * g / t_) * t_
    else:
        x = x * g
    x = x * np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * np.sqrt(2)
    k = int(em * SR)
    if k < 0:
        x, k = x[-k:], 0
    x = x[:len(fx) - k]
    fx[k:k + len(x)] += x


R = np.random.default_rng(3)
# cafeteria ao fundo nas cenas da cliente
som('2561', 41., T['prisma'] + .1, 0., -43, modo='media', hp=160, lp=7000, ent=.4, sai_=.7)
som('2561', 60., T['m1'] - T['cliente'] + .3, T['cliente'] - .1, -42, modo='media', hp=160, lp=7000, ent=.15, sai_=.3)
# dedo digitando a busca no celular
q = [.24, .54, .79, 1.01, 1.35, 1.62, 1.99, 2.34, 2.55, 2.77, 2.95, 3.26, 3.52]
n = 13
for i in range(n):
    som('2650', q[i] - .012, .11, T['tecla0'] + (T['tecla1'] - T['tecla0']) * (i + .25 * R.random()) / n - .012, -25 + R.uniform(-2, 1.5), pan=.18, hp=220, sai_=.05)
som('1742', .085, .10, T['tecla1'] + .22, -27, pan=.18)
# passagens: ar em movimento, bem discreto
som('0128', 0., .5, T['s1b'] - .17, -27, pan=-.1, lp=5200, vel=.8, sai_=.1)
som('0128', 0., .5, T['prisma'] - .20, -24, pan=.1, lp=2600, vel=.55, sai_=.2)
som('0128', 0., .5, T['prisma'] + .58, -26, pan=.15, lp=3000, vel=.55, ent=.08, sai_=.25)  # a luz desliza ate o prisma
som('0128', 0., .5, T['faixas'] - .02, -23, pan=-.25, lp=7000, vel=1.0, sai_=.1)
som('0128', 0., .5, T['faixas'] + .16, -26, pan=.25, lp=7000, vel=1.15, sai_=.1)
for c, p in (('texto', .3), ('fotos', .3), ('codigo', .3)):
    som('0128', 0., .5, T[c] - .03, -28, pan=p, lp=6000, vel=1.1, sai_=.1)
# os quatro trabalhos ao mesmo tempo, baixinho, e depois um por vez
som('1426', 3.0, 1.5, T['faixas'] + .1, -42, pan=-.45, modo='media', hp=250, ent=.2, sai_=.1)
som('1731', 4.4, 1.5, T['faixas'] + .1, -43, pan=.35, modo='media', hp=200, ent=.2, sai_=.1)
som('1426', 5.0, T['texto'] - T['design'] + .1, T['design'], -36.5, pan=-.18, modo='media', hp=250, ent=.03, sai_=.10)
som('1731', 6.0, T['fotos'] - T['texto'] + .05, T['texto'], -36, pan=.12, modo='media', hp=160, ent=.03, sai_=.08)
som('0307', .0, .4, T['fotos'] + .19, -17, pan=.2, hp=140, sai_=.12)  # a tela escurece no disparo
som('0307', .0, .4, T['fotos'] + .86, -23, pan=.25, hp=140, sai_=.12)
som('1731', 12.2, .95, T['codigo'] + .02, -36, pan=-.12, modo='media', hp=160, ent=.02, sai_=.10)
som('1738', .085, .2, T['codigo'] + .60, -20, pan=.05, sai_=.08)
som('0128', 0., .5, T['mao'] - .33, -25, pan=0., lp=5000, vel=.85, sai_=.1)
# toque no botao e conversa abrindo
tq = T['mao'] + 1.
som('2650', 1.99 - .012, .16, tq - .006, -15, hp=110, sai_=.08)
som('0128', 0., .5, tq + .02, -29, pan=.2, lp=7000, vel=1.2, sai_=.1)
# mensagens
som('0128', 0., .5, T['msg1'] - .12, -28, pan=.3, vel=1.35, sai_=.1)
som('1742', .085, .10, T['msg1'] + .04, -24, pan=.2)
som('1035', .08, .42, T['msg2'] - .02, -25, pan=-.1, hp=120, ent=.01, sai_=.10)
# comercio da regiao: cada lugar com o seu som
som('0410', .20, 1.1, T['m1'] + .04, -34, pan=-.2, modo='media', hp=300, ent=.05, sai_=.25)
som('2747', 12.6, T['m3'] - T['m2'] + .1, T['m2'], -34, pan=.2, modo='media', hp=200, ent=.03, sai_=.10)
som('0890', 8.2, T['m4'] - T['m3'] + .08, T['m3'], -34, pan=.25, modo='media', hp=200, ent=.03, sai_=.09)
som('0485', 6.8, T['preco'] - T['m4'] + .2, T['m4'], -33, pan=-.1, modo='media', hp=200, ent=.03, sai_=.2)
# oferta e assinatura
som('0128', 0., .5, T['preco'] - .02, -23, lp=4200, vel=.75, sai_=.15)
som('0128', 0., .5, T['cartao'] - .05, -29, lp=5000, vel=.9, sai_=.1)
som('1738', .085, .2, T['cartao'] + .52, -24, sai_=.08)
fx = fx[:N]

# ---------- soma, volume e pico ----------
med = pyln.Meter(SR)
sf.write('p_voz.wav', voz, SR, subtype='FLOAT')
lv = med.integrated_loudness(voz)
fala = d > .75
g = np.repeat(fala, SR // 1000)[:N]
g = np.pad(g, (0, N - len(g)))
lm = med.integrated_loudness(mus[g])
GM = (lv - 14.0) - lm  # trilha 14 dB abaixo da voz enquanto ela fala
mus *= db(GM)
fx *= .12 / .12
x = voz + mus + fx


def pico_real(x):
    return np.abs(resample_poly(x, 4, 1, axis=0)).max(1)[:4 * len(x)].reshape(-1, 4).max(1)


def limita(x, teto):
    p = pico_real(x)
    g = np.minimum(1, db(teto) / (p + 1e-9))
    w = int(.004 * SR)
    g = minimum_filter1d(g, 2 * w + 1)
    # solta devagar: volta de 1 dB a cada ~12 ms
    s = 10 ** (1 / (20 * .012 * SR))
    o, c = np.empty_like(g), 1.
    for i in range(len(g)):
        c = min(g[i], c * s)
        o[i] = c
    o = uniform_filter1d(o, w)
    return x * o[:, None], 20 * np.log10(o.min())


ganho = db(-14.0 - med.integrated_loudness(x))
for _ in range(4):
    y, red = limita(x * ganho, -2.4)  # folga para o AAC, que passa do pico em ate 0,8 dB
    l = med.integrated_loudness(y)
    ganho *= db(-14.0 - l)
sf.write(sai, y, SR, subtype='PCM_24')
for n_, z in (('voz', voz), ('trilha', mus), ('sons', fx)):
    sf.write(f'stem_{n_}.wav', z * ganho, SR, subtype='FLOAT')
s_ = lambda z: med.integrated_loudness(z * ganho)
print('master %.2f LUFS, pico real %.2f dBTP, limitador ate %.1f dB' % (l, 20 * np.log10(pico_real(y).max()), red))
print('voz %.1f LUFS | trilha sob a voz %.1f LUFS (%.1f dB abaixo) | trilha livre %.1f LUFS | sons %.1f LUFS' % (s_(voz), s_(mus[g]), s_(voz) - s_(mus[g]), s_(mus[~g]), s_(fx)))
