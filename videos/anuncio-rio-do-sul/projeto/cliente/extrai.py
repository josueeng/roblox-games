import os
import cv2,numpy as np,sys
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/clipes/'
for c,o,a,b in (('iphone-with-green-screen-psjanamivz','a',60,100),('using-iphone-with-green-screen-7qzcrtc3h9','b',122,156)):
    v=cv2.VideoCapture(S+c+'.mp4'); v.set(1,a); print(v.get(3),v.get(4))
    for k in range(a,b): i=v.read()[1]; i=i if i.shape[0]==1080 else cv2.resize(i,(1920,1080),interpolation=cv2.INTER_AREA); cv2.imwrite(f'{o}/{k:04d}.jpg',i,[1,97])
R=[cv2.resize(cv2.imread(f)[:,560:1560],(500,540),interpolation=cv2.INTER_AREA) for f in ('a/0060.jpg','a/0099.jpg','b/0134.jpg','b/0140.jpg','b/0144.jpg','b/0150.jpg')]
cv2.imwrite('v.jpg',np.vstack([np.hstack(R[:3]),np.hstack(R[3:])]),[1,90])
