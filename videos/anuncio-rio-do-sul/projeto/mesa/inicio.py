# camera do primeiro quadro da mesa: a foto na tela do celular 3D cai no mesmo lugar em que estava na mao dela
import cv2,numpy as np,json,geo as g
H=np.load('../clique/H2.npy'); A=69; c=lambda k:cv2.perspectiveTransform(np.array([[[0,0],[3,0],[3,4],[0,4]]],'f4'),H[k-A])[0]
k=np.arange(72,118); X=np.array([c(q).mean(0) for q in k]); fx=np.polyfit(k,X[:,0],5); cx=lambda q:np.polyval(fx,q); print('centro da foto',X[::6].round(1).tolist(),'ajuste',[round(cx(q),1) for q in k[::6]])
E=1920/1080.; YF=108.                                # YF: topo da foto na pagina (px)
corte=lambda q:float(cx(q)-540/E-8)                  # janela 9:16 que acompanha o celular
q=109; Q=(c(q)-[corte(q),0])*E; print('foto no corte',Q.round(1).tolist())
W=np.array([g.folha(x,y) for x,y in ((0,YF),(390,YF),(390,YF+520),(0,YF+520))]); o=W.mean(0)
# teleobjetiva, como na filmagem dela; a lente abre junto com o recuo
FI=g.F1*2.8; KK=g.KF(FI)
ok,rs,ts,er=cv2.solvePnPGeneric((W-o).astype('f8'),Q.astype('f8'),KK,None,flags=cv2.SOLVEPNP_IPPE); print('erro px',er.ravel())
best=None
for r,t in zip(rs,ts):
    r,t=cv2.solvePnPRefineLM((W-o).astype('f8'),Q.astype('f8'),KK,None,r,t); R=cv2.Rodrigues(r)[0]; C=-R.T@t.ravel()+o; p=g.proj(g.P(KK,R,C),W); e=np.abs(p-Q).max(); print('altura',C[2].round(1),'erro max %.1f px'%e,'inclinacao',np.degrees(np.arccos(-R[2,2])).round(1))
    if C[2]>0 and (best is None or e<best[0]): best=(e,R,C)
json.dump(dict(R=best[1].tolist(),C=best[2].tolist(),f=FI,x0={int(i):round(corte(i),2) for i in range(70,113)}),open('inicio.json','w')); print('distancia',np.linalg.norm(best[2]-o),'mesa',np.linalg.norm(g.CA-o),'fim',np.linalg.norm(g.CB-o))
