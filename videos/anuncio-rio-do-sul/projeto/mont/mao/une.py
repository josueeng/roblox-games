# junta o recorte do polegar, fecha o miolo e estabiliza no tempo; mede o furo da camera na tela
import os
import numpy as np, cv2
D = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/mont/mao/'
A = np.concatenate([np.load(D + 'dedo_033.npy'), np.load(D + 'dedo_051.npy')]).astype('f4')
C = np.load(D + 'cantos.npy'); F = np.load(D + 'fonte.npy', mmap_mode='r')
k11 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)); k5 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
O = []
for i, a in enumerate(A):
    b = cv2.morphologyEx((a > .35).astype('u1'), cv2.MORPH_CLOSE, k11)
    n, l, s, _ = cv2.connectedComponentsWithStats(b)
    # fica so com a mao direita (maior area a direita)
    j = 1 + int(np.argmax(s[1:, 4])); b = (l == j).astype('u1')
    m = cv2.GaussianBlur(cv2.erode(b, k5).astype('f4'), (0, 0), 1.2)
    g = cv2.GaussianBlur(cv2.dilate(b, k5).astype('f4'), (0, 0), 1.)
    O.append(np.clip(np.maximum(a * g, m), 0, 1))
O = np.stack(O)
np.save(D + 'dedo.npy', O.astype('f2'))
print(O.shape, 'area media %.0f' % (O > .5).sum((1, 2)).mean())
# furo da camera: posicao na tela (0..1)
for q in (33, 50, 68):
    c = C[q].astype('f4'); H = cv2.getPerspectiveTransform(c, np.array([[0, 0], [390, 0], [390, 866], [0, 866]], 'f4'))
    w = cv2.warpPerspective(F[q], H, (390, 866), flags=cv2.INTER_AREA); cv2.imwrite(D + f'ret_{q}.png', w)
