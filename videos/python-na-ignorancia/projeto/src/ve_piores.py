# mostra, de cada clipe de fala, a janela com o rosto menos nítido (onde o modelo costuma "derreter" a face). uso: ve_piores.py saida.jpg clipe.mp4... [--lado=230]
import sys,cv2,numpy as np,os
A=[a for a in sys.argv[2:] if not a.startswith('--')]; L=int(next((a[7:] for a in sys.argv if a.startswith('--lado=')),230)); R=[]
for f in A:
    c=cv2.VideoCapture(f); F=[]
    while True:
        ok,x=c.read()
        if not ok: break
        F.append(x)
    g=[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY)[110:410,110:400] for x in F]; s=np.array([cv2.Laplacian(cv2.GaussianBlur(z,(0,0),1.0),cv2.CV_32F).var() for z in g]); m=np.median(s); w=np.convolve(s,np.ones(9)/9,'same'); w[:4]=w[-4:]=9e9; k=int(w.argmin()); mov=[0]+[float(np.abs(a.astype('f4')-b).mean()) for a,b in zip(g[1:],g[:-1])]
    ini=max(0,min(len(F)-16,k-8)); T=[]
    for q in range(ini,min(len(F),ini+16),2): z=cv2.resize(F[q],(L,L),interpolation=cv2.INTER_AREA); cv2.putText(z,f'{q}: {s[q]/m:.2f}',(4,16),0,.45,(255,255,255),1); T.append(z)
    while len(T)<8: T.append(np.zeros_like(T[0]))
    cv2.putText(T[0],os.path.basename(f)[:-4],(4,L-8),0,.45,(0,255,255),1); R.append(np.hstack(T)); print(os.path.basename(f)[:-4],'quadros',len(F),'pior %.2f da mediana no quadro %d'%(w[k]/m,k),'fração mole %.2f'%float((s<.6*m).mean()),'nitidez inicial/mediana %.2f'%(s[:6].mean()/m))
cv2.imwrite(sys.argv[1],np.vstack(R),[1,88])
