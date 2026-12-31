# geometria da cena da mesa: camera da filmagem, posicoes do prisma e do celular, caminho da camera e mapa da luz. unidade: cm
import numpy as np, json, os, sys
D=os.path.dirname(os.path.abspath(__file__)); G=json.load(open(D+'/cam.json')); F0,TH,RO,HC=G['f'],G['th'],G['ro'],G['h']
W,H,FPS=1080,1920,24
def base(th=TH,ro=RO,h=HC):
    fr=np.array([0,np.cos(th),-np.sin(th)]); di=np.array([1.,0,0]); ba=np.cross(fr,di); R=np.stack([di,ba,fr]); c,s=np.cos(ro),np.sin(ro)
    return np.array([[c,-s,0],[s,c,0],[0,0,1.]])@R, np.array([0,-h/np.tan(th),h])
R0,C0=base()
K0=np.array([[F0,0,960],[0,F0,540],[0,0,1.]])
def P(K,R,C): return K@np.hstack([R,-(R@C)[:,None]])
def proj(M,X):
    X=np.asarray(X,float); q=np.concatenate([X,np.ones(X.shape[:-1]+(1,))],-1)@M.T; return q[...,:2]/q[...,2:]
def Hz(M,z=0.): return np.stack([M[:,0],M[:,1],M[:,2]*z+M[:,3]],1)      # plano z -> imagem
def mesa(u,v,z=0.):                                                       # pixel da filmagem -> mesa
    q=np.linalg.inv(Hz(P(K0,R0,C0),z))@np.array([u,v,1.]); return q[:2]/q[2]
# ---- objetos
FW,FL,FA,FR=7.55,15.6,.86,1.25                     # celular: largura, comprimento, altura, raio do canto
ARO,BORDA=.21,.43                                   # aro dourado; aro + borda preta ate a tela
LADO=6.0; ESC=LADO/4.4; HP=4.4                     # prisma: lado e altura
PR=mesa(1716,300); CE=mesa(1556,842)               # centros na mesa
EIX=np.arctan2(*(PR-CE)[::-1])                     # direcao do celular para o prisma
DISP=float(os.environ.get('DISP','1.2'))
OM=EIX+np.pi                                       # luz colorida vai do prisma ao celular
BET=OM-np.radians(86.2)                            # giro do mapa da luz
def m2t():                                         # mapa da luz (unidades do luz2d) -> mesa
    c,s=np.cos(BET),np.sin(BET); return np.array([[c,-s,PR[0]],[s,c,PR[1]],[0,0,1.]])@np.diag([ESC,ESC,1.])
def cantos_cel(z=FA,folga=0.):                     # cantos do celular em sentido horario a partir do canto superior esquerdo (visto de cima)
    a=EIX-np.pi/2; u=np.array([np.cos(a),np.sin(a)]); v=np.array([-np.sin(a),np.cos(a)]); w,l=FW/2-folga,FL/2-folga
    return np.array([[*(CE+u*x+v*y),z] for x,y in ((-w,l),(w,l),(w,-l),(-w,-l))])
# ---- caminho da camera: do enquadramento da filmagem (mesmo ponto de vista, so girado) ate de frente para o celular
F1=F0*1920/1080.*1.04; K1=np.array([[F1,0,540],[0,F1,960],[0,0,1.]]); LP=704.2   # LP: largura do celular na tela no fim (px)
VIS=(1561.,540.)                                                          # ponto da filmagem que fica no centro do quadro
def _rot(a,b):                                                            # menor giro que leva a em b
    v=np.cross(a,b); c=a@b; X=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+X+X@X/(1+c)
_d=np.linalg.inv(K0)@np.array([*VIS,1.]); _d/=np.linalg.norm(_d); RA=_rot(_d,np.array([0,0,1.]))@R0; CA=C0.copy()
_u=np.array([np.cos(EIX),np.sin(EIX),0]); _r=np.array([np.cos(EIX-np.pi/2),np.sin(EIX-np.pi/2),0]); RB=np.stack([_r,-_u,[0,0,-1.]])
CB=np.array([*CE,FA+F1*FW/LP])
_D=RB@RA.T; _an=np.arccos(np.clip((np.trace(_D)-1)/2,-1,1)); _ax=np.array([_D[2,1]-_D[1,2],_D[0,2]-_D[2,0],_D[1,0]-_D[0,1]])/(2*np.sin(_an))   # giro total do mergulho
_c3=np.array([*CE,FA]); _p0=proj(P(K1,RA,CA),_c3[None])[0]
CSS=(FW-2*BORDA)/390.                                                     # cm por pixel da pagina (tela de 390 px)
def folha(x,y,z=FA):                                                      # ponto da tela (px da pagina) -> mesa
    a=EIX-np.pi/2; u=np.array([np.cos(a),np.sin(a)]); v=np.array([-np.sin(a),np.cos(a)]); p=CE+u*(x*CSS-(FW/2-BORDA))+v*((FL/2-BORDA)-y*CSS); return np.array([*p,z])
def _eixo(D):
    an=np.arccos(np.clip((np.trace(D)-1)/2,-1,1)); return an,(np.array([D[2,1]-D[1,2],D[0,2]-D[2,0],D[1,0]-D[0,1]])/(2*np.sin(an)) if an>1e-6 else np.array([0,0,1.]))
def gira(ax,a): X=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(a)*X+(1-np.cos(a))*X@X
def KF(f): return np.array([[f,0,540],[0,f,960],[0,0,1.]])
def entre(P0,P1,k):                                                       # caminho entre duas camaras: zoom uniforme e centro do celular em linha reta na tela
    (Ra,Ca,fa),(Rb,Cb,fb)=P0,P1; f=fa**(1-k)*fb**k; an,ax=_eixo(Rb@Ra.T); R=gira(ax,an*k)@Ra; d0,d1=Ca-_c3,Cb-_c3; n0,n1=np.linalg.norm(d0),np.linalg.norm(d1); u0,u1=d0/n0,d1/n1; th=np.arccos(np.clip(u0@u1,-1,1)); u=(np.sin((1-k)*th)*u0+np.sin(k*th)*u1)/np.sin(th) if th>1e-6 else u0; C=_c3+u*n0**(1-k)*n1**k
    p0,p1=proj(P(KF(fa),Ra,Ca),_c3[None])[0],proj(P(KF(fb),Rb,Cb),_c3[None])[0]; z0,z1=fa/n0,fb/n1; z=z0**(1-k)*z1**k; q=(z-z0)/(z1-z0) if abs(z1-z0)>1e-9 else k     # posicao acompanha a escala
    w=R@(_c3-C); p=np.linalg.inv(KF(f))@np.array([*(p0*(1-q)+p1*q),1.]); return _rot(w/np.linalg.norm(w),p/np.linalg.norm(p))@R,C,f
INI=json.load(open(D+'/inicio.json')) if os.path.exists(D+'/inicio.json') else None       # camera do primeiro quadro (casada com a mao dela)
PI=(np.array(INI['R']),np.array(INI['C']),INI.get('f',F1)) if INI else None
def pose(e):                                                              # e=0 mesa, e=1 celular de frente; e=-1 celular como ela segurava
    return entre((RA,CA,F1),(RB,CB,F1),e) if e>=0 else entre((RA,CA,F1),PI,-e)
def s5(x): x=min(max(x,0.),1.); return x*x*x*(x*(6*x-15)+10)
def so(x): return s5(min(max(x,0.),1.)**.70)                             # comeca macio, solta depressa, assenta devagar
def anda(t,T):                                                            # recua do celular ate a mesa, avanca quase parado e mergulha
    r=so((t-T['mesa'])/T.get('recuo',1.0)); k=s5((t-T['merg'])/(T['faz']-T['merg'])); d=.05*s5(.5+.5*min(max((t-T['mesa']-.5)/(T['faz']-T['mesa']-.5),0),1))*2-.05
    return -(1-r)+max(d,0)*(1-k)*r+k
def Mt(e):                                                                # e>1: celular ja de frente, avanco lento (e-1 = quanto aproxima)
    if e>1: R,C,f=RB,_c3+(CB-_c3)/e,F1
    else: R,C,f=pose(e)
    return P(KF(f),R,C)
def est(t,T):                                                             # estado da camera no tempo t
    if t<=T['faz']: return anda(t,T)
    if t<T['mao']: x=(t-T['faz'])/(T['mao']-T['faz']); return 1+.042*x*x*(3-2*x)**0*(2-x)
    return 0.
def tela(z=FA): return cantos_cel(z,BORDA)
if __name__=='__main__':
    T=json.load(open(D+'/../filme/tempo.json')); 
    for t in np.arange(T['mesa'],T['faz']+.05,.125): e=anda(t,T); m=Mt(e); c=proj(m,cantos_cel()); print('t %.3f e %.3f'%(t,e),'celular',c.round(0).tolist(),'larg %.0f'%np.hypot(*(c[1]-c[0])),'prisma',proj(m,np.array([[*PR,0]])).round(0).tolist())
