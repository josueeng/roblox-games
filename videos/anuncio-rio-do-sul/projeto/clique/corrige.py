# tela apagada: movimento medido so no aro dourado e na barra de cima, contra o ultimo quadro aceso (rapido, sem deformar)
import cv2,numpy as np
cv2.setNumThreads(4); F=np.load('quadros.npy'); H=np.load('H.npy'); A=69; g=lambda i:cv2.GaussianBlur(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY).astype('f4'),(0,0),1.5)
r=99-A; G=H[r]; h,w=F[0].shape[:2]; p=lambda P:cv2.perspectiveTransform(np.array(P,'f4')[None],G)[0].astype('i4'); m=np.zeros((h,w),'u1')
cv2.fillConvexPoly(m,p([[-.28,-.95],[1.6,-1.0],[1.6,-.62],[-.28,-.55]]),255); cv2.fillConvexPoly(m,p([[-.28,-.95],[-.03,-.95],[-.03,.9],[-.28,.9]]),255); cv2.fillConvexPoly(m,p([[.95,.03],[2.1,.03],[2.1,.3],[.95,.3]]),255); cv2.fillConvexPoly(m,p([[-.02,-.7],[.45,-.7],[.45,-.3],[-.02,-.3]]),255)
E=np.eye(2,3,dtype='f4'); out=H.copy()
for k in range(99,112):
    c,E=cv2.findTransformECC(g(F[r]),g(F[k-A]),E.copy(),cv2.MOTION_EUCLIDEAN,(3,80,1e-6),m,5); e=np.vstack([E,[0,0,1]]); print(k,round(c,4),(e@np.array([1095.5,554.7,1]))[:2].round(1),'antes',(H[k-A]@np.linalg.inv(H[0])@np.array([1027,514,1.]))[:2].round(1))
    if k>99: out[k-A]=e@G
# a partir de 112 volta o rastreio completo; liga os dois sem salto
d=[]
for k in (112,113,114): d.append(k)
np.save('H2.npy',out)
c=lambda k,M:cv2.perspectiveTransform(np.array([[[0,0],[3,0],[3,4],[0,4]]],'f4'),M[k-A])[0]
for k in (96,98,99,100,102,104,106,108,110,111,112,113,115,117): print(k,c(k,out).round(1).tolist())
