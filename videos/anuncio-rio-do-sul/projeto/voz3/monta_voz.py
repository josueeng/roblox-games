# monta a locucao final a partir das melhores leituras, com pausas de locutor, e grava os marcos do video
# uso: monta_voz.py escolha.json   (escolha: {"L1":"v4/l1_s1.wav",...,"pausas":[...]} )
import sys, json, os, numpy as np, soundfile as sf
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
E = json.load(open(sys.argv[1]))
SR = 48000
FR = [("L1", ["O seu próximo cliente está procurando agora.", "Ele vai encontrar você?"]),
      ("L2", ["Vários agentes constroem o seu site.", "Ao mesmo tempo."]),
      ("L3", ["Um no design.", "Um no texto.", "Um nas fotos.", "Um no código."]),
      ("L4", ["E um só objetivo:", "levar o cliente até o seu WhatsApp."]),
      ("L5", ["Site profissional,", "para Rio do Sul e região,", "por apenas trezentos reais."]),
      ("L6", ["Mandacodex.", "Chame no WhatsApp e peça o seu."])]


def silencios(x, lim=-40, mn=.05):
    h = 240
    n = len(x) // h
    e = 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9)
    e = np.convolve(np.pad(e, 2, mode='edge'), np.ones(5) / 5, 'valid')
    s = e < e.max() + lim
    r, i = [], 0
    while i < n:
        if s[i]:
            j = i
            while j < n and s[j]:
                j += 1
            r.append((i * h, j * h))
            i = j
        else:
            i += 1
    return [q for q in r if q[1] - q[0] >= mn * SR or q[0] == 0 or q[1] >= (n - 1) * h], n * h


pedaco = []
for L, T in FR:
    f = S + 'voz3/' + E[L]
    x, sr = sf.read(f)
    x = x.mean(1) if x.ndim > 1 else x
    assert sr == SR
    si, n = silencios(x)
    a0 = si[0][1] if si and si[0][0] == 0 else 0
    b0 = si[-1][0] if si and si[-1][1] >= n - 480 else n
    meio = [q for q in si if q[0] > a0 and q[1] < b0]
    # escolhe os cortes pelas palavras transcritas (pausa mais proxima do limite esperado)
    W = json.load(open(f[:-4] + '.palavras.json'))
    nw = [len(t.split()) for t in T]
    lim, k = [], 0
    tot = sum(nw)
    for m in nw[:-1]:
        k += m
        i = min(max(int(round(k * len(W) / tot)), 1), len(W) - 1)
        # corrige contagem quando a transcricao junta ou separa palavras: procura a maior pausa perto
        c = [(W[j - 1][1] + W[j][0]) / 2 for j in range(max(1, i - 1), min(len(W), i + 2))]
        g = [q for q in meio if any(abs((q[0] + q[1]) / 2 / SR - z) < .28 for z in c) and not (lim and q[0] <= lim[-1][1])]
        if not g:
            raise SystemExit(f'{L}: sem pausa perto do limite {m} {c} pausas {[(round(a / SR, 2), round(b / SR, 2)) for a, b in meio]}')
        lim.append(max(g, key=lambda q: q[1] - q[0]))
    ini = [a0] + [q[1] for q in lim]
    fim = [q[0] for q in lim] + [b0]
    for t, a, b in zip(T, ini, fim):
        a, b = max(0, a - int(.045 * SR)), min(len(x), b + int(.07 * SR))
        y = x[a:b].copy()
        m = int(.012 * SR)
        y[:m] *= np.linspace(0, 1, m)
        m = int(.045 * SR)
        y[-m:] *= np.linspace(1, 0, m) ** 1.5
        w = [(round(p - a / SR, 3), round(q - a / SR, 3), s) for p, q, s, _ in W if a / SR - .12 <= p < b / SR - .02]
        pedaco.append(dict(L=L, t=t, y=y, w=w, dur=len(y) / SR))
# nivela as frases entre si (diferenca maxima pequena, como numa leitura so)
r = [20 * np.log10(np.sqrt((p['y'][np.abs(p['y']) > .01 * np.abs(p['y']).max()] ** 2).mean()) + 1e-9) for p in pedaco]
alvo = np.median(r)
for p, v in zip(pedaco, r):
    p['y'] = p['y'] * 10 ** (np.clip(alvo - v, -4, 4) * .8 / 20)
PA = E['pausas']
assert len(PA) == len(pedaco), (len(PA), len(pedaco))
t = 0
for p, g in zip(pedaco, PA):
    t += g
    p['ini'] = t
    t += p['dur']
fim = t
p = [q['ini'] + .045 for q in pedaco]  # inicio real da fala


def pal(i, s, k=0):
    c = [w for w in pedaco[i]['w'] if s in w[2].lower()]
    return pedaco[i]['ini'] + (c[k][0] if c else pedaco[i]['dur'] * .5)


q = lambda x: round(round(x * 24) / 24, 4)
M = dict(busca=0., tecla0=.50, s1b=q(p[1] - .13), prisma=q(p[2] - .30), faixas=q(p[3] - .20), design=q(p[4] - .10), texto=q(p[5] - .10), fotos=q(p[6] - .10), codigo=q(p[7] - .10), mao=q(p[8] + .46))
M['tecla1'] = round(min(M['s1b'] - .75, 2.45), 3)
M['fala1'] = -1.2  # titulo ja no primeiro quadro: e a miniatura do video
M['fala2'] = round(p[2] - .06, 3)
M['fala2b'] = round(pal(2, 'constr') - .08, 3)
M['fala2c'] = round(p[3] - .02, 3)
M['cliente'] = q(pal(9, 'cliente') - .06)
M['m1'] = q(p[10] - .12)
M['preco'] = q(p[12] - .16)
for i in (2, 3, 4):
    M[f'm{i}'] = q(M['m1'] + (M['preco'] - M['m1']) * (i - 1) / 4)
M['msg1'] = round(M['cliente'] + .22, 3)
M['msg2'] = round(M['cliente'] + (M['m1'] - M['cliente']) * .56, 3)
tz = [w for w in pedaco[12]['w'] if '300' in w[2] or 'trez' in w[2].lower() or 'r$' in w[2].lower()]
M['fala6'] = round(pedaco[12]['ini'] + (tz[0][0] if tz else .55) - .10, 3)
M['cartao'] = q(p[13] - .16)
M['chame'] = round(pal(14, 'whats') - .10, 3)
M['fim'] = q(fim + E.get('cauda', 2.3))
# trilha a 120 BPM: cortes na grade de colcheias (0,25 s), a no maximo 4 quadros do ponto da fala
g = lambda x: round(x * 4) / 4
antes = dict(M)
for c in ('s1b', 'prisma', 'faixas', 'design', 'texto', 'fotos', 'codigo', 'mao', 'cliente', 'm1', 'preco', 'cartao', 'msg1', 'msg2', 'fim'):
    M[c] = g(M[c])
M['mao'] = M['codigo'] + 1.5
M['m2'], M['m3'], M['m4'] = M['m1'] + 1., M['m1'] + 1.75, M['m1'] + 2.5
M['tecla1'] = round(min(M['s1b'] - .75, 2.45), 3)
print('ajuste na grade (s):', {c: round(M[c] - antes[c], 3) for c in M if abs(M[c] - antes[c]) > .001})
u = json.load(open(S + 'ui/tempo.json'))
if 'quad' in u:
    M['quad'] = u['quad']
json.dump(M, open(S + 'ui/tempo.json', 'w'), indent=1)
v = np.zeros(int((M['fim'] + .5) * SR))
for z in pedaco:
    a = int(z['ini'] * SR)
    v[a:a + len(z['y'])] += z['y']
sf.write(S + 'voz3/locucao.wav', v[:int(M['fim'] * SR)], SR, subtype='FLOAT')
for z in pedaco:
    print('%6.2f  %.2fs  %s' % (z['ini'], z['dur'], z['t']))
print({k: v for k, v in M.items() if k != 'quad'})
