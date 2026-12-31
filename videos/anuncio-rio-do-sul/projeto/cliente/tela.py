# cantos da tela verde (retas ajustadas nas bordas) e movimento da camera/mao na tomada nitida
import cv2,numpy as np
ref=80; I={k:cv2.imread(f'a/{k:04d}.jpg') for k in range(60,100)}; r=I[ref]; f=r.astype('f4'); gr=cv2.GaussianBlur(f[...,1]-(f[...,0]+f[...,2])/2,(0,0),1.); 
b=np.array([[1067,133],[1420,285],[1028,891],[682,697]],'f8')
for volta in range(3):                                       # procura a meia altura do verde na normal de cada lado
    L=[]
    for i in range(4):
        p,z=b[i],b[(i+1)%4]; d=(z-p)/np.hypot(*(z-p)); nn=np.array([d[1],-d[0]]); P=[]
        for u in np.linspace(.10,.90,160):
            c=p+(z-p)*u; o=np.arange(-12,12.01,.25); x=c[0]+nn[0]*o; y=c[1]+nn[1]*o; v=cv2.remap(gr,x.astype('f4')[None],y.astype('f4')[None],1)[0]; hi=np.median(v[:16]); lo=v[60:].min()
            if hi-lo<18: continue
            m=(hi+lo)/2; j=np.where((v[:-1]>=m)&(v[1:]<m))[0]
            if len(j): j=j[0]; P.append(c+nn*(o[j]+.25*(v[j]-m)/(v[j]-v[j+1])))
        P=np.array(P)
        for _ in range(4):
            vx,vy,x0,y0=cv2.fitLine(P.astype('f4'),cv2.DIST_HUBER,0,.01,.01).ravel(); e=np.abs((P-[x0,y0])@np.array([vy,-vx])); P=P[e<max(1.2,2.2*np.median(e))]
        L.append(np.array([vy,-vx,vx*y0-vy*x0])); 
        if volta==2: print('lado',i,len(P),'erro %.2f px'%e.mean())
    b=np.array([(lambda p:p[:2]/p[2])(np.cross(L[i-1],L[i])) for i in range(4)])
Q=b; print('cantos',Q.round(1).tolist())
G=lambda i:cv2.cvtColor(i,cv2.COLOR_BGR2GRAY); m=np.zeros(r.shape[:2],'u1'); cv2.fillConvexPoly(m,(Q+(Q-Q.mean(0))*.35).astype('i4'),255); p0=cv2.goodFeaturesToTrack(G(r),500,.004,9,mask=m); H=[]
for k in range(60,100):
    p1,st,_=cv2.calcOpticalFlowPyrLK(G(r),G(I[k]),p0,None,winSize=(31,31),maxLevel=4); p2,s2,_=cv2.calcOpticalFlowPyrLK(G(I[k]),G(r),p1,None,winSize=(31,31),maxLevel=4); ok=(st&s2).ravel()>0; ok&=np.hypot(*(p2-p0)[:,0].T)<.6
    M,i=cv2.estimateAffinePartial2D(p0[ok],p1[ok],ransacReprojThreshold=1.2); H.append(M); 
H=np.array(H); mv=[(M@np.append(Q.mean(0),1)-Q.mean(0)).round(1).tolist() for M in H[::6]]; print('andou',mv,'pontos',int(ok.sum()))
np.savez('tela.npz',Q=Q,H=H,k0=60,ref=ref); np.save('ref_in.npy',(r[...,::-1]/255.).astype('f2'))
v=r.copy(); cv2.polylines(v,[(Q*16).astype('i4')],True,(0,0,255),2,cv2.LINE_AA,4); cv2.imwrite('v4.jpg',v[40:980,560:1560],[1,90])
