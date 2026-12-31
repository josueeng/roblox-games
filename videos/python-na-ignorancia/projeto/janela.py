# profundidade do plano do jumento: parede perto, quintal longe, bicho no meio
import cv2, numpy as np, os
A = os.path.dirname(os.path.abspath(__file__)) + '/imagens/'
for n in ('jumento', 'jumento2'):
    if not os.path.exists(A + n + '.png'): continue
    h, w = cv2.imread(A + n + '.png').shape[:2]; p = np.ones((h, w), 'f4'); p[240:995, 212:665] = .25; cv2.ellipse(p, (400, 700), (105, 220), 0, 0, 360, .62, -1); cv2.ellipse(p, (430, 960), (140, 180), 0, 0, 360, .62, -1); p[995:] = 1; p[:, :212] = 1; p[:, 665:] = 1; p[:240] = 1; cv2.imwrite(A + n + '_prof.png', (cv2.GaussianBlur(p, (0, 0), 7) * 255).astype('u1')); print(n)
