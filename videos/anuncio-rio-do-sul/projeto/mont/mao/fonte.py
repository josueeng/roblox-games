# separa os quadros do celular real: 3,2 s do clipe a partir de 16,6 s
import os
import cv2, numpy as np
S = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/'
v = cv2.VideoCapture(S + 'clipes/a-graphic-designer-scrolls-his-website-8hrujf7oyd.mp4')
f = v.get(cv2.CAP_PROP_FPS)
v.set(cv2.CAP_PROP_POS_FRAMES, int(16.6 * f))
F = np.stack([v.read()[1] for _ in range(int(3.2 * f))])
np.save(S + 'mont/mao/fonte.npy', F)
print(F.shape)
