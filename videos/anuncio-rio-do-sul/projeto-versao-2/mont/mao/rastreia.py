# rastreio planar da tela: pontos do quadro de referencia (34) para todos os quadros, homografia RANSAC e suavizacao
import cv2,numpy as np
from scipy.signal import savgol_filter
F=np.load('fonte.npy',mmap_mode='r'); R=34; OX=760
g=lambda k:cv2.createCLAHE(3,(12,12)).apply(cv2.cvtColor(F[k],cv2.COLOR_BGR2GRAY))
# tela no quadro de referencia (cantos do retangulo, antes do arredondado) em coordenadas do quadro inteiro
Q=np.array([[243,116],[579,146],[454,952],[97,918]],'f4')+[OX,0]
def mascara(k58):
    m=np.zeros((1080,1920),'u1'); cv2.fillConvexPoly(m,Q.astype(int),255)
    # exclui dedo e a foto que troca
    ded=np.array([[395,505],[560,500],[620,1000],[430,1000],[470,700],[400,600]])+[OX,0]; cv2.fillPoly(m,[ded.astype(int)],0)
    if k58: f=np.array([[180,400],[545,430],[510,690],[140,655]])+[OX,0]; cv2.fillPoly(m,[f.astype(int)],0)
    return m
r=g(R); P={}
for t in (0,1):
    p=cv2.goodFeaturesToTrack(r,700,.004,5,mask=mascara(t)); P[t]=p; print('pontos',t,len(p))
C=[]; E=[]; Hp=np.eye(3)
ordem=list(range(R,-1,-1))+list(range(R+1,len(F))); H={}
for k in ordem:
    base=H.get(k+1) if k<R else H.get(k-1); base=np.eye(3) if base is None else base; p=P[1 if k>=57 else 0]; q0=cv2.perspectiveTransform(p,base).astype('f4'); i=g(k)
    q,s,_=cv2.calcOpticalFlowPyrLK(r,i,p,q0.copy(),winSize=(25,25),maxLevel=3,flags=cv2.OPTFLOW_USE_INITIAL_FLOW); b,s2,_=cv2.calcOpticalFlowPyrLK(i,r,q,p.copy(),winSize=(25,25),maxLevel=3,flags=cv2.OPTFLOW_USE_INITIAL_FLOW)
    ok=(s.ravel()==1)&(s2.ravel()==1)&(np.linalg.norm(b-p,axis=2).ravel()<.6); h,m=cv2.findHomography(p[ok],q[ok],cv2.RANSAC,1.0); H[k]=h; e=np.linalg.norm(cv2.perspectiveTransform(p[ok],h)-q[ok],axis=2).ravel()[m.ravel()==1]; E.append((k,int(m.sum()),float(e.mean())))
c=np.stack([cv2.perspectiveTransform(Q[None],H[k])[0] for k in range(len(F))]); s=savgol_filter(c,11,2,axis=0); print('tremor removido px: max %.2f medio %.3f'%(np.abs(s-c).max(),np.abs(s-c).mean())); np.save('cantos.npy',s); E.sort(); print(' '.join('%d:%d/%.2f'%x for x in E[::6]))
r=[]
for k in (0,14,28,42,56,60,66,75):
    i=F[k].copy(); cv2.polylines(i,[(s[k]*16).astype(int)],True,(0,255,0),1,cv2.LINE_AA,4); r.append(i[60:1010,820:1400])
cv2.imwrite('quadro.jpg',np.hstack([cv2.resize(x,(435,712),interpolation=cv2.INTER_AREA) for x in r]),[1,90]); cv2.imwrite('quadro1.png',r[2])
