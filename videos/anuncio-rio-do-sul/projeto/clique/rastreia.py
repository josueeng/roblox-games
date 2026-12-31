# acompanha a tela do celular dela quadro a quadro (inclusive quando a tela apaga no disparo)
import os
import cv2,numpy as np
cv2.setNumThreads(4); S=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; v=cv2.VideoCapture(S+'clipes/taking-photos-of-cupcakes-zzzaw46qiu.mp4'); A,B=69,118; v.set(1,A); F=[v.read()[1] for _ in range(A,B)]; np.save('quadros.npy',np.stack(F))
g=lambda i:cv2.GaussianBlur(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY).astype('f4'),(0,0),1.2)
r0=83-A; H0=np.load(S+'foto_H.npy'); T=np.array([[1,0,620],[0,1,60],[0,0,1.]]); 
# referencia: t=2.6 (quadro 62) -> primeiro liga o quadro 62 ao 83
v.set(1,62); q62=v.read()[1]; h,w=q62.shape[:2]
def masc(todo):
    m=np.zeros((h,w),'u1'); G=T@H0; p=lambda P:cv2.perspectiveTransform(np.array(P,'f4')[None],G)[0].astype('i4')
    if todo: cv2.fillConvexPoly(m,p([[-.05,-.9],[3.12,-.9],[3.12,3.9],[.55,3.9],[-.05,2.4]]),255)
    else:
        cv2.fillConvexPoly(m,p([[-.25,-1.0],[3.3,-1.0],[3.3,-.02],[-.25,-.02]]),255); cv2.fillConvexPoly(m,p([[3.0,-.1],[3.3,-.1],[3.3,1.9],[3.0,1.9]]),255); cv2.fillConvexPoly(m,p([[.95,.03],[2.1,.03],[2.1,.3],[.95,.3]]),255); cv2.fillConvexPoly(m,p([[1.3,3.45],[1.8,3.45],[1.8,3.95],[1.3,3.95]]),255)
    return m
crit=(3,120,1e-7); c,M=cv2.findTransformECC(g(q62),g(F[0]),np.eye(3,dtype='f4'),cv2.MOTION_HOMOGRAPHY,crit,masc(True),5); print('62->69',round(c,4)); W=[M]
for k in range(1,len(F)):                                   # sempre contra o quadro 62, a partir da posicao anterior
    black=F[k][330:900,900:1150].mean()<16; ini=W[-1].copy(); 
    try: c,M=cv2.findTransformECC(g(q62),g(F[k]),ini,cv2.MOTION_AFFINE if False else cv2.MOTION_HOMOGRAPHY,crit,masc(not black),5)
    except cv2.error as e: c,M=0,ini
    W.append(M); 
    if k%3==0 or black: print(A+k,'%.3f'%((A+k)/24),'escuro' if black else '',round(c,4),(M@np.array([1000,500,1.]))[:2].round(1))
np.save('H.npy',np.stack([m@T@H0 for m in W]))              # unidades da foto (3x4) -> pixel da filmagem, quadros 69..117
