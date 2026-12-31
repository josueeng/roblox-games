# Luz de uma fresta de sol atravessando um prisma, vista na mesa. Dispersao calculada comprimento de onda por comprimento de onda.
import numpy as np
from math import erf
A=4.4; R=A/np.sqrt(3)                       # prisma equilatero, lado 4,4 cm
ROT=np.radians(0.0)
EXT=(-13.0,15.0,-13.0,27.0); PX=56          # area da mesa coberta pelo mapa (cm) e resolucao (px por cm)
def cie(l):
    g=lambda x,m,a,b:np.exp(-.5*((x-m)*np.where(x<m,a,b))**2)
    X=1.056*g(l,599.8,.0264,.0323)+.362*g(l,442.0,.0624,.0374)-.065*g(l,501.1,.0490,.0382); Y=.821*g(l,568.8,.0213,.0247)+.286*g(l,530.9,.0613,.0322); Z=1.217*g(l,437.0,.0845,.0278)+.681*g(l,459.0,.0385,.0725)
    return np.stack([X,Y,Z],-1)
M=np.array([[3.2406,-1.5372,-.4986],[-.9689,1.8758,.0415],[.0557,-.2040,1.0570]])
L=np.linspace(405,690,58); C=cie(L)@M.T
# leva cores fora do sRGB para dentro (dessatura o minimo) e normaliza para a soma dar branco
mn=np.minimum(C.min(1),0); C=C-mn[:,None]*.82; C=np.maximum(C,0); C=C/C.sum(0)
def ior(l,disp=1.0):                         # vidro denso; disp abre o leque para leitura em tela
    b=1.6200; k=(l-546.)/(690-405.)
    return b-disp*.118*k+disp*.060*k*k
def rot(v,a): c,s=np.cos(a),np.sin(a); return np.array([c*v[0]-s*v[1],s*v[0]+c*v[1]])
def refr(d,n,e):                             # n aponta contra d; e=n1/n2
    c=-d@n; k=1-e*e*(1-c*c)
    return None if k<0 else e*d+(e*c-np.sqrt(k))*n
sst=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
ANG=np.radians(38.0); GIRO=ANG+np.radians(24.1)          # desvio minimo: 24,1 graus de cada lado dentro do vidro
def meio():                                 # deslocamento que leva a fresta ao meio da face de entrada
    ap,v3=[np.array([R*np.cos(a),R*np.sin(a)]) for a in (np.radians(-90)+GIRO,np.radians(150)+GIRO)]; p=np.array([-np.sin(ANG),np.cos(ANG)]); return ((ap*.52+v3*.48)@p)
def mapa(desloc,ang_in=ANG,w=.72,giro=GIRO,disp=1.0,px=PX):
    desloc=desloc+meio()
    x0,x1,y0,y1=EXT; W,H=int((x1-x0)*px),int((y1-y0)*px)
    X,Y=np.meshgrid(x0+(np.arange(W)+.5)/px,y0+(np.arange(H)+.5)/px); X=X.astype('f4'); Y=Y.astype('f4'); O=np.zeros((H,W,3),'f4')
    V=[rot(np.array([R*np.cos(a),R*np.sin(a)]),giro) for a in np.radians([-90,30,150])]   # vertices em sentido anti-horario
    d0=np.array([np.cos(ang_in),np.sin(ang_in)]); p0=np.array([-d0[1],d0[0]])
    F=[(V[i],V[(i+1)%3]) for i in range(3)]; nrm=lambda a,b:(lambda t:np.array([t[1],-t[0]])/np.hypot(*t))(b-a)     # normal para fora
    E=[f for f in F if nrm(*f)@d0<-1e-6]                       # faces iluminadas
    dentro=np.ones((H,W),bool)
    for a,b in F: n=nrm(a,b); dentro&=((X-a[0])*n[0]+(Y-a[1])*n[1])<0
    pen=lambda l:.030+.0042*np.maximum(l,0)                    # penumbra cresce com a distancia
    def faixa(q0,q1,d,cor,ini,fim=None,ext=None):              # faixa entre os pontos q0 e q1 seguindo a direcao d
        p=np.array([-d[1],d[0]]); a,b=sorted((q0@p,q1@p)); v=X*p[0]+Y*p[1]; l=(X-(q0[0]+q1[0])/2)*d[0]+(Y-(q0[1]+q1[1])/2)*d[1]; s=pen(l+ini)
        m=(v>a-.6)&(v<b+.6)&(l>-3); 
        if ext is not None: m&=ext
        if not m.any(): return None
        z=np.zeros((H,W),'f4'); vv,ss=v[m],s[m]; z[m]=sst((vv-a)/ss/2+.5)*sst((b-vv)/ss/2+.5)*np.exp(-np.maximum(l[m]+ini,0)/60); return z*cor if np.isscalar(cor) else z
    c0=desloc; u0,u1=c0-w/2,c0+w/2; us=sorted([v@p0 for v in V]); s0,s1=us[0],us[-1]
    sombra=(X*p0[0]+Y*p0[1]>s0)&(X*p0[0]+Y*p0[1]<s1)          # silhueta do prisma vista pela fresta
    P=lambda u,k=-60:p0*u+d0*k
    # luz direta: antes do prisma e o que passa por fora
    z=faixa(P(u0),P(u1),d0,1.0,-60+14)
    lng=X*d0[0]+Y*d0[1]
    frente=np.zeros((H,W),bool)
    for a,b in E:                                              # pontos antes das faces iluminadas
        n=nrm(a,b); ua,ub=sorted((a@p0,b@p0)); up=X*p0[0]+Y*p0[1]; frente|=(up>=ua)&(up<=ub)&(((X-a[0])*n[0]+(Y-a[1])*n[1])>=0)
    ok=(~sombra)|frente; O+=((z*ok)[...,None])
    for a,b in E:
        n=nrm(a,b); ua,ub=sorted((a@p0,b@p0)); lo,hi=max(u0,ua),min(u1,ub)
        if hi-lo<1e-3: continue
        hit=lambda u:P(u)+d0*(((a-P(u))@n)/(d0@n)); q0,q1=hit(lo),hit(hi); fora=(X-a[0])*n[0]+(Y-a[1])*n[1]>0
        r1=d0-2*(d0@n)*n; z=faixa(q0,q1,r1,.055,0,ext=fora); O+=0 if z is None else z[...,None]   # reflexo fraco
        dens=(hi-lo)
        for k,l in enumerate(L):
            nn=ior(l,disp); d1=refr(d0,n,1/nn)
            p1=np.array([-d1[1],d1[0]]); w1=abs((q1-q0)@p1); z=faixa(q0,q1,d1,1.0,0,ext=dentro); 
            if z is not None: O+=(z*(dens/w1)*.42)[...,None]*C[k].astype('f4')                    # caminho dentro do vidro
            for a2,b2 in F:
                n2=nrm(a2,b2)
                if d1@n2<=1e-6: continue
                g=lambda q:q+d1*(((a2-q)@n2)/(d1@n2)); e0,e1=g(q0),g(q1); t=(b2-a2)/np.hypot(*(b2-a2)); La=np.hypot(*(b2-a2)); t0,t1=(e0-a2)@t,(e1-a2)@t; c,d=max(0,min(t0,t1)),min(La,max(t0,t1))
                if d-c<1e-3: continue
                fr=(d-c)/max(abs(t1-t0),1e-9); f0,f1=a2+t*c,a2+t*d; d2=refr(d1,-n2,nn); ex=(X-a2[0])*n2[0]+(Y-a2[1])*n2[1]>0
                if d2 is None: continue
                p2=np.array([-d2[1],d2[0]]); w2=max(abs((f1-f0)@p2),1e-3); z=faixa(f0,f1,d2,1.0,0,ext=ex)
                if z is not None: O+=(z*(dens*fr/w2)*.9)[...,None]*C[k].astype('f4')
    return O[::-1]                                             # linha 0 = y maximo
if __name__=='__main__':
    import cv2,time; t=time.time(); ims=[]
    for s in (-3.4,-1.2,0):
        o=mapa(s,px=22); ims.append(np.clip(o*.9,0,1)**(1/2.2))
    print('%.1fs'%(time.time()-t)); cv2.imwrite('luz2d.png',(np.hstack(ims)[...,::-1]*255).astype('u1'))
