# folha com quadros seguidos de um clipe. uso: quadros.py video saida.jpg ini passo n [colunas=8] [lado=250]
import sys,cv2,numpy as np
c=cv2.VideoCapture(sys.argv[1]); F=[]
while True:
    ok,f=c.read()
    if not ok: break
    F.append(f)
i,p,n=map(int,sys.argv[3:6]); C=int(sys.argv[6]) if len(sys.argv)>6 else 8; L=int(sys.argv[7]) if len(sys.argv)>7 else 250; T=[]
s=[cv2.Laplacian(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)[120:400,120:400],cv2.CV_32F).var() for f in F]
for k in range(i,min(len(F),i+p*n),p): z=cv2.resize(F[k],(L*F[k].shape[1]//F[k].shape[0],L),interpolation=cv2.INTER_AREA); cv2.putText(z,f'{k} n{s[k]:.0f}',(5,18),0,.5,(255,255,255),2); T.append(z)
while len(T)%C: T.append(np.zeros_like(T[0]))
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(T[a:a+C]) for a in range(0,len(T),C)]),[1,90]); print(len(F),'quadros; nitidez',[int(x) for x in s[::4]])
