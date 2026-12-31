# entrada da recuperacao de detalhe da mesa: media.npy -> sr_in.npy
import numpy as np, cv2
g = np.clip(np.load('media.npy'), 0, 1) ** (1 / 2.2)
a = cv2.resize(g, (1920, 1080), interpolation=cv2.INTER_AREA)
a = np.clip(a + (a - cv2.GaussianBlur(a, (0, 0), 1.0)) * .6, 0, 1)
np.save('sr_in.npy', a[:, 1100:, ::-1].astype('f4'))
