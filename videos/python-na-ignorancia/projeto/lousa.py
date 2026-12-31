# A lousa ao longo do tempo: digitação tecla a tecla, realces, erro e resultado. Também devolve os instantes de cada som.
import numpy as np
from quadro import lousa
class Lousa:
    def __init__(s, ini=1, maxc=None, tam=None, linhas=(), arq='bodega.py', h=560):
        s.ini = ini; s.maxc = maxc; s.tam = tam; s.arq = arq; s.h = h; s.K = [(-1., list(linhas))]; s.S = [(-1., None)]; s.R = []; s.E = []; s.Q = []; s.C = [(-1., None)]; s.sons = []; s.t0 = s.t1 = None; s.treme = []; s.apagadas = []; s.cache = {}
    def entra(s, t): s.t0 = t; s.sons.append((t + .10, 'pendura')); return s
    def sai(s, t): s.t1 = t; s.sons.append((t, 'puxa')); return s
    def _l(s): return list(s.K[-1][1])
    def _poe(s, t, L, c=None): s.K.append((max(t, s.K[-1][0] + 1e-4), L)); s.C.append((t, c))
    def digita(s, t, i, txt, vel=20., ate=None, som=True):   # escreve no fim da linha i; 'ate' ajusta a velocidade para terminar nesse instante
        L = s._l()
        while len(L) <= i: L.append('')
        n = len(txt); dt = (ate - t) / n if ate and ate > t else 1 / vel; r = np.random.default_rng(int(t * 1000) % 9973); p = r.uniform(.6, 1.4, n); p = np.cumsum(p) / p.sum() * dt * n
        for k in range(n):
            L = list(L); L[i] += txt[k]; tt = t + (p[k - 1] if k else 0); s._poe(tt, L, (i, len(L[i])))
            if som and txt[k] != ' ': s.sons.append((tt, 'tecla'))
        return t + dt * n
    def insere(s, t, i, col, txt, vel=16.):   # escreve no meio da linha
        for k, ch in enumerate(txt):
            L = s._l(); L[i] = L[i][:col + k] + ch + L[i][col + k:]; s._poe(t + k / vel, L, (i, col + k + 1)); s.sons.append((t + k / vel, 'tecla'))
        return t + len(txt) / vel
    def tira(s, t, i, col, n, vel=18.):   # apaga n letras a partir de col (de trás para a frente)
        for k in range(n):
            L = s._l(); c = col + n - 1 - k; L[i] = L[i][:c] + L[i][c + 1:]; s._poe(t + k / vel, L, (i, c)); s.sons.append((t + k / vel, 'tecla'))
        return t + n / vel
    def poe(s, t, linhas): s._poe(t, list(linhas)); return s
    def tela(s, t, itens, som=None):
        s.S.append((t, itens))
        if som: s.sons.append((t, som))
        return s
    def realca(s, a, b, *ls): s.R.append((a, b, ls)); return s
    def recuo(s, a, b, *ls): s.Q.append((a, b, ls)); return s
    def esmaece(s, a, b, *ls): s.apagadas.append((a, b, ls)); return s
    def erro(s, a, b, d): s.E.append((a, b, d)); s.treme.append(a); return s
    def visivel(s, t): return s.t0 is not None and s.t0 <= t < (s.t1 + .5 if s.t1 else 1e9)
    def em(s, t):
        L = [k for k in s.K if k[0] <= t][-1][1]; sa = [k for k in s.S if k[0] <= t][-1][1]; c = [k for k in s.C if k[0] <= t][-1]
        car = c[1] if c[1] and (t - c[0] < .5 or int((t - c[0]) * 2.2) % 2 == 0) else None
        j = lambda Z: tuple(sorted({i for a, b, l in Z if a <= t < b for i in l})); er = {}
        for a, b, d in s.E:
            if a <= t < b: er.update(d)
        ch = repr((L, sa, car, j(s.R), j(s.Q), j(s.apagadas), er))
        if ch not in s.cache:
            if len(s.cache) > 60: s.cache.clear()
            s.cache[ch] = np.asarray(lousa(L or [''], ini=s.ini, saida=sa, arq=s.arq, h=s.h, tam=s.tam, caneta=car, realce=j(s.R), erro=er or None, apaga=j(s.apagadas), maxc=s.maxc, recuo=j(s.Q)))
        return s.cache[ch]
