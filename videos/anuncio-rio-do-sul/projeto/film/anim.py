"""Ferramentas de animacao: curvas, atores, celular em pecas, andaime, ferramentas e baloes."""
from prisma import *
import json
META=json.load(open(HERE+'/tex/meta.json')); LAY=META['_L']; PI=math.pi; TAU=2*PI
# ---------- curvas ----------
def cl(x,a=0.,b=1.): return a if x<a else b if x>b else x
o3=lambda x:1-(1-x)**3; i3=lambda x:x**3; i2=lambda x:x*x; o2=lambda x:1-(1-x)**2; o5=lambda x:1-(1-x)**5; i5=lambda x:x**5
io3=lambda x:4*x**3 if x<.5 else 1-(-2*x+2)**3/2; io5=lambda x:16*x**5 if x<.5 else 1-(-2*x+2)**5/2; ss=lambda x:x*x*(3-2*x); lin=lambda x:x
def back(x,s=1.7): return 1+(s+1)*(x-1)**3+s*(x-1)**2
def inback(x,s=1.7): return (s+1)*x**3-s*x*x
expo=lambda x:1. if x>=1 else 1-2**(-10*x)
def seg(t,a,b,e=o3): return e(cl((t-a)/(b-a)))
def mix(a,b,x):
    if isinstance(a,(int,float)) and isinstance(b,(int,float)): return a+(b-a)*x
    return np.asarray(a,float)*(1-x)+np.asarray(b,float)*x
def KF(t,ks):
    if t<=ks[0][0]: return ks[0][1]
    for i in range(1,len(ks)):
        if t<=ks[i][0]: a,b=ks[i-1],ks[i]; return mix(a[1],b[1],(b[2] if len(b)>2 else io3)((t-a[0])/(b[0]-a[0])))
    return ks[-1][1]
def mola(t,f=2.6,z=.38):
    if t<=0: return 0.
    w=TAU*f; wd=w*math.sqrt(1-z*z); return 1-math.exp(-z*w*t)*(math.cos(wd*t)+z*w/wd*math.sin(wd*t))
def cai(t,d=.22): return 0. if t<0 else math.exp(-t/d)
def osc(t,f=3.,d=.25): return 0. if t<0 else math.exp(-t/d)*math.sin(TAU*f*t)
def treme(t,t0,amp,dec=.14): 
    x=t-t0; k=amp*cai(x,dec); return np.array([k*math.sin(x*97+1),k*math.sin(x*113+2.1),0.])
def salto(t,t0,d,h):
    """altura e esmagamento de um salto que comeca em t0 e dura d"""
    x=(t-t0)/d
    if x<-.35 or x>2: return 0.,0.
    if x<0: return 0.,-.22*math.sin(PI*(x+.35)/.35)
    if x<1: return 4*h*x*(1-x),.16*abs(1-2*x)**1.5
    y=(x-1)*d; return 0.,-.30*cai(y,.07)*math.cos(TAU*3.2*y)
# ---------- vozes ----------
VZ=json.load(open(HERE+'/voz.json')) if os.path.exists(HERE+'/voz.json') else []
def boca(nome,t):
    o=0.;r=.2
    for v in VZ:
        if v['q']!=nome: continue
        x=(t-v['t0'])*60
        if 0<=x<len(v['env'])-1: i=int(x); f=x-i; a=v['env'][i]*(1-f)+v['env'][i+1]*f; 
        else: continue
        if a>o: o=a; r=v['rnd'][i]
    return o,r
# ---------- atores ----------
HEX={'design':'#FF2F45','texto':'#FF7A0A','fotos':'#FFC400','zap':'#16C95B','codigo':'#1F7BFF','publicar':'#8F43FF'}
COR={k:hexl(v) for k,v in HEX.items()}; COR['luz']=np.array([.80,.83,.90]); ORD=['design','texto','fotos','zap','codigo','publicar']; SEM={'luz':0,'design':1,'texto':2,'fotos':3,'zap':4,'codigo':5,'publicar':6}
def pisca(t,s):
    p=2.3+(s*.618%1)*1.4; x=(t+s*1.37)%p; c=.062
    return 1. if x>2*c else abs(x-c)/c*.94+.06
def ator(F,t,n,pos,yaw=0.,size=1.1,roll=0.,pitch=0.,sq=0.,bend=(0,0),hl=None,hr=None,vivo=1.,eye=None,mouth=None,fala=1.,**k):
    s=SEM[n]; b=math.sin(t*TAU*.85+s*1.9); m,r=boca(n,t); m*=fala
    if mouth is not None: m=max(m,mouth)
    sy=1+sq+.016*b*vivo+.045*m; sx=1/math.sqrt(max(sy,.3)); e=pisca(t,s) if vivo else 1.; e=(e,e) if eye is None else tuple(min(e,q) if q>.3 else q for q in eye)
    hl=np.array(hl if hl is not None else (-.60,.22+.02*b,.18),float); hr=np.array(hr if hr is not None else (.60,.22-.02*b,.18),float)
    roll=roll+.018*math.sin(t*TAU*.43+s)*vivo; pitch=pitch-.05*m
    if n=='luz': k.setdefault('irid',1); k.setdefault('emis',.42); k.setdefault('hat',0)
    k.setdefault('mRound',r if m>.02 else .15); k.setdefault('blush',.7)
    F.agent(pos,COR[n],size=size,yaw=yaw,pitch=pitch,roll=roll,sx=sx,sy=sy,bend=bend,eye=e,mouth=m,hl=hl,hr=hr,**k)
    R=Ry(yaw)@Rx(pitch)@Rz(roll); P=np.asarray(pos,float)
    def W(p): p=np.asarray(p,float); return P+R@(np.array([p[0]*sx+bend[0]*p[1]*sy,p[1]*sy,p[2]*sx+bend[1]*p[1]*sy])*size)
    def WH(p): return P+R@(np.asarray(p,float)*size)
    def loc(p): return R.T@(np.asarray(p,float)-P)/size
    return dict(W=W,WH=WH,loc=loc,R=R,size=size,pos=P,boca=W((0,.30,.27)),topo=W((0,1.02,0)),hl=WH(hl),hr=WH(hr))
# ---------- celular ----------
WS,HS=1.94,4.2; HZ=.075
class Cel:
    def __init__(s,F,c=(0,2.27,0),R=None,k=1.): s.F=F; s.c=np.asarray(c,float); s.R=np.eye(3) if R is None else R; s.k=k
    def p(s,x,y,z=0.): return s.c+s.R@(np.array([(x-195)/390*WS,(422-y)/844*HS,HZ+z])*s.k)
    def corpo(s,tex=None,gain=.92,cor=(.030,.040,.055),brilho=1.,tint=(1,1,1)):
        k=s.k; s.F.slab(s.c,(WS/2+.075)*k,(HS/2+.075)*k,HZ*k,s.R,rc=.27*k,rb=.055*k,col=cor,metal=.55,emis=.05,coat=1.1)
        if tex: s.tela(tex,(0,0,390,844),gain=gain*1.05,tint=tint)
    def tela(s,tex,box=(0,0,390,844),gain=.92,op=1.,z=.004,mode=0,tint=(1,1,1),coat=.55):
        """recorte da tela em px logicos; tex cobre a tela toda"""
        x0,y0,x1,y1=box
        if x1-x0<.5 or y1-y0<.5: return
        c=s.p((x0+x1)/2,(y0+y1)/2,z); u=s.R@V((x1-x0)/390*WS/2*s.k,0,0); v=s.R@V(0,(y1-y0)/844*HS/2*s.k,0); full=(x1-x0>389 and y1-y0>843)
        s.F.quad(c,u,v,tex,(x0/390,y0/844,x1/390,y1/844),mode=mode,gain=gain,op=op,rad=.20/HS*2 if full else 0,coat=coat,tint=tint,z=(z-.004)*60)
    def peca(s,n,z=0.,sc=1.,rot=0.,dx=0.,dy=0.,tex=None,gain=.95,Rx_=None,esp=.045,rc=None,col=(.9,.9,.9),box=None,fade=1.,emis=.0):
        """peca do site como bloco 3D; z = distancia da tela"""
        if sc<=.01: return None
        x,y,w,h=box or LAY[n]; k=s.k; c=s.p(x+w/2+dx,y+h/2+dy,esp+z); R=s.R@Rz(rot); R=R@Rx_ if Rx_ is not None else R
        rr={'bar':19,'head':8,'photo':26,'cta':33,'c1':18,'c2':18,'c3':18}.get(n,10) if rc is None else rc
        s.F.slab(c,w/390*WS/2*sc*k,h/844*HS/2*sc*k,esp*sc*k,R,rc=rr/390*WS*sc*k,rb=.018*sc*k,col=col,tex=tex or 'p_'+n,gain=gain,coat=.7,fade=fade,emis=emis); return c
def luzTela(F,cel,cor,g=1.): F.S['scrPos']=cel.c+cel.R@V(0,0,.1); F.S['scrN']=cel.R@V(0,0,1); F.S['scrCol']=np.asarray(cor)*g
# ---------- andaime ----------
MAD=(.62,.36,.15); ACO=(.42,.50,.58)
NIV={'texto':(-1,2.92),'fotos':(1,1.86),'codigo':(-1,.92)}
def andaime(F,g=lambda k:1.,exp=None):
    """g(k): crescimento 0..1 de cada peca; exp: funcao(k)->(desloc,rot) para desmontar"""
    k=0
    def poste(x,z,h):
        nonlocal k; q=g(k); 
        if q>.01:
            a,b=V(x,0,z),V(x,h*q,z); d=V(0,0,0) if exp is None else exp(k)[0]; F.cap(a+d,b+d,.036,col=ACO,metal=.75,emis=.06)
        k+=1
    for sx in(-1,1):
        for x,z in((1.22,-.42),(2.52,-.42),(2.52,.46)): poste(sx*x,z,4.75 if sx<0 else 3.75)
    for n,(sx,y) in NIV.items():
        q=g(k); d,rt=(V(0,0,0),np.eye(3)) if exp is None else exp(k)
        if q>.01: F.slab(V(sx*(1.87+(1-q)*2.2),y-.045,.02)+d,.74,.045,.50,rt,rc=.02,rb=.015,col=MAD,emis=.10,coat=.5); 
        k+=1
        q=g(k); d,_=(V(0,0,0),0) if exp is None else exp(k)
        if q>.01:
            for z in(-.42,.46): F.cap(V(sx*1.22,y-.10,z)+d,V(sx*(1.22+1.30*q),y-.10,z)+d,.026,col=ACO,metal=.75,emis=.06)
            F.cap(V(sx*1.22,y-.10,-.42)+d,V(sx*mix(1.22,2.52,q),mix(y-.10,y+.86,q),-.42)+d,.020,col=ACO,metal=.75,emis=.06)
        k+=1
    return k
# ---------- ferramentas ----------
def lapis(F,ponta,dir,L=1.05,r=.075,col=COR['texto']):
    p=np.asarray(ponta,float); d=unit(dir); F.cap(p,p+d*.05,.010,.018,col=(.02,.02,.03)); F.cap(p+d*.05,p+d*.20,.018,r*.95,col=(.80,.56,.33),emis=.15); F.cap(p+d*.22,p+d*(L-.16),r,col=col,emis=.28); F.cap(p+d*(L-.15),p+d*(L-.07),r*1.03,col=(.75,.78,.82),metal=.8); F.cap(p+d*(L-.06),p+d*L,r*.96,col=(.95,.35,.42),emis=.2)
def rolo(F,mao,centro,eixo,cor,r=.115,L=.40):
    m=np.asarray(mao,float); c=np.asarray(centro,float); e=unit(eixo); F.cap(c-e*L*.5,c+e*L*.5,r,col=cor,emis=.45); q=c+e*(L*.5+.13); F.cap(c+e*L*.5,q,.018,col=ACO,metal=.8); a=m+(q-m)*.45; F.cap(q,a,.018,col=ACO,metal=.8); F.cap(a,m-(q-m)*.25,.042,col=(.10,.13,.18),emis=.1)
def camera(F,c,R,flash=0.,k=1.):
    c=np.asarray(c,float); F.slab(c,.24*k,.17*k,.09*k,R,rc=.05*k,rb=.03*k,col=(.05,.06,.08),emis=.1); F.slab(c+R@V(-.08,.20,0)*k,.08*k,.04*k,.05*k,R,rc=.02,rb=.015,col=(.05,.06,.08)); F.slab(c+R@V(.10,.20,.02)*k,.07*k,.045*k,.05*k,R,rc=.02,rb=.015,col=(1,1,1),emis=.6+8*flash)
    F.slab(c+R@V(0,0,.12)*k,.125*k,.125*k,.06*k,R,rc=.125*k,rb=.02*k,col=(.5,.55,.6),metal=.8); F.slab(c+R@V(0,0,.175)*k,.092*k,.092*k,.02*k,R,rc=.092*k,rb=.015*k,col=(.01,.02,.05),coat=2.5)
    if flash>.01: F.glow(c+R@V(.10,.20,.12)*k,1.3*k,(3*flash,3*flash,3.3*flash))
def botao(F,c,ap=0.,k=1.,cor=COR['publicar'],R=None,emis=.35):
    """botaozao no chao; ap 0..1 apertado"""
    c=np.asarray(c,float); R0=Rx(-PI/2); F.slab(c+V(0,.13*k,0),.62*k,.62*k,.13*k,R0,rc=.62*k,rb=.05*k,col=(.50,.56,.64),metal=.7); h=(.30-.17*ap)*k; F.slab(c+V(0,.13*k+h,0),.47*k,.47*k,.15*k,R0,rc=.47*k,rb=.10*k,col=cor,emis=emis)
def anel(F,c,r,col,op=1.): F.quad(np.asarray(c,float)+V(0,.006,0),V(r,0,0),V(0,0,-r),'anel',mode=1,tint=col,op=op)
def oculos(F,A,sobe=0.):
    R=A['R']; z=A['size']; 
    for sg in(-1,1): F.slab(A['W']((sg*.135,.418+.30*sobe,.272-.02*sobe)),.098*z,.072*z,.018*z,R,rc=.045*z,rb=.014*z,col=(.012,.012,.02),coat=2.6)
    F.cap(A['W']((-.05,.435+.30*sobe,.285)),A['W']((.05,.435+.30*sobe,.285)),.014*z,col=(.02,.02,.03))
# ---------- baloes ----------
def balao(F,t,id,x,y,cor,alvo=None,pal=None,t0=None,t1=1e9,esc=1.,fundo=True,z=1.15,pad=(46,30),larg=None,gir=0.):
    """fala na tela: palavras surgem com a voz; alvo = px da boca de quem fala"""
    M=META['b_'+id]; ws=M['words']; n=len(ws); pal=pal if pal is not None else [t0+.10*i for i in range(n)]; t0=pal[0]-.06 if t0 is None else t0
    if t<t0 or t>t1+.16: return
    a=mola(t-t0,3.4,.52)*(1-seg(t,t1,t1+.14,i3)); 
    if a<=.01: return
    X0=min(w[1] for w in ws); X1=max(w[1]+w[3] for w in ws); Y0=min(w[2] for w in ws); Y1=max(w[2]+w[4] for w in ws); bw=(X1-X0+2*pad[0])*esc; bh=(Y1-Y0+2*pad[1])*esc; cx,cy=(X0+X1)/2,(Y0+Y1)/2; cr,sr=math.cos(gir),math.sin(gir); k=esc*a; pad=tuple(pad)
    P=lambda px,py:(x+((px-cx)*cr+(py-cy)*sr)*k,y+((py-cy)*cr-(px-cx)*sr)*k)
    if fundo:
        F.ui2(x,y,(bw+20)*a,(bh+20)*a,rot=gir,cor=cor,rad=(58*esc+10)*a,sombra=34*esc)
        if alvo is not None:
            dx,dy=alvo[0]-x,alvo[1]-y; vert=abs(dy)/bh>abs(dx)/bw*.92
            if vert: ex=cl(dx*.55,-bw*.30,bw*.30); ey=math.copysign(bh/2-4,dy)
            else: ey=cl(dy*.4,-bh*.20,bh*.20); ex=math.copysign(bw/2-4,dx)
            an=math.atan2(alvo[1]-(y+ey*a),alvo[0]-(x+ex*a)); rt=PI/2-an; h=92*esc*a; wq=84*esc*a; qx=x+ex*a+math.cos(an)*h*.36; qy=y+ey*a+math.sin(an)*h*.36
            F.ui2(qx+math.cos(an)*9,qy+math.sin(an)*9,wq+30*a,h+24*a,'rabo',rot=rt,cor=cor); 
        F.ui2(x,y,bw*a,bh*a,rot=gir,cor=(1,1,1),rad=58*esc*a)
        if alvo is not None: F.ui2(qx,qy,wq,h,'rabo',rot=rt,cor=(1,1,1))
    for i,(tx,wx,wy,ww,wh) in enumerate(ws):
        b=mola(t-pal[i],4.4,.50); hi=meta_hi(id,i)
        if fundo and b<.6 and t<pal[i]+.05: q=P(wx+ww/2,wy+wh/2); F.ui2(q[0],q[1],ww*k,wh*k,'b_'+id,rot=gir,op=.17,uv=(wx/M['w'],wy/M['h'],(wx+ww)/M['w'],(wy+wh)/M['h']))
        if b<=.01: continue
        q=P(wx+ww/2,wy+wh/2+(1-b)*16); pl=2 if hi else 8; F.ui2(q[0],q[1],(ww+2*pl)*k*b,wh*k*b,'b_'+id,rot=gir,uv=((wx-pl)/M['w'],wy/M['h'],(wx+ww+pl)/M['w'],(wy+wh)/M['h']))
FB=json.load(open(HERE+'/baloes.json'))
def meta_hi(id,i): return [w[0]=='*' for l in FB[id]['linhas'] for w in l][i]
def tag(F,t,n,x,y,t0,t1=1e9,esc=1.,rot=0.):
    a=mola(t-t0,3.2,.5)*(1-seg(t,t1,t1+.12,i3)); 
    if a<=.01: return
    M=META['t_'+n]; w=M['words'][0]; F.ui2(x,y,w[3]*esc*a,w[4]*esc*a,'t_'+n,rot=rot,uv=(w[1]/M['w'],w[2]/M['h'],(w[1]+w[3])/M['w'],(w[2]+w[4])/M['h']))
# ---------- estudio ----------
def studio(F,k=1.,fundo=1.):
    S=F.S; S['bgTop']=np.array((.0035,.009,.018))*fundo; S['bgBot']=np.array((.006,.017,.030))*fundo; S['envTop']=(.05,.08,.12); S['envBot']=(.01,.02,.03); S['floorOn']=1; S['floorCol']=(.003,.006,.010); S['floorRefl']=.72; S['floorRough']=.028; S['poolGain']=.10; S['fog']=.085; S['amb']=.18; S['keyCol']=np.array((.66,.68,.72))*k; S['fillCol']=np.array((.11,.19,.28))*k
    F.light((-5,6.5,6),(0,1.5,0),1.5,2.6,(4.2*k,4.4*k,4.8*k)); F.light((6.5,4,3.5),(0,1.5,0),.7,3.0,(1.0*k,2.2*k,2.8*k)); F.light((0,10,-1),(0,0,0),3.4,1.2,(1.6*k,2.0*k,2.4*k)); F.light((-7,2.5,-4),(0,1.5,0),.5,2.6,(.6*k,1.8*k,1.1*k)); F.light((6,2.5,-5),(0,1.5,0),.5,2.8,(1.4*k,1.8*k,2.6*k))
    F.blob(0,.1,.95,.60,(.009,.030,.048))
def confete(F,t,t0,c,n=70,v=5.2,seed=3,g=6.2,esp=1.,vida=2.4,ang=1.0):
    x=t-t0
    if x<0 or x>vida: return
    r=np.random.default_rng(seed); cs=list(COR.values())[:6]
    for i in range(n):
        a=r.uniform(0,TAU); el=r.uniform(.35,1.45); sp=v*r.uniform(.45,1.1); d=V(math.cos(a)*math.cos(el)*ang,math.sin(el),math.sin(a)*math.cos(el)*ang+.25); dr=(1-math.exp(-1.5*x))/1.5; p=np.asarray(c,float)+d*sp*dr+V(0,-g*.5*x*x*.55,0)
        if p[1]<.02: p[1]=.02
        w=r.uniform(3,9)*x+r.uniform(0,6); R=Ry(w*.7)@Rx(w)@Rz(i); s=r.uniform(.035,.07)*esp*(1-seg(x,vida-.4,vida,i2)); F.quad(p,R@V(s,0,0),R@V(0,s*.62,0),None,tint=cs[i%6]*1.15,rad=.25,coat=.8)
