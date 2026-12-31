# media alinhada de ~24 quadros da tela do celular (menos ruido, mais detalhe)
import os
import cv2,numpy as np
cv2.setNumThreads(2); S=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; v=cv2.VideoCapture(S+'clipes/taking-photos-of-cupcakes-zzzaw46qiu.mp4'); R=round(2.6*24); v.set(1,R-13); Q=[v.read()[1][60:1080,620:1460] for _ in range(27)]
m=np.zeros((1020,840),'u1'); cv2.fillConvexPoly(m,np.array([[300,130],[690,290],[470,720],[335,900],[190,860],[170,600],[215,330]]),255); g=lambda i:cv2.GaussianBlur(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY),(0,0),1.).astype('f4'); r=g(Q[13]); ac=np.zeros((1020,840,3)); n=0
for d in (1,-1):
    M=np.eye(3,dtype='f4')
    for k in range(13 if d>0 else 12,27 if d>0 else -1,d):
        c,M=cv2.findTransformECC(r,g(Q[k]),M.copy(),cv2.MOTION_HOMOGRAPHY,(3,60,1e-6),m,3)
        if c>.985: ac+=(cv2.warpPerspective(Q[k].astype('f4'),M,(840,1020),flags=cv2.INTER_LANCZOS4|cv2.WARP_INVERSE_MAP)/255.).clip(0,1); n+=1
a=(ac/n).astype('f4'); b=cv2.GaussianBlur(a,(0,0),1.1); a=np.clip(a+(a-b)*.7,0,1); np.save('in.npy',a[...,::-1].copy()); print(n,'quadros')
