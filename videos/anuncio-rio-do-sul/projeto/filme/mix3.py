# mixagem do anuncio: locucao tratada, trilha editada no compasso e sons reais gravados (BigSoundBank)
# uso: mix3.py saida.wav        (le tempo.json, voz.wav, musica/mp3/our_world.mp3)
import os
import sys, json, subprocess as sp, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import resample_poly
from scipy.ndimage import minimum_filter1d, uniform_filter1d
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/mix')
from voz import SR, trata, pico, prat, corta, env, segue, aplica, sala

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
T = json.load(open(S + 'filme/tempo.json'))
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
v, _ = sf.read(S + 'filme/voz.wav')
v = np.pad(v, (0, max(0, N - len(v))))[:N]
v = pico(v, 330, -2.4, .7)
voz, _, _ = trata(v, pres=5., ar=6., grave=-5., exc=.5, sal=-26.)

# ---------- trilha: abertura delicada ate 5,5 s, parte com ritmo ate a virada e parte cheia a partir do "Pronto", sempre no mesmo acorde ----------
m = le(S + 'musica/mp3/our_world.mp3')
V, V0 = T['mao'], T['mao'] - 8.                                     # virada; entrada do ritmo (4 compassos antes)
X = int(.030 * SR)
mus = np.zeros((N + SR, 2))


def poe(de, ate, em, ent, sai_, g=1.):
    k = int(round(em * SR)) - X
    y = m[int(round(de * SR)) - X:int(round(ate * SR)) + X] * g
    y = rampa(y, ent, sai_)
    if k < 0:
        y, k = y[-k:], 0
    y = y[:len(mus) - k]
    mus[k:k + len(y)] += y


poe(16. - V0, 16., 0., .25, 2 * X / SR, db(3.2))
poe(24., 32., V0, 2 * X / SR, 2 * X / SR)
poe(56., 56. + T['fim'] - V + .5, V, 2 * X / SR, 0)
r = corta(m[int(54.4 * SR):int(56 * SR)], 3500, 'high')               # o prato que anuncia a virada, so os agudos
k = int(V * SR) - len(r)
mus[k:k + len(r)] += rampa(r, .35, .01) * .9
mus = mus[:N]
mus = pico(mus, 2600, -3., .8)
mus = pico(mus, 260, -2., .9)
mus = prat(mus, 6500, 4., True)
mus = corta(mus, 38, 'high')
# equilibrio entre as partes e desenho de volume
tm = np.arange(N) / SR
aut = np.interp(tm, [0, 3.0, V0 - .1, V0 + .1, V - .02, V + .02, T['preco'], T['fim']], [2.5, 2.0, 1.5, 1.2, 1.0, -1.5, -1.3, -1.5])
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
D_, X_, F_, G_ = T['design'], T['texto'], T['fotos'], T['codigo']
# cobertura saindo do bico e a foto
som('0410', .20, 1.5, 0.0, -35, modo='media', hp=260, ent=.12, sai_=.12)
som('0128', 0., .5, T['foto'] - .14, -29, pan=-.1, lp=4200, vel=.8, sai_=.1)
som('0307', .0, .4, T['clique'] - .01, -15, pan=.05, hp=140, sai_=.12)
# a camera recua, a luz desliza ate o prisma e se abre em cores
som('0128', 0., .5, T['mesa'] - .06, -23, lp=2400, vel=.50, sai_=.25)
som('0128', 0., .5, T['luz'] + .12, -27, pan=.25, lp=3200, vel=.55, ent=.08, sai_=.25)
som('0040', 2.18, .95, T['prisma'] - .08, -31, pan=.25, hp=900, lp=9000, vel=.62, ent=.03, sai_=.7)
# quatro cursores nascem, um depois do outro
for i, (p, vv) in enumerate(((-.35, .84), (-.2, .94), (.2, 1.06), (.35, 1.18))):
    som('1742', .085, .10, T['prisma'] + .19 + i * .10, -26.5 + i * .4, pan=p, vel=vv)
# mergulho ate a tela; as fotos saem da galeria; o esboco aparece
som('0128', 0., .5, T['merg'] + .18, -22, lp=2600, vel=.42, ent=.12, sai_=.3)
som('0128', 0., .5, 5.50, -27, pan=.2, lp=6500, vel=1.05, sai_=.1)
som('1742', .085, .10, 6.02, -29, pan=.2, vel=.9)
# todos trabalham ao mesmo tempo, baixinho; quem e citado aparece um pouco mais
som('1731', 4.4, X_ - 6.3, 6.3, -43, pan=.3, modo='media', hp=200, ent=.3, sai_=.1)
som('1738', .085, .2, D_ + .30, -23, pan=-.1, sai_=.08)
som('1738', .085, .2, D_ + 1.10, -25, pan=.0, sai_=.08, vel=1.06)
som('1738', .085, .2, D_ + 1.50, -26, pan=.1, sai_=.08, vel=1.12)
som('1731', 6.0, 1.42, X_ + .20, -35.5, pan=.08, modo='media', hp=160, ent=.03, sai_=.10)
som('0128', 0., .5, F_ + .08, -26, pan=.15, lp=6000, vel=.95, sai_=.1)
som('1742', .085, .10, F_ + .52, -23, pan=.1, vel=.85)
som('0128', 0., .5, F_ + .66, -28, pan=-.2, lp=8000, vel=.95, sai_=.1)
for i in range(4):
    som('1742', .085, .10, F_ + .86 + i * .085, -28 + (i % 2), pan=(-.3, .3)[i % 2], vel=1. + .08 * i)
som('1731', 12.2, .62, G_ + .36, -35, pan=-.1, modo='media', hp=160, ent=.02, sai_=.10)
som('1738', .085, .2, T['publica'] + .02, -19.5, pan=.0, sai_=.08)
# virada para o celular da cliente, toque no botao e conversa abrindo
som('0128', 0., .5, T['mao'] - .27, -20, lp=5200, vel=.72, sai_=.15)
som('2650', 1.99 - .012, .16, T['toque'] - .006, -14, hp=110, sai_=.08)
som('0128', 0., .5, T['toque'] + .04, -28, pan=.2, lp=7000, vel=1.2, sai_=.1)
# mensagem enviada; ela viaja e cai no celular da confeiteira, que vibra na mesa
som('0128', 0., .5, T['msg'] - .10, -28, pan=.2, vel=1.35, sai_=.1)
som('1742', .085, .10, T['msg'] + .06, -22, pan=.2)
som('0128', 0., .5, T['cai'] + .02, -24, pan=-.05, lp=5200, vel=.85, sai_=.12)
som('1034', .62, .17, T['pousa'] + .0, -27, pan=-.05, hp=120, lp=3200, ent=.012, sai_=.03)
som('1034', .62, .22, T['pousa'] + .27, -28, pan=-.05, hp=120, lp=3200, ent=.012, sai_=.05)
# oferta e assinatura
som('0128', 0., .5, T['valor'] - .10, -22, lp=4200, vel=.75, sai_=.15)
som('0128', 0., .5, T['marca'] - .05, -29, lp=5000, vel=.9, sai_=.1)
som('1738', .085, .2, T['chame'] + .12, -24, sai_=.08)
fx = fx[:N]

# ---------- soma, volume e pico ----------
med = pyln.Meter(SR)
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
    sf.write(S + f'filme/stem_{n_}.wav', z * ganho, SR, subtype='FLOAT')
s_ = lambda z: med.integrated_loudness(z * ganho)
print('master %.2f LUFS, pico real %.2f dBTP, limitador ate %.1f dB' % (l, 20 * np.log10(pico_real(y).max()), red))
print('voz %.1f LUFS | trilha sob a voz %.1f LUFS (%.1f dB abaixo) | trilha livre %.1f LUFS | sons %.1f LUFS' % (s_(voz), s_(mus[g]), s_(voz) - s_(mus[g]), s_(mus[~g]), s_(fx)))
