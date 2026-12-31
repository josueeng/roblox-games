# tira o fundo branco do prendedor, inclusive entre as hastes. uso: recorta_prendedor.py entrada.png saida.png
import sys, cv2, numpy as np
im = cv2.imread(sys.argv[1]).astype('f4'); s = im.max(2) - im.min(2); m = ((s > 34) | (im.max(2) < 176)).astype('u1'); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), 'u1'))
n, l, st, _ = cv2.connectedComponentsWithStats(m); m = (l == 1 + int(np.argmax(st[1:, 4]))).astype('u1')
n, l, st, _ = cv2.connectedComponentsWithStats(1 - m, connectivity=4)   # tapa só os furinhos (brilho do metal e da madeira)
for i in range(1, n):
    if st[i, 4] < 90: m[l == i] = 1
a = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), 'u1')).astype('f4'), (0, 0), .9); dentro = cv2.erode(m, np.ones((5, 5), 'u1')); c = im.copy()   # borda recebe a cor de dentro, sem franja branca
for _ in range(4):
    p = cv2.blur(dentro.astype('f4'), (3, 3)); q = cv2.blur(c * dentro[..., None], (3, 3)) / np.maximum(p, 1e-4)[..., None]; nv = (dentro == 0) & (p > 0); c[nv] = q[nv]; dentro = ((dentro > 0) | nv).astype('u1')
x, y, w, h = cv2.boundingRect((a > .1).astype('u1')); o = np.dstack([c, a * 255]).clip(0, 255).astype('u1')[y:y + h, x:x + w]; cv2.imwrite(sys.argv[2], o); print('prendedor', o.shape)
