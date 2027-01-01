# Mede e tira a grade de 8 px do decodificador por região (janelas de 64 px): só onde ela existe, sem mexer no resto do quadro.
import numpy as np
N = 64; PS = 16; _w = np.hanning(N + 1)[:N].astype('f4'); W = np.outer(_w, _w); H = [8, 16, 24, 32]   # 64/8 = 8: a grade e seus múltiplos caem nas raias 8, 16, 24 e 32
def _jan(g): return np.lib.stride_tricks.sliding_window_view(g, (N, N), axis=(0, 1))[::PS, ::PS]
def _raias():   # raias da grade: múltiplos de 8 nos dois eixos, menos a origem (o conteúdo de baixa frequência fica intacto)
    L = []
    for u in (0, 8, 16, 24, 32, 40, 48, 56):
        for v in H + [0]:
            if u == 0 and v == 0: continue
            L.append((u, v))
    return L
R = _raias()
def _viz(F, u, v):   # nível normal em volta da raia (mediana das vizinhas a 3-4 raias, onde a grade não chega)
    D = [(a, b) for a in (-4, -3, 0, 3, 4) for b in (-4, -3, 0, 3, 4) if (a or b)]; P = [np.abs(F[..., (u + a) % N, abs(v + b) if v + b >= 0 else -(v + b)]) for a, b in D if abs(v + b) <= N // 2]; return np.median(np.stack(P, -1), -1)
def mede(q):   # amplitude da grade na pior janela, em níveis de cinza (0-255)
    g = q.astype('f4').mean(2) if q.ndim == 3 else q.astype('f4'); F = np.fft.rfft2(_jan(g) * W); e = 0.
    for u, v in ((0, 8), (0, 16), (8, 0), (16, 0), (8, 8), (56, 8)): e = e + np.maximum(0, np.abs(F[..., u, v]) - 2.0 * _viz(F, u, v)) ** 2
    return 2 * np.sqrt(e) / W.sum()
def limpa(q, folga=1.3):
    h, w = q.shape[:2]; p = N; Q = np.pad(q.astype('f4'), ((p, p), (p, p), (0, 0)), 'reflect'); O = np.zeros_like(Q); S = np.zeros(Q.shape[:2], 'f4')
    for c in range(3):
        J = _jan(Q[..., c]); F = np.fft.rfft2(J * W)
        M = np.ones(F.shape, 'f4')
        for u, v in R:
            g = np.minimum(1, folga * _viz(F, u, v) / (np.abs(F[..., u, v]) + 1e-6))
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    if 0 <= v + b <= N // 2: M[..., (u + a) % N, v + b] = np.minimum(M[..., (u + a) % N, v + b], g)
        X = np.fft.irfft2(F * M, s=(N, N)).astype('f4') * W
        for i in range(X.shape[0]):
            for j in range(X.shape[1]): O[i * PS:i * PS + N, j * PS:j * PS + N, c] += X[i, j]
    n = 1 + (Q.shape[0] - N) // PS, 1 + (Q.shape[1] - N) // PS
    for i in range(n[0]):
        for j in range(n[1]): S[i * PS:i * PS + N, j * PS:j * PS + N] += W * W
    return np.clip((O / np.maximum(S, 1e-3)[..., None])[p:p + h, p:p + w] + .5, 0, 255).astype('u1')
def quais(F, raio=6):   # quadros em que a grade salta em relação aos vizinhos (acontece na emenda dos blocos do modelo, quadro 23)
    p = np.array([np.mean(mede(f) > 1.5) for f in F]); n = len(F); r = np.array([np.median(np.concatenate([p[max(0, i - raio):i], p[i + 1:i + 1 + raio]])) if n > 1 else p[i] for i in range(n)])
    return [i for i in range(n) if p[i] > max(r[i] * 1.2, r[i] + .025)]
