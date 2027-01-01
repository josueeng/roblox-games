# Junta as falas numa linha do tempo: tempo.py N -> voz/aN/linha.json (inicio de cada fala e de cada palavra) e voz/aN/voz_{SP,J}.wav
import sys, os, json, re, unicodedata, numpy as np, soundfile as sf
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
from roteiro import AULAS
from direcao import PAUSA, ACELERA
SR = 48000; FPS = 25; LIMITE = 59.6
def limpa(s): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
def apara(x, piso=-46.):   # tira silêncio das pontas pelo volume, deixando 40 ms de respiro
    h = int(SR * .005); e = np.sqrt(np.convolve(x ** 2, np.ones(h) / h, 'same')); lim = e.max() * 10 ** (piso / 20) * 3; i = np.flatnonzero(e > lim); a = max(0, i[0] - int(.03 * SR)); b = min(len(x), i[-1] + int(.09 * SR)); y = x[a:b].copy(); f = int(.008 * SR); y[:f] *= np.linspace(0, 1, f); f2 = int(.04 * SR); y[-f2:] *= np.linspace(1, 0, f2) ** 1.5; return y, a / SR
def aperta(y, mx, piso=-34.):   # encurta para mx segundos os silêncios de dentro da frase (corta o meio, com emenda suave) e devolve a função que corrige o tempo das palavras
    h = int(SR * .01); m = len(y) // h; e = np.sqrt((y[:m * h].reshape(m, h) ** 2).mean(1)); q = e < e.max() * 10 ** (piso / 20); C = []; i = 0
    while i < m:
        if q[i]:
            j = i
            while j < m and q[j]: j += 1
            if i > 0 and j < m and (j - i) * .01 > mx + .03: C.append((int((i * .01 + mx * .6) * SR), int((j * .01 - mx * .4) * SR)))
            i = j
        else: i += 1
    if not C: return y, lambda s: s
    f = int(.012 * SR); o = y[:C[0][0]].copy()
    for k, (a, b) in enumerate(C):
        z = y[b:C[k + 1][0] if k + 1 < len(C) else len(y)].copy(); r = np.linspace(0, 1, f); z[:f] = z[:f] * r + y[a:a + f] * (1 - r); o = np.concatenate([o, z])
    return o, lambda s: s - sum(max(0., min(s, b / SR) - a / SR) for a, b in C)
def estica(x, k):   # muda a velocidade sem mudar o tom (k > 1 = mais rápido)
    import subprocess as sp; f = f'rubberband=tempo={k}:formant=preserved:pitchq=quality' if b'rubberband' in sp.run(['ffmpeg', '-hide_banner', '-filters'], capture_output=True).stdout else f'atempo={k}'
    r = sp.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f, '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], input=x.astype('f4').tobytes(), capture_output=True, check=True).stdout; return np.frombuffer(r, 'f4').copy()
APERTO = {}   # aula -> maior silêncio permitido dentro das frases
RESPIRO = {(5, 'h'): .46}   # frases em que a pausa faz a graça: ficam com a pausa
def monta(n):
    A = AULAS[n - 1]; D = f'{AQ}/voz/a{n}'; t = PAUSA[n].get('ini', .08); L = []; faixas = {'SP': [], 'J': []}
    for (i, q, txt, est) in A['falas']:
        x, sr = sf.read(f'{D}/{i}.wav'); assert sr == SR; x = x.mean(1) if x.ndim > 1 else x; y, corte = apara(x); w = json.load(open(f'{D}/{i}.palavras.json')); k = ACELERA.get(n, 1.0); k = k.get(i, k.get('*', 1.0)) if isinstance(k, dict) else k
        tw = lambda s: s
        if n in APERTO: y, tw = aperta(y, max(APERTO[n], RESPIRO.get((n, i), 0)))
        if k != 1: y = estica(y, k)
        t = round(t * FPS) / FPS; d = len(y) / SR; faixas[q].append((t, y)); alvo = txt.split(); P = []
        # casa as palavras do roteiro com as ouvidas (mesma ordem)
        ou = [(limpa(z[2]), tw(z[0] - corte) / k, tw(z[1] - corte) / k) for z in w if limpa(z[2])]; ro = [(limpa(z), z) for z in alvo]
        P = casa(ro, ou, d); L.append(dict(id=i, q=q, t0=round(t, 3), t1=round(t + d, 3), txt=txt, pal=[dict(w=z, a=round(t + a, 3), b=round(t + b, 3)) for z, a, b in P])); t += d + PAUSA[n].get(i, .16)
    fim = L[-1]['t1'] + PAUSA[n].get('fim', .9); N = int(np.ceil(fim * FPS)); fim = N / FPS
    for q, F in faixas.items():
        o = np.zeros(int(fim * SR) + SR, 'f4')
        for a, y in F: i = int(a * SR); o[i:i + len(y)] += y
        sf.write(f'{D}/voz_{q}.wav', o[:int(fim * SR)], SR, subtype='FLOAT')
    json.dump(dict(aula=n, fim=fim, quadros=N, falas=L), open(f'{D}/linha.json', 'w'), ensure_ascii=False, indent=1); return L, fim
def casa(ro, ou, d):
    import difflib
    A = [r[0] for r in ro]; B = [o[0] for o in ou]; tm = [None] * len(ro)
    for a, b, k in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
        for j in range(k): tm[a + j] = (ou[b + j][1], ou[b + j][2])
    i = 0
    while i < len(tm):   # palavras que o ouvido escreveu diferente: divide o vão proporcional ao tamanho
        if tm[i] is None:
            j = i
            while j < len(tm) and tm[j] is None: j += 1
            a = tm[i - 1][1] if i else 0.03; b = tm[j][0] if j < len(tm) else d - .06; p = np.array([len(A[k]) + 1 for k in range(i, j)], 'f8'); c = a + np.concatenate([[0], np.cumsum(p)]) / p.sum() * max(.05, b - a)
            for k in range(i, j): tm[k] = (float(c[k - i]), float(c[k - i + 1]))
            i = j
        else: i += 1
    return [(ro[i][1], max(0, tm[i][0]), max(tm[i][1], tm[i][0] + .05)) for i in range(len(ro))]
if __name__ == '__main__':
    for n in map(int, sys.argv[1:]):
        L, fim = monta(n)
        for mx in (.36, .32, .28, .25):   # passou de 1 minuto: primeiro encurta os silêncios de dentro das frases
            if fim <= LIMITE: break
            a = fim; APERTO[n] = mx; L, fim = monta(n); print('aula %d: silêncios até %.2f s, de %.2f para %.2f s' % (n, mx, a, fim))
        if fim > LIMITE and n not in ACELERA:   # passou de 1 minuto: fala um tiquinho mais rápida, sem mudar o tom
            S = sum(f['t1'] - f['t0'] for f in L); ACELERA[n] = round(min(1.09, S / max(1, S - (fim - LIMITE)) + .002), 3); print('aula %d tinha %.2f s; fala a %.3f' % (n, fim, ACELERA[n])); L, fim = monta(n)
        print('aula', n, 'duração %.2f s' % fim)
        for f in L: print('  %s %-2s %6.2f-%6.2f  %s' % (f['id'], f['q'], f['t0'], f['t1'], ' '.join('%s@%.2f' % (p['w'], p['a']) for p in f['pal'])))
