"""Caminho real da luz no prisma: refracao na entrada e na saida para cada comprimento de onda."""
from prisma import *
def caminho(ctr,R,side,ior,ang_in,off=0.0,n=9):
    """ang_in: direcao do feixe (graus) no plano local do prisma; off: deslocamento do ponto de entrada na face. Retorna ponto de entrada, saidas e direcoes no mundo"""
    ap=side/(2*math.sqrt(3)); N=[np.array([math.cos(math.radians(a)),math.sin(math.radians(a))]) for a in(-90,30,150)]
    d=np.array([math.cos(math.radians(ang_in)),math.sin(math.radians(ang_in))]); k=min(range(3),key=lambda j:d@N[j]); nf=N[k]; tg=np.array([-nf[1],nf[0]]); E=nf*ap+tg*off; res=[]
    for j in range(n):
        l=j/(n-1); io=ior[0]+(ior[1]-ior[0])*l; ci=-d@nf; ct=math.sqrt(1-(1-ci*ci)/io**2); d1=d/io+nf*(ci/io-ct); d1/=np.linalg.norm(d1); o=E-nf*1e-6
        for _ in range(3):
            ts=[((ap-o@m)/(d1@m) if d1@m>1e-9 else 1e9) for m in N]; q=int(np.argmin(ts)); p=o+d1*ts[q]; m=N[q]; c2=d1@m; s2=io*io*(1-c2*c2)
            if s2<1: d2=d1*io+m*(math.sqrt(1-s2)-io*c2); d2/=np.linalg.norm(d2); res.append((l,p,d1.copy(),d2,m)); break
            d1=d1-m*2*c2; o=p-m*1e-6
    W=lambda v:np.asarray(ctr,float)+R@np.array([v[0],v[1],0.]); D=lambda v:R@np.array([v[0],v[1],0.])
    return dict(E=W(E),d=D(d),nf=D(nf),raios=[(l,W(p),D(a),D(b),D(m)) for l,p,a,b,m in res],e1=R@V(1,0,0),e2=R@V(0,1,0),loc=[(l,p,a,b) for l,p,a,b,m in res],E2=E)
def leque(F,ct,ctr,R,r1=4.0,w=.05,gain=1.0,soft=1.0,abre=1.0,interno=True,gi=1.0):
    """abre: 0..1 quanto da luz ja saiu"""
    A,B=ct['loc'][0],ct['loc'][-1]; pa,da=A[1],A[3]; pb,db=B[1],B[3]; den=da[0]*db[1]-da[1]*db[0]; t=((pb-pa)[0]*db[1]-(pb-pa)[1]*db[0])/den; vx=pa+da*t  # apice virtual
    aa,ab=math.atan2(da[1],da[0]),math.atan2(db[1],db[0]); O=np.asarray(ctr,float)+R@V(vx[0],vx[1],0); m=ct['raios'][0][4]; r0=max(np.linalg.norm(pa-vx),np.linalg.norm(pb-vx))
    if abre>0: F.fan(O,ct['e1'],ct['e2'],aa,ab,0.0,r0+r1*abre,w=w,sigma=1,gain=gain,soft=soft,clipN=m,clipD=float(m@ct['raios'][0][1]))
    if interno:
        ia,ib=math.atan2(A[2][1],A[2][0]),math.atan2(B[2][1],B[2][0]); F.fan(ct['E'],ct['e1'],ct['e2'],ia,ib,0.0,9,w=w*.8,gain=gain*gi,soft=soft*.6,inside=1)
