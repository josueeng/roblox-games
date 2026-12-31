# Baião original da série: sanfona, zabumba, triângulo e baixo tocados nota a nota com instrumentos gravados (sanfona e baixo do FluidR3 GM, licença MIT; percussão do BigSoundBank, CC0).
# uso: baiao.py saida.wav [bpm=104] [tom=0 semitons] [semente]     grava também saida.json {bpm, compassos, entrada}
import sys, os, json, numpy as np, soundfile as sf, librosa
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.environ.get('PKG_SF', AQ + '/../pkgs_sf')); import tinysoundfont
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; BANCO = os.environ.get('BANCO', AQ + '/../baixado/sf/fluid/usr/share/sounds/sf2/FluidR3_GM.sf2')
sai = sys.argv[1]; BPM = float(sys.argv[2]) if len(sys.argv) > 2 else 104.; TOM = int(sys.argv[3]) if len(sys.argv) > 3 else 0; r = np.random.default_rng(int(sys.argv[4]) if len(sys.argv) > 4 else 7)
P16 = 60 / BPM / 4; COMP = P16 * 8                                   # compasso 2/4 = 8 semicolcheias
NT = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11); MIXO = [0, 2, 4, 5, 7, 9, 11]                # sol mixolídio = notas brancas
def k(n): return 12 * (int(n[-1]) + 1) + NT[n[0]] + ('#' in n) - ('b' in n)
def terca(m, g=2):                                                    # nota da escala g graus abaixo
    o, c = divmod(m, 12); c = min(MIXO, key=lambda z: abs(z - c)); i = MIXO.index(c) - g; return 12 * (o + i // 7) + MIXO[i % 7]
# melodia: compassos separados por |, cada nota "Nota:duração em semicolcheias", - é pausa
INTRO = "D5:1 D5:1 F5:1 D5:1 G5:2 F5:1 D5:1 | C5:1 C5:1 D5:1 C5:1 B4:3 -:1 | D5:1 D5:1 F5:1 D5:1 G5:2 F5:1 D5:1 | A4:1 B4:1 C5:1 A4:1 G4:3 -:1"
A1 = "D5:2 B4:1 D5:1 F5:2 E5:1 D5:1 | C5:1 D5:1 B4:2 G4:2 -:1 B4:1 | C5:2 E5:1 G5:1 E5:2 D5:1 C5:1 | B4:1 C5:1 D5:4 -:2 | D5:2 B4:1 D5:1 F5:2 E5:1 D5:1 | E5:1 F5:1 D5:2 B4:2 -:1 B4:1 | A4:1 B4:1 C5:1 D5:1 C5:1 B4:1 A4:1 F4:1 | G4:4 -:2 B4:1 C5:1"
A2 = "D5:1 E5:1 D5:1 B4:1 F5:2 E5:1 D5:1 | C5:1 D5:1 B4:1 A4:1 G4:2 -:1 B4:1 | C5:1 D5:1 E5:1 G5:1 E5:1 F5:1 D5:1 C5:1 | B4:1 C5:1 D5:3 D5:1 E5:1 F5:1 | G5:2 F5:1 G5:1 F5:2 E5:1 D5:1 | E5:1 F5:1 D5:2 B4:2 -:1 B4:1 | A4:1 C5:1 B4:1 D5:1 C5:1 B4:1 A4:1 F4:1 | G4:3 G4:1 G4:2 -:2"
B1 = "G5:1 G5:1 F5:1 G5:1 E5:1 F5:1 D5:2 | C#5:1 D5:1 E5:1 C#5:1 D5:3 -:1 | F5:1 F5:1 E5:1 F5:1 D5:1 E5:1 C5:2 | B4:1 C5:1 D5:1 B4:1 C5:3 -:1 | E5:1 E5:1 D5:1 E5:1 C5:1 D5:1 B4:2 | A4:1 B4:1 C5:1 A4:1 B4:3 -:1 | A4:1 C5:1 E5:1 D5:1 C5:1 B4:1 A4:1 F4:1 | G4:2 D5:1 -:1 G5:2 -:2"
R1 = "G4:1 G4:1 -:1 G4:1 F4:1 G4:1 -:2 | G4:1 G4:1 -:1 B4:1 A4:1 G4:1 -:2 | G4:1 G4:1 -:1 G4:1 F4:1 G4:1 -:2 | D5:1 C5:1 B4:1 A4:1 G4:2 -:2"   # respiro só com ritmo e resposta da sanfona
FORMA = [(INTRO, 'i', "G F G D"), (A1, 'a', "G G C G G G F G"), (A2, 'a', "G G C G G G F G"), (B1, 'b', "G D F C C G F G"), (A1, 'a', "G G C G G G F G"), (R1, 'r', "G G G D"), (B1, 'b', "G D F C C G F G"), (A2, 'a', "G G C G G G F G"), (R1, 'r', "G G G D"), (A1, 'a', "G G C G G G F G"), (B1, 'b', "G D F C C G F G"), (INTRO, 'i', "G F G G")]
ACO = dict(G=['G', 'B', 'D'], C=['C', 'E', 'G'], F=['F', 'A', 'C'], D=['D', 'F', 'A']); BX = dict(G=(43, 38), C=(36, 43), F=(41, 36), D=(38, 45))
mel, ter, aco, bx, zab, bac, tri = [], [], [], [], [], [], []; comp = []; c = 0; emp = 0.                        # emp: o sanfoneiro adianta e atrasa um pouquinho a cada compasso
def t0(c, s): return .05 + c * COMP + s * P16 + (.012 if s % 2 else 0) * (104 / BPM)            # semicolcheia ímpar um tico atrasada: molejo
for frase, tipo, har in FORMA:
    B_ = [x.split() for x in frase.split('|')]; H = har.split(); assert len(B_) == len(H), (tipo, len(B_), len(H))
    for i, (notas, h) in enumerate(zip(B_, H)):
        comp.append(round(t0(c, 0), 4)); s = 0; ult = i % 4 == 3; emp = float(np.clip(emp * .6 + r.normal(0, .004), -.012, .012)); soma = sum(int(n.split(':')[1]) for n in notas); assert soma == 8, (tipo, i, soma)
        for n in notas:
            a, d = n.split(':'); d = int(d)
            if a != '-':
                m = k(a); t = t0(c, s) + r.normal(0, .006) + emp; v = 96 + 14 * (s in (0, 3, 4)) - 12 * (s % 2) + r.integers(-5, 6); du = d * P16 * (.86 if d == 1 else .97)
                if tipo == 'b' and d == 1: du = P16 * .60; v += 8                                   # resfolego: fole curto e seco
                if d >= 2 and s in (0, 4) and r.random() < .38: mel.append((t - .045, .045, m - (1 if m % 12 in (0, 5) else 2), v - 22))       # apojatura
                if d >= 3 and tipo != 'b' and r.random() < .7:                                      # nota longa: trinado curto no começo e sustenta
                    alt = m + (1 if m % 12 in (4, 11) else 2); u = P16 * .42; mel += [(t, u * .9, m, v), (t + u, u * .9, alt, v - 14)]; mel.append((t + 2 * u, du - 2 * u, m, v - 4))
                else: mel.append((t, du, m, v))
                ter.append((t + .004 + abs(r.normal(0, .003)), du * .96, terca(m), v - 14))
                if tipo in 'bi' and d <= 2: ter.append((t + .006, du * .9, terca(m, 4), v - 24))
            s += d
        if tipo != 'r':                                                   # mão esquerda: acorde no contratempo, cromática do baião 3+3+2
            for q in ((2, 6) if tipo == 'a' else (3, 6)):
                for j, x in enumerate(ACO[h]): b = 48 + NT[x]; b = b if b >= 52 else b + 12; aco.append((t0(c, q) + .003 * j + r.normal(0, .003), P16 * .75, b, 66 + r.integers(-5, 6)))
        f, q5 = BX[h]; bx += [(t0(c, 0), P16 * 2.6, f, 98), (t0(c, 3), P16 * 2.4, q5 if i % 2 else f, 92)] + ([(t0(c, 6), P16 * 1.5, q5, 84)] if i % 2 == 0 else [(t0(c, 7), P16 * .8, f + 2 if h != 'C' else 40, 76)])
        zab += [(t0(c, 0) + r.normal(0, .003), .30, 'fechado', 104 + r.integers(-5, 5)), (t0(c, 3) + r.normal(0, .003), .5, 'aberto', 116 + r.integers(-5, 5))] + ([(t0(c, 7), .2, 'fechado', 70)] if i % 2 else []) + ([(t0(c, 6), .3, 'aberto', 96)] if ult else [])
        bac += [(t0(c, 2), 78), (t0(c, 6), 92)] + ([(t0(c, 5), 48)] if i % 2 else []) + ([(t0(c, 7), 88)] if ult else [])
        for q in range(8): tri.append((t0(c, q) + r.normal(0, .002), q % 4 == 2, (112 if q % 4 == 2 else 72 if q % 4 == 0 else 54) + r.integers(-6, 7)))
        c += 1
DUR = t0(c, 0) + 1.6; N = int(DUR * SR)
comp.append(round(t0(c, 0), 4))
def toca(ev, banco, prog, afina=0., bat=False, solta=0.):           # ev = (t, dur, nota, força) -> estéreo
    s = tinysoundfont.Synth(samplerate=SR, gain=-6); i = s.sfload(BANCO); s.program_select(0, i, banco, prog, bat)
    if afina: s.pitchbend(0, int(8192 + afina * 40.96))
    L = sorted([(max(0, int(t * SR)), 1, n + (0 if bat else TOM), int(np.clip(v, 1, 127))) for t, d, n, v in ev] + [(int((t + d + solta) * SR), 0, n + (0 if bat else TOM), 0) for t, d, n, v in ev], key=lambda z: (z[0], z[1])); O = np.zeros((N, 2), 'f4'); p = 0
    for q, on, n, v in L + [(N, 2, 0, 0)]:
        q = min(q, N)
        if q > p: O[p:q] = np.frombuffer(s.generate(q - p), 'f4').reshape(-1, 2)[:q - p]; p = q
        if on == 1: s.noteon(0, n, v)
        elif on == 0: s.noteoff(0, n)
    return O
def filt(y, f, t, o=2): return sosfilt(butter(o, f, t, fs=SR, output='sos'), y, axis=0).astype('f4')
db = lambda x: 10 ** (x / 20)
def nivel(y, lv): e = np.sqrt((y ** 2).mean()); return y * db(lv) / max(e, 1e-9)
def pan(y, p): m = y.mean(1); a = (p + 1) * np.pi / 4; return np.stack([m * np.cos(a), m * np.sin(a)], 1) * 1.2
# fole: a força do ar cresce e cai dentro de cada frase de 2 compassos, com respiração irregular
tt = np.arange(N) / SR; fz = ((tt - .05) / (2 * COMP)) % 1; fole = .62 + .38 * np.sin(np.pi * np.clip(fz * 1.05, 0, 1)) ** .6; pu = ((tt - .05) % COMP) / P16; fole = fole * (1 + .16 * np.exp(-((pu - 3.2) / .55) ** 2) + .10 * np.exp(-((pu - .3) / .5) ** 2) - .10 * np.exp(-((pu - 2.3) / .5) ** 2))   # empurrão do fole no 3+3+2
fole = fole; ru = np.interp(tt, np.arange(0, DUR + .5, .31), 1 + r.normal(0, .06, len(np.arange(0, DUR + .5, .31)))); fole = (fole * ru)[:, None].astype('f4')
sanf = nivel(toca(mel, 8, 21, solta=.012), -20) + nivel(toca(mel, 0, 21, 5, solta=.012), -24) + pan(nivel(toca(ter, 0, 21, -4, solta=.010), -26), .22) + pan(nivel(toca(aco, 0, 23, solta=.01), -29), -.28)
sanf = filt(sanf * fole, 110, 'high'); sanf = np.tanh(sanf * 2.2) / 2.2
baixo = filt(nivel(toca(bx, 0, 32, solta=.02), -28), 45, 'high')
# zabumba, bacalhau e triângulo: gravações de tambor grave, djembê e triângulo (BigSoundBank, CC0)
PERC = os.environ.get('PERC', AQ + '/sons/perc')
def amostra(n, st=0., corte=None, solta=.03, ini=None):
    y, s = librosa.load(f'{PERC}/{n}.mp3', sr=SR, mono=True); e = np.abs(y)
    if ini is None: ini = int(np.argmax(e > .06 * e.max())) - int(.002 * SR)
    else: ini = int(ini * SR); j = np.abs(y[ini:ini + int(.5 * SR)]); ini += int(np.argmax(j > .06 * j.max())) - int(.002 * SR)
    y = y[max(0, ini):][:int(1.4 * SR)]
    if st: y = librosa.resample(y, orig_sr=SR, target_sr=int(SR * 2 ** (-st / 12))) if st < 0 else librosa.resample(y, orig_sr=SR, target_sr=int(SR / 2 ** (st / 12)))
    y = y / np.abs(y).max(); f = int(.0015 * SR); y[:f] *= np.linspace(0, 1, f)
    if corte: c = int(corte * SR); y = y[:c + int(5 * solta * SR)]; y[c:] *= np.exp(-np.arange(len(y) - c) / (solta * SR))
    f = min(len(y) // 4, int(.02 * SR)); y[-f:] *= np.linspace(1, 0, f); return y.astype('f4')
def bate(ev):                                                        # ev = (t, amostras, força 0..1): sorteia a amostra e varia um pouco o timbre
    O = np.zeros(N, 'f4')
    for t, L_, v in ev:
        y = L_[int(r.integers(len(L_)))]; i = int(max(0, t) * SR); y = y if v > .75 else sosfilt(butter(1, 1500 + 9000 * v, 'low', fs=SR, output='sos'), y).astype('f4'); m = min(len(y), N - i); O[i:i + m] += y[:m] * v ** 1.3
    return np.repeat(O[:, None], 2, 1)
fechada = [amostra('2338', s, .11, .035) for s in (-2.2, -2.0)] + [amostra('2342', -1.6, .10, .035)]; aberta = [amostra('2340', s, .30, .07) for s in (-2.4, -2.2)] + [amostra('2341', -2.3, .30, .07)]
couro = [amostra('0561', 3.0, .05, .02, a) for a in (0., 1.55, 3.1, 4.7)]; ting = [amostra('1687', 0, .12, .06), amostra('1688', 0, .12, .06)]; tic = [amostra('1690', 0, .035, .012), amostra('1690', .25, .030, .012)]
zabu = nivel(filt(bate([(t, fechada if q == 'fechado' else aberta, v / 122) for t, d, q, v in zab]), 40, 'high'), -23)
baca = nivel(filt(bate([(t, couro, v / 100) for t, v in bac]), 700, 'high'), -38)
trian = filt(nivel(filt(bate([(t, ting if ab else tic, (v / 122) * (1 if ab else .55)) for t, ab, v in tri]), 2200, 'high'), -45), 9500, 'low', 1)
seco = sanf + baixo + zabu + pan(baca, .18) + pan(trian, .34)
n = int(.75 * SR); th = np.arange(n) / SR; ir = np.stack([r.normal(0, 1, n) * np.exp(-th * 9) for _ in (0, 1)], 1); ir[:int(.009 * SR)] = 0; ir = filt(filt(ir, 6000, 'low'), 220, 'high'); ir /= np.sqrt((ir ** 2).sum(0))
env_s = sanf + pan(baca, .1) * 1.2 + pan(trian, .2) * .8 + zabu * .35
molh = np.stack([fftconvolve(env_s[:, q], ir[:, q])[:N] for q in (0, 1)], 1).astype('f4'); mix = seco + molh * .26
f = int(.004 * SR); mix[:f] *= np.linspace(0, 1, f)[:, None]; f = int(1.2 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
mix = np.tanh(mix * 1.5) / 1.5; mix *= .84 / np.abs(mix).max()
os.makedirs(os.path.dirname(os.path.abspath(sai)), exist_ok=True); sf.write(sai, mix, SR, 'PCM_24'); json.dump(dict(bpm=BPM, compassos=comp, entrada=comp[0]), open(sai[:-4] + '.json', 'w'))
if os.environ.get('PARTES'):
    for nm, y in dict(sanfona=sanf, baixo=baixo, zabumba=zabu, bacalhau=baca, triangulo=trian).items(): sf.write(f'{sai[:-4]}_{nm}.wav', y / max(1e-6, np.abs(y).max()) * .8, SR)
print(os.path.basename(sai), '%.1f s' % DUR, len(comp) - 1, 'compassos', BPM, 'bpm')
