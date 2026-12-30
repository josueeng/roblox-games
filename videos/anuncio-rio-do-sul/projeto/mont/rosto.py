# acompanha a cabeca da cliente no clipe (fluxo optico de pontos, para frente e para tras a partir de um quadro nitido)
# uso: rosto.py inicio_s fim_s referencia_s caixa(x0,y0,x1,y1 em 1920x1080) saida.npy
import sys, os, cv2, numpy as np
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
v = cv2.VideoCapture(S + 'clipes/a-woman-smiling-while-using-her-smartphone-5kfvzwrrni.mp4'); f = v.get(5); n = int(v.get(7))
a, b, r = [int(round(float(x) * f)) for x in sys.argv[1:4]]; b = min(b, n - 1); x0, y0, x1, y1 = map(int, sys.argv[4].split(','))
v.set(1, a); G = []
for _ in range(b - a + 1):
    ok, i = v.read()
    if not ok: break
    G.append(cv2.createCLAHE(2, (8, 8)).apply(cv2.cvtColor(i, cv2.COLOR_BGR2GRAY)))
r -= a; m = np.zeros_like(G[0]); m[y0:y1, x0:x1] = 255
P = np.zeros((len(G), 2)); P[r] = ((x0 + x1) / 2, (y0 + y1) / 2)
for s in (1, -1):
    p = cv2.goodFeaturesToTrack(G[r], 300, .005, 7, mask=m); c = P[r].copy(); k = r
    while 0 <= k + s < len(G):
        q, st, _ = cv2.calcOpticalFlowPyrLK(G[k], G[k + s], p, None, winSize=(31, 31), maxLevel=4)
        w, s2, _ = cv2.calcOpticalFlowPyrLK(G[k + s], G[k], q, None, winSize=(31, 31), maxLevel=4)
        ok = (st.ravel() == 1) & (s2.ravel() == 1) & (np.linalg.norm(w - p, axis=2).ravel() < 1.5)
        d = np.median((q - p)[ok][:, 0], 0); c = c + d; k += s; P[k] = c; p = q[ok]
        if len(p) < 60:
            mm = np.zeros_like(m); xa, ya = (c - [(x1 - x0) / 2, (y1 - y0) / 2]).astype(int); mm[max(ya, 0):max(ya, 0) + y1 - y0, max(xa, 0):max(xa, 0) + x1 - x0] = 255
            p = cv2.goodFeaturesToTrack(G[k], 300, .005, 7, mask=mm)
np.save(sys.argv[5], np.c_[(np.arange(len(G)) + a) / f, P]); print(len(G), 'quadros', np.round(P[::6], 0).tolist())
