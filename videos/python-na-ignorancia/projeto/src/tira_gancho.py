# apaga o ganchinho da parede atrás do Juninho. uso: tira_gancho.py entrada.png saida.png
import sys, cv2, numpy as np
im = cv2.imread(sys.argv[1]); y0, y1, x0, x1 = 60, 135, 600, 700; r = im[y0:y1, x0:x1].astype(int); esc = (r.max(2) < cv2.GaussianBlur(im, (0, 0), 25)[y0:y1, x0:x1].max(2).astype(int) - 22).astype('u1') * 255
m = np.zeros(im.shape[:2], 'u1'); m[y0:y1, x0:x1] = cv2.dilate(esc, np.ones((9, 9), 'u1')); o = cv2.inpaint(im, m, 7, cv2.INPAINT_TELEA); n = np.random.default_rng(2).normal(0, 2.2, im.shape); o = np.where((m > 0)[..., None], np.clip(o + n, 0, 255), o).astype('u1'); cv2.imwrite(sys.argv[2], o); print('gancho', int((m > 0).sum()))
