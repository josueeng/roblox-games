"""O filme: Luz entra no prisma, sai uma equipe, e a equipe constroi um site. Uma funcao por cena."""
from anim import *
from optica import *
from tempo import *
# ---------- tempos das palavras ----------
VX={v['k']:v for v in VZ}; INI={k:t for k,_,t in FALA}
_map={'01a':('01_luz_ei',0,4),'01b':('01_luz_ei',4,8),'02a':('02_luz_equipe',0,1),'02b':('02_luz_equipe',1,5),'03':('03_bora',0,2),'04':('04_design',0,4),'05':('05_texto',0,4),'06':('06_fotos',0,5),'07':('07_codigo',0,5),'08':('08_zap',0,5),'09a':('09_publicar',0,1),'09b':('09_publicar',1,4),'10':('10_design_quanto',0,6),'12':('12_so',0,1),'13a':('13_luz_regiao',0,7)}
def pal(id):
    k,a,b=_map[id]
    if k in VX and VX[k].get('pal'): p=VX[k]['pal'][a:b]; return [INI[k]+x[0] for x in p]
    return [INI[k]+.10+.24*i for i in range(a,b)]
def pt(k,i,fim=False): # tempo absoluto da palavra i da fala k
    if k in VX and VX[k].get('pal'): return INI[k]+VX[k]['pal'][i][1 if fim else 0]
    return INI[k]+.10+.24*i
def fimfala(k): return INI[k]+(VX[k]['dur'] if k in VX else 1.8)
# ---------- pecas prontas ----------
def head(c,op=1.): b=LAY['head']; c.F.quad(c.p(b[0]+b[2]/2,b[1]+b[3]/2,.012),c.R@V(b[2]/390*WS/2*c.k,0,0),c.R@V(0,b[3]/844*HS/2*c.k,0),'p_head',op=op,coat=0,z=.6)
def titulo(c,a=1.,b=1.,z=.02):
    k=c.k; F=c.F
    if a>.004: F.quad(c.p(16+358*a/2,122+34,z),c.R@V(358*a/390*WS/2*k,0,0),c.R@V(0,66/844*HS/2*k,0),'p_h1',(0,1/128,a,67/128),coat=0,z=.7)
    if b>.004: F.quad(c.p(16+358*b/2,122+97,z),c.R@V(358*b/390*WS/2*k,0,0),c.R@V(0,61/844*HS/2*k,0),'p_h1',(0,67/128,b,1),coat=0,z=.7)
def placa(F,t,t0,x=0,y=3.5,z=.66,sai=1e9):
    u=t-t0
    if u<0: return
    q=mola(u,1.9,.34); yy=mix(9.,y,q)+ (seg(t,sai,sai+.32,i3)*6 if t>sai else 0); w=.16*osc(u-.10,1.7,.55); R=Rz(w)@Rx(.10*osc(u,1.3,.6)); piv=V(x,yy+3.,z)
    c=piv+R@V(0,-3.,0); F.slab(c,1.30,.415,.035,R,rc=.055,rb=.02,col=(1,.62,0),tex='placa_txt',gain=.95,emis=.1)
    for sg in(-1,1): F.cap(c+R@V(sg*1.05,.41,0),c+R@V(sg*1.05,5.5,0),.016,col=(.75,.78,.82),metal=.5)
def losango(F,p,g=1.,rot=0.,k=1.):
    if g<=.01: return
    p=np.asarray(p,float); F.cap(p,p+V(0,.55*k*g,0),.035*k,col=ACO,metal=.7); F.slab(p+V(0,1.0*k*g,.03),.42*k*g,.42*k*g,.03*k,Ry(.0)@Rz(PI/4+rot),rc=.09*k*g,rb=.02,col=(1,.62,0),tex='placa_los',gain=.95,emis=.1)
def impacto(F,t,t0,p,col,r=1.1,g=1.):
    u=t-t0
    if 0<=u<.5: a=1-u/.5; anel(F,p,.15+r*o3(u/.5),np.asarray(col)*2.2*g*a*a)
def brilhoTela(F,c,cor,g=2.2): luzTela(F,c,cor,g)
def poeira(F,t,t0,p,col,n=10,v=1.5,seed=1,s=.05,vida=.6):
    u=t-t0
    if u<0 or u>vida: return
    r=np.random.default_rng(seed); q=o3(u/vida)
    for i in range(n):
        a=r.uniform(0,TAU); e=r.uniform(.1,1.1); d=V(math.cos(a)*math.cos(e),math.sin(e),math.sin(a)*math.cos(e)); F.glow(np.asarray(p,float)+d*v*q*r.uniform(.4,1.),s*r.uniform(.6,1.5)*(1-u/vida),np.asarray(col)*2.4)

# ================= 1. GANCHO =================
def gancho(F,t):
    u=t; studio(F); k=seg(u,pt('01_luz_ei',4)-.16,pt('01_luz_ei',4)+.26,io3); d=.05*u
    sh=treme(t,-.01,.035)+treme(t,.24,.030); al=mix(V(0,1.74,2.9),V(-.60,1.74,1.2),k); F.cam2(al,mix(1.80,3.04,k)-d*(1-k)*2-.06*u*k,mix(-.05,-.10,k),mix(.0,.03,k),32,desl=sh)
    c=Cel(F); liga=seg(u,pt('01_luz_ei',4)+.02,pt('01_luz_ei',4)+.16,lin); pis=1. if liga>=1 else (0. if liga<=0 else (.35+.65*(int(liga*7)%2)))
    c.corpo('p_nada',gain=.10+.90*pis); luzTela(F,c,(.35,.55,.7),1.1*pis)
    # leque de luz discreto ao fundo: o prisma ja esta na historia
    F.fan((-3.4,6.2,-1.6),unit((1,-.92,0)),unit((.92,1,0)),-.30,.34,0,9,w=.10,gain=.95+.12*math.sin(u*2),soft=.45)
    px=mix(0,-1.16,k); py=mix(1.13,.40,k)+.05*math.sin(u*3.1); pz=mix(3.0,1.7,k); kn=lambda a:math.exp(-((u-a)/.055)**2); b=max(kn(0.0),kn(.25)); on=1-seg(u,.42,.62,io3)
    hr=mix(V(.50+.07*math.sin(u*15),.90+.03*math.sin(u*15),.30),mix(V(.40,.50,1.15),V(.17,.42,2.05),b),on); hr=mix(hr,V(.86,.66,.10),k); hl=mix(V(-.62,.24,.2),V(-.66,.62,.25),k); du=seg(u,1.95,2.3)
    A=ator(F,t,'luz',(px,py,pz),yaw=mix(0,.34,k),roll=mix(-.05,.07,k)+.03*math.sin(u*4),size=1.25,hl=hl,hr=hr,pitch=-.03*b,gaze=mix(V(0,.1),V(.9,.35),k*(1-du)),eyeScale=1.06,sq=.05*kn(.12)-.12*math.sin(PI*k)*(1 if k<1 else 0),smile=1.1,halo=.10)
    for a in(0.,.25): # ondas no vidro da tela, como quem bate na porta
        x=u-a
        if -.001<=x<.5: q=F.proj(A['hr']); F.ui2(q[0],q[1],160+760*o3(x/.5),160+760*o3(x/.5),'anel',op=.75*(1-x/.5)**2,cor=(.75,.93,1.),mode=1)
    p=F.proj(A['boca']); w=pal('01a'); balao(F,t,'01a',540,mix(410,400,k),COR['zap']*0+hexl('#0E8FB8'),alvo=(p[0],p[1]-190),pal=[-1]*4 if u<9 else w,t0=-1,t1=pt('01_luz_ei',4)-.10); balao(F,t,'01b',560,400,hexl('#0E8FB8'),alvo=(p[0]+20,p[1]-190),pal=pal('01b'))

# ================= 2. A EQUIPE =================
PRI=dict(ctr=V(.42,4.55,1.7),side=1.75)
def prismaNo(F,t,ctr,side,giro=0.):
    R=Ry(.42+giro)@Rx(.10)@Rz(math.radians(-38)); F.prism(ctr,R,side=side,length=side*.57,ior=(1.44,1.68),bevel=.045,cham=.05,absorb=(.05,.02,.015)); return R
def equipe(F,t):
    u=t-T('equipe'); studio(F); c=Cel(F); c.corpo('p_nada'); luzTela(F,c,(.35,.55,.7),1.1); w1=pt('02_luz_equipe',1)-T('equipe'); tj=CENA['equipe'][1]-T('equipe')-.40
    a=seg(u,0,.5,o3); b=seg(u,w1-.10,w1+.55,io3); al=mix(mix(V(-.60,1.74,1.2),V(-.92,1.42,1.6),a),V(-.40,2.62,1.4),b); F.cam2(al,mix(mix(2.88,2.36,a),3.92,b)-.08*u,mix(mix(-.10,.10,a),-.02,b),mix(.03,.0,b),32)
    F.fan((-3.4,6.2,-1.6),unit((1,-.92,0)),unit((.92,1,0)),-.30,.34,0,9,w=.10,gain=.9*(1-b),soft=.45)
    prismaNo(F,t,PRI['ctr']+V(0,.10*math.sin(t*2.1),0),PRI['side'],giro=.5*math.sin(t*.9)-.35*(1-b)); F.glow(PRI['ctr']-V(0,0,.9),2.3,(.07*b,.17*b,.23*b)); F.light((-2.5,7.,4.5),PRI['ctr'],.8,1.6,(7,7.4,8),mask=2); F.light((3.4,3.4,3.),PRI['ctr'],.35,1.5,(5,6,7),mask=2)
    j=u-tj; rel=seg(u,.05,.30)*(1-seg(u,w1-.12,w1+.10)); ag=seg(u,tj-.22,tj,o3) if j<0 else 0; hy=.42+.05*math.sin(t*3.1)
    hl=mix(V(-.66,.62,.25),V(-.46,.86,-.14),rel); hr=mix(V(.62,.40,.25),V(.46,.86,-.14),rel); ab=seg(u,w1,w1+.18,back); hl=mix(hl,V(-.86,.86,.2),ab); hr=mix(hr,V(.86,.92,.2),ab)
    if j<0: A=ator(F,t,'luz',(-1.16,hy-.12*ag,1.7),yaw=mix(.30,.05,rel),roll=-.06*rel,size=1.25,hl=hl,hr=hr,eye=(mix(1,.42,rel),)*2 if rel>.05 else None,gaze=mix(V(0,0),V(.35,1.1),seg(u,w1+.12,w1+.34)),pitch=-.14*seg(u,w1+.12,w1+.34),sq=-.34*ag,smile=1.15,halo=.10); p=F.proj(A['boca']); al=(p[0],p[1]-170)
    else: # vira luz e sobe
        q=j/.40; pos=V(-1.16-1.2*q-.6*q*q,hy+.5+11*q*q+3.2*q,1.7-1.2*q); s=1-seg(q,.0,.45,i2); al=None
        if s>.03: ator(F,t,'luz',pos-V(0,.5,0),size=1.25*max(s,.2),yaw=.05,roll=.25*q,sq=.55*min(1,q*4),emis=.42+3*q,mouth=.9,hl=(-.35,1.05,.1),hr=(.35,1.05,.1),smile=1.2,gaze=(0,1))
        F.glow(pos,1.7,(2.2,2.5,2.8)); F.glow(pos,.55,(8,8.4,9)); F.beam(V(-1.16,hy+.6,1.7),pos,sigma=.05*(1-q*.6),col=(1,1,1),gain=2.6*(1-q*.5),halo=.12,haloS=.16,fa=1.5); poeira(F,t,T('equipe')+tj,V(-1.16,.5,1.7),(1,1,1.1),16,1.7,5)
    balao(F,t,'02a',470,430,hexl('#0E8FB8'),alvo=al,pal=pal('02a'),t1=pt('02_luz_equipe',1)-.08,esc=1.); balao(F,t,'02b',600,905,hexl('#0E8FB8'),alvo=al,pal=pal('02b'),esc=1.0,t1=T('prisma')-.10)

# ================= 3. O PRISMA =================
LAMB={'design':.03,'texto':.19,'fotos':.345,'zap':.50,'codigo':.70,'publicar':.95}
def prisma(F,t):
    u=t-T('prisma'); studio(F,.95); F.S['floorRefl']=.8; ctr=V(-.18,2.72,0); q=seg(u,.75,1.45,io3); F.cam2(mix(V(-.02,1.95,0),V(.55,1.35,.4),q),mix(3.55,3.75,seg(u,0,.9)),mix(-.10,.12,seg(u,0,1.6,ss)),.0,36,desl=treme(t,T('prisma')+.07,.05))
    R=prismaNo(F,t,ctr,1.75,giro=.10*u); ct=caminho(ctr,R,1.75,(1.44,1.68),20,off=.05); v=seg(u,-.03,.07,lin); ap=1-seg(u,1.0,1.5,io3); far=ct['E']-ct['d']*7
    F.beam(far,far+(ct['E']-far)*v,sigma=.026*(.35+.65*ap),gain=4.6*ap+.02,halo=.13*ap,haloS=.11)
    ab=seg(u,.07,.38,o3)
    if ab>0: leque(F,ct,ctr,R,r1=6.5*ab+.05,w=.055,gain=2.3*ap+.05,gi=1.0); F.glow(ct['E'],.42,np.array((3,3.1,3.3))*ap*.8); F.glow(ct['E'],1.3,np.array((3,3.1,3.3))*1.5*cai(u-.07,.07))
    for i,n in enumerate(ORD):
        l=LAMB[n]; io=1.44+.24*l; j=int(round(l*8)); _,pe,_,de,_=ct['raios'][j]; t0=.16+.055*i; x=u-t0
        if x<0: continue
        col=spec(l)*np.array(1.); r=.15+5.2*(1-math.exp(-1.9*x)); alvo=F.unproj([185,545,900,200,550,895][i],[1090,1000,1090,1440,1460,1430][i]+(-18*math.sin(t*5+i)),3.7+.25*(i%3)); m=seg(x,.18,.80,io3); P=mix(pe+de*r,alvo,m); s=mix(.10,.55,seg(x,0,.42,o3)); cai_=seg(u,1.42+.02*i,1.80+.02*i,i2); P=P-F.cu*cai_*3.6
        roll=(1-seg(x,0,1.0,o3))*(-7 if i%2 else 7)+.10*math.sin(t*4+i); sp=math.sin(x*16+i)
        F.beam(pe,P,sigma=.030*(1-.7*m),col=COR[n]*1.5+.05,gain=2.0*(1-m)*(1-cai_),halo=.10,haloS=.07,fa=.2)
        F.glow(P,.9*s+.15,COR[n]*(1.3*(1-m)+.22)); ator(F,t,n,P,size=s*1.05,yaw=.25*math.sin(t*3+i),roll=roll,hat=0,hl=(-.42,.92+.07*sp,.16),hr=(.42,.92-.07*sp,.16),mouth=.75,smile=1.2,sq=.06*sp,pivot='c',emis=.30,pool=.2)
    if u<.55: pass

# ================= camera continua da obra =================
EST={'pouso':(V(0,2.22,.6),4.85,0.,.03),'design':(V(.14,1.20,1.5),3.02,.0,.02),'texto':(V(-.84,3.36,.1),3.06,.16,.03),'fotos':(V(.80,2.34,.1),3.08,-.18,.03),'codigo':(V(-1.02,1.42,.1),2.86,.20,.03),'zap':(V(.98,1.14,.4),2.98,-.16,.03)}
def camObra(F,t,desl=(0,0,0)):
    seq=['design','texto','fotos','codigo','zap']; n=seq[0]
    for s in seq:
        if t>=T(s)-.09: n=s
    i=seq.index(n); a,b=(EST[seq[i-1]] if i else EST['pouso']),EST[n]; q=seg(t,T(n)-.09,T(n)+.23,io5); u=t-T(n); dr=.045*max(u,0)
    F.cam2(mix(a[0],b[0],q),mix(a[1],b[1],q)*(1-dr)+.9*math.sin(PI*q)*(1 if i else 0),mix(a[2],b[2],q)*(1-.10*u*q),mix(a[3],b[3],q),30,roll=.05*math.sin(PI*q)*(1 if i%2 else -1),desl=desl)
# marcos da obra
def M(k): return {'pinta':T('design')+1.62,'chute':pt('04_design',3)+.05,'escreve':T('texto')+.14,'foto':T('fotos')+.58,'cards':pt('07_codigo',2)+.06,'cta':T('zap')+.40,'toast':pt('08_zap',1),'press':pt('09_publicar',1)+.0}[k]
def telaObra(F,c,t):
    """estado do site em construcao"""
    p=seg(t,M('pinta'),M('pinta')+.42,io3); 
    if p<1: c.corpo('p_wire'); 
    if p>0:
        y=844*(1-p)
        if p>=1: c.corpo('p_bg')
        else: c.tela('p_bg',(0,y,390,844),z=.008); F.quad(c.p(195,y,.03),c.R@V(WS/2,0,0),c.R@V(0,.09,0),'glow',mode=1,tint=COR['design']*4)
    luzTela(F,c,mix(V(.8,.9,1),V(1,.82,.62),p),2.0)
    b=mola(t-T('texto')+.02,3.2,.5); e=M('escreve'); la,lb,lh=seg(t,e,e+.62,lin),seg(t,e+.70,e+1.05,lin),seg(t,T('texto')+.02,T('texto')+.14)
    if lh>0: c.tela('p_bg2',(8,62,382,114),z=.006,op=lh)
    if la>0: c.tela('p_bg2',(8,118,mix(8,382,la),180),z=.006)
    if lb>0: c.tela('p_bg2',(8,180,mix(8,382,lb),250),z=.006)
    if b>0: c.peca('bar',sc=b); head(c,lh)
    titulo(c,la,lb)
    f=M('foto'); 
    if t>f: q=mola(t-f,3.6,.42); c.peca('photo',z=.35*(1-q),sc=.55+.45*q)
    for i in range(3):
        x=t-M('cards')-.065*i
        if x>0: q=mola(x,4.2,.42); c.peca('c%d'%(i+1),z=.55*(1-q),sc=.3+.7*q)
    x=t-M('cta')
    if x>0: q=mola(x,3.8,.40); pu=.035*math.sin(t*TAU*1.6)*seg(x,.4,.8); c.peca('cta',z=.30*(1-q),sc=(1+.10*(1-q)+pu),col=COR['zap'],emis=.25)
def pBor(t,i): return salto(t,pt('03_bora',0)+.02+.018*(i%3),.44,.62)

# ================= 4. POUSO =================
def pouso(F,t):
    u=t-T('pouso'); studio(F); td=[.05+.052*i for i in range(6)]; sh=sum((treme(t,T('pouso')+x,.028,.08) for x in td),V(0,0,0))+treme(t,T('pouso')+.62,.05); d=EST['design']; z=seg(t,T('design')-.09,T('design')+.23,io5); e=EST['pouso']
    if z<=0: F.cam2(e[0]+V(0,-.12*(1-seg(u,0,1.2)),0),e[1]+.35*(1-seg(u,0,1.3)),0.,mix(.07,.03,seg(u,0,1.3)),30,desl=sh)
    else: camObra(F,t)
    c=Cel(F); fl=u>.60 and not .635<u<.70; c.corpo('p_wire' if fl else 'p_nada'); luzTela(F,c,(.8,.9,1) if fl else (.35,.55,.7),2.0 if fl else 1.1)
    andaime(F,lambda k:seg(u,.26+.014*k,.62+.014*k,lambda x:back(x,1.3))); placa(F,t,T('pouso')+.42,sai=T('design')-.22); losango(F,(-1.95,0,2.55),mola(u-.55,2.8,.42),.12*osc(u-.6,2.2,.3),.95)
    for i,n in enumerate(ORD):
        x=u-td[i]; X=-1.62+.72*i+(.30 if i==0 else 0)*0; Z=1.45+.28*(i%2); h=max(0,-x)*24; sq=.35*min(1,max(0,-x)*12) if x<0 else -.36*cai(x,.075)*math.cos(TAU*3*x); y2,s2=pBor(t,i); th=.30; hx=x-th; hat=.03 if x<0 else (cl(1+hx*5.2,.03,1) if hx<0 else 1-.12*abs(math.sin(hx*22))*cai(hx,.09))
        up=seg(t,pt('03_bora',0)-.06,pt('03_bora',0)+.10)*(1-seg(t,pt('03_bora',1)+.35,pt('03_bora',1)+.60)); s=math.sin(t*20+i)
        ator(F,t,n,(X,h+y2,Z),size=.98,yaw=-.07*(i-2.5),sq=sq+s2,hat=hat,hl=mix(V(-.60,.22,.18),V(-.55,.98+.05*s,.12),up),hr=mix(V(.60,.22,.18),V(.55,1.0-.05*s,.12),up),smile=1.1,happy=1 if up>.5 and i in(2,4) else 0,mouth=.8 if x<.05 else None); impacto(F,t,T('pouso')+td[i],(X,0,Z),COR[n]); 
        if x>0: poeira(F,t,T('pouso')+td[i],(X,.08,Z+.2),COR[n],5,.9,i+3,.05,.45)
    balao(F,t,'03',540,345,(1,1,1),pal=pal('03'),fundo=False,esc=1.0,t1=T('design')-.30)

# ================= 5. OBRA (design, texto, fotos, codigo, zap) =================
def feio(F,t):
    """o site feio tenta entrar pulando e leva um chega pra la"""
    u=t-T('design'); k=M('chute')-T('design'); d1=.02; 
    if u<k:
        x=0; p=[]; h=0; ps=[(d1,.30,2.75,1.75),(d1+.30,.30,1.75,.98)]; X=2.75; sq=0
        for t0,d,a,b in ps:
            q=cl((u-t0)/d); X=mix(a,b,q) if u>=t0 else X; h+=4*.42*q*(1-q)
        w=.10*math.sin(u*TAU*2.4)*(1 if u>.62 else 1.6); rec=seg(u,k-.45,k-.1); R=Ry(-.42)@Rz(-.06+w*.7); F.slab((X+.05*rec,.78+h,1.45),.555,.74,.045,R,rc=.03,rb=.02,col=(.65,.02,.6),tex='feio',gain=.95)
        for sg in(-1,1): F.cap(V(X+sg*.26,.10+h,1.45),V(X+sg*.26,.0+h*.7+.03,1.52),.05,.07,col=(.65,.02,.6),emis=.2)
    else:
        q=u-k; 
        if q<.9: P=V(.98+5.5*q,.78+4.2*q-4.4*q*q,1.45+1.6*q); R=Ry(-.42+3*q)@Rz(-11*q); F.slab(P,.555,.74,.045,R,rc=.03,rb=.02,col=(.65,.02,.6),tex='feio',gain=.95)
        poeira(F,t,M('chute'),(.70,.85,1.75),(1,.85,.2),16,1.9,9,.07,.5); 
        if q<.16: F.glow((.62,.80,1.9),1.1*(1-q/.16)+.2,(5,4.2,2.2))
def aDesign(F,t):
    u=t-T('design'); k=M('chute')-T('design'); g=seg(u,k-.16,k,i3)*(1-seg(u,k+.06,k+.30)); vi=seg(u,k+.18,k+.42,io3); par=seg(u,.10,.26)*(1-seg(u,k-.18,k-.10)); fora=t>T('texto')+.35
    pos=V(-.66,0,1.62) if not fora else V(-.35,0,1.0); y,s=salto(t,T('design')+k+.16,.26,.18); roda=TAU*vi; pin=seg(u,1.52,1.62)
    hr=mix(mix(V(.62,.22,.25),V(.74,.60,.42),par),V(1.06,.62,.30),g); hr=mix(hr,V(.55,.62+.55*seg(t,M('pinta'),M('pinta')+.42,io3),.35),pin); hl=mix(V(-.60,.24,.2),V(-.52,.30,.30),par)
    A=ator(F,t,'design',pos+V(.16*g,y,0),yaw=.34+.30*g+roda,size=1.2,roll=-.12*g+.05*par,sq=s-.10*seg(u,k-.26,k-.14)*(1-seg(u,k-.14,k-.02))+.10*g,hr=hr,hl=hl,smile=1.0,hatTilt=(.10,0)); oculos(F,A)
    if pin>.01 and t<M('pinta')+.62: q=seg(t,M('pinta'),M('pinta')+.42,io3); q2=seg(t,M('pinta')+.40,M('pinta')+.60,i2); rolo(F,A['hr'],(-.02,.15+4.0*q+2.6*q2,.40),(1,0,0),COR['design'],r=.15,L=1.7)
    return A
def aTexto(F,t):
    e=M('escreve'); a=seg(t,e,e+.62,lin); b=seg(t,e+.70,e+1.05,lin); esc=e-.05<t<e+1.12; fim=seg(t,e+1.05,e+1.20,back); c=Cel(F); fal=T('texto')-.4<t<T('texto',4.6); x=16+262*a*1.0 if b<=0 else 16+158*b; y=(122+44 if b<=0 else 122+104)+9*math.sin(t*46)*(1 if esc else 0); esc0=c.p(x,y,.05) if t>T('texto')-.1 else V(-1.15,3.6,.8)
    y0,s=salto(t,e+1.06,.30,.16); P=V(-1.76,NIV['texto'][1]+y0,.14); hr=mix(V(.46,.46,.52),V(.72,.56,.30),fim); hl=mix(V(.10,.30,.62),V(-.60,.30,.22),fim)
    yw=.62-.42*fim; anc=V(-1.0,4.06,.88); dl=unit(anc-esc0); mao=esc0+dl*min(1.12,np.linalg.norm(anc-esc0)); RL=Ry(yw); lo=lambda p:RL.T@(p-P)/1.15
    if fim<1: hr=mix(lo(mao),V(.72,.56,.30),fim); hl=mix(V(-.56,.30,.30),V(-.60,.30,.22),fim)
    A=ator(F,t,'texto',P,yaw=yw,size=1.15,hl=hl,hr=hr,sq=s,smile=1.15,gaze=mix(V(.7,.1),V(0,0),max(fim,.0)),eye=(1,.06) if fim>.6 and t<e+1.55 else None,roll=.03*math.sin(t*23)*(1 if esc else 0),hatTilt=(-.08,0)); 
    if t<T('fotos',5):
        xf=t-(e+1.10)
        if xf<0: lapis(F,esc0,dl,L=1.45)
        elif xf<.6: g_=11*xf; C=mix(V(-1.25,3.45,.75),V(-1.05,3.6,.9),0)+V(.35*xf,7.6*xf-4.*xf*xf,.6*xf); d_=V(math.cos(.6+g_),math.sin(.6+g_),.1); lapis(F,C-d_*.72,d_,L=1.45)
    return A
def aFotos(F,t):
    tf=T('fotos')+.10; fl=cai(t-tf,.05) if t>tf else 0; P=V(1.78,NIV['fotos'][1],.14); gu=seg(t,T('fotos')+.46,T('fotos')+.62,back); z=T('zap')-.3; fx=sum(cai(t-(z+a),.05) for a in(.55,.95,1.30) if t>z+a) if t>z else 0; ant=t<T('fotos')+.5 or t>z+.2
    hl=mix(V(-.44,.62,.52),V(-.24,.16,.46),gu if not t>z+.2 else 0); hr=mix(V(.20,.62,.56),V(.26,.16,.46),gu if not t>z+.2 else 0); w=.03*math.sin(t*TAU*2.3)*gu
    A=ator(F,t,'fotos',P,yaw=-.60+.30*gu,size=1.15,hl=hl,hr=hr,happy=1 if gu>.5 and t<z+.2 else 0,roll=w,sq=.05*math.sin(t*TAU*2.3)*gu,smile=1.25,hatTilt=(.06,0)); cp=A['WH']((-.14,.64,.50)) if ant else mix(A['WH']((-.14,.64,.50)),A['WH']((.62,.95,.0)),gu); camera(F,cp,A['R'],min(1,fl+fx),k=.95)
    return A
def pizza(F,t):
    a,b=T('fotos')+.12,M('foto'); 
    if a<t<b+.05: q=cl((t-a)/(b-a)); c=Cel(F); L=LAY['photo']; fim=c.p(L[0]+L[2]/2,L[1]+L[3]/2,.10); ini=V(1.45,2.62,.95); P=mix(ini,fim,ss(q))+V(-.10,.55*math.sin(PI*q),1.1*math.sin(PI*q)); r=mix(.10,.60,o3(min(1,q*1.8))); R=Rx(-.55*(1-q)*1.6)@Ry(.5*(1-q))@Rz(-15*q); F.slab(P-R@V(0,0,.03),r*.97,r*.97,.035,R,rc=r*.97,rb=.03,col=(.72,.42,.16),emis=.12); F.quad(P+R@V(0,0,.012),R@V(r,0,0),R@V(0,r,0),'pizza',coat=0); F.glow(P,1.3*r+.3,(.55,.28,.08))
    impacto2=t-b
    if 0<impacto2<.35: c=Cel(F); L=LAY['photo']; F.quad(c.p(L[0]+L[2]/2,L[1]+L[3]/2,.16),c.R@V(1.1+.9*o3(impacto2/.35),0,0),c.R@V(0,.9+.7*o3(impacto2/.35),0),'glow',mode=1,tint=np.array((3,1.7,.5))*(1-impacto2/.35)**2)
def aCodigo(F,t):
    u=t-T('codigo'); k=M('cards')-T('codigo'); dig=1-seg(u,k-.18,k-.06); s=math.sin(t*TAU*8.5); sn=seg(u,k-.10,k,o3)*(1-seg(u,k+.35,k+.6)); P=V(-1.78,NIV['codigo'][1],.14); y,sq=salto(t,T('codigo')+k-.02,.30,.20)
    hl=mix(V(-.18,.20,.66),V(-.56,.34,.35),1-dig)+V(0,.05*max(s,0)*dig,0); hr=mix(V(.22,.20,.66),V(.70,.98,.25),1-dig)+V(0,.05*max(-s,0)*dig,0); pc=.10<u-k<.42
    A=ator(F,t,'codigo',P+V(0,y,0),yaw=.55-.35*sn,size=1.15,hl=hl,hr=hr,sq=sq+.02*s*dig,gaze=mix(V(.6,-.3),V(0,0),1-dig),eye=(1,.05) if pc else None,smile=1.15,roll=.05*sn,hatTilt=(.05,0)); R=A['R']@Rx(-1.0); kb=A['WH']((.02,.10,.66)); F.slab(kb,.36,.15,.025,R,rc=.04,rb=.015,col=(.08,.10,.14),emis=.1)
    for i in range(10): a=max(0,math.sin(t*41+i*2.4))*dig; F.slab(kb+R@V(-.27+.135*(i%5),.055-.10*(i//5),.030),.052,.036,.012,R,rc=.012,rb=.008,col=mix(V(.22,.26,.32),COR['codigo']*1.6,a),emis=.25+.9*a,coat=.4)
    if -.05<u<k+.1: # simbolos voando para a tela
        for i in range(7):
            x=(u*1.9+i/7)%1.; q=mix(kb+V(.05,.25,.1),V(.15-.8*(i%3)*.4,1.35+.25*(i%2),.35),ss(x))+V(0,.45*math.sin(PI*x),.35*math.sin(PI*x)); F.quad(q,F.cr*.12,F.cu*.085,'cod',mode=1,tint=COR['codigo']*3+.25,op=math.sin(PI*x)*seg(u,0,.12)*(1-seg(u,k-.05,k+.1)))
    x=t-M('cards')
    if 0<x<.35: c=Cel(F); yy=844*(1-x/.35); F.quad(c.p(195,yy,.14),c.R@V(WS/2,0,0),c.R@V(0,.55,0),'glow',mode=1,tint=np.array((.6,1.5,3.6))*(1-x/.35)); F.glow(A['hr'],.7*(1-x/.35)+.1,(1.5,3,6))
    return A
def aZap(F,t):
    k=M('cta'); u=t-k; seg_=t<k; c=Cel(F); L=LAY['cta']; alvo=c.p(L[0]+L[2]/2,L[1]+L[3]/2,.08); g=seg(t,k-.16,k,i3); y,sq=salto(t,k-.30,.34,.34); d=seg(t,k+.25,k+.45); s=math.sin(t*TAU*2.3); P=V(mix(2.55,1.56,seg(t,T('zap')-1.2,T('zap')-.5,io3)),y,1.22)
    hl=mix(V(-.44,1.10,.12),V(-.95,.55,.45),g); hr=mix(V(.44,1.10,.12),V(-.10,.60,.62),g); hl=mix(hl,V(-.62,.55+.22*s,.2),d); hr=mix(hr,V(.62,.55-.22*s,.2),d)
    A=ator(F,t,'zap',P,yaw=-.42+.12*g,size=1.2,hl=hl,hr=hr,sq=sq+.05*abs(s)*d,roll=.10*s*d-.14*g*(1-d),smile=1.2,happy=1 if t>M('toast')+.12 and t<M('toast')+.8 else 0,hatTilt=(0,0))
    if seg_ and t>T('zap')-.6: q=seg(t,k-.17,k,i2); C=mix(A['WH']((0,1.24,.12)),alvo,q); w=mix(.62,1.,q); F.slab(C,WS*L[2]/390/2*.92*w,HS*L[3]/844/2*w,.05,Rz(.05*math.sin(t*9)*(1-q))@Ry(-.3*(1-q)),rc=HS*L[3]/844/2*w,rb=.03,col=COR['zap'],tex='p_cta',emis=.25,gain=.95)
    if 0<u<.45: F.quad(alvo+V(0,0,.1),V(1.0+1.1*o3(u/.45),0,0),V(0,.35+.75*o3(u/.45),0),'glow',mode=1,tint=np.array((.4,3,1.1))*(1-u/.45)**2); 
    poeira(F,t,k,alvo+V(0,0,.15),COR['zap'],14,1.5,4,.06,.5)
    return A
def toast(F,t,t0,t1=1e9,y=640):
    x=t-t0
    if x<0: return
    q=mola(x,3.,.48); a=q*(1-seg(t,t1,t1+.14,i3)); F.ui2(540,y+190*(1-q),760*a,190*a,'toast',sombra=0)
def obra(F,t):
    n=cena(t)[0]; studio(F); sh=treme(t,M('chute'),.05)+treme(t,M('foto'),.03)+treme(t,M('cards'),.03)+treme(t,M('cta'),.045); camObra(F,t,sh); c=Cel(F); telaObra(F,c,t); andaime(F)
    A={}
    if t<T('texto')+.4: feio(F,t); A['design']=aDesign(F,t)
    A['texto']=aTexto(F,t); A['fotos']=aFotos(F,t); A['codigo']=aCodigo(F,t); A['zap']=aZap(F,t); pizza(F,t)
    P=lambda k,dy=-120:(lambda p:(p[0],p[1]+dy))(F.proj(A[k]['boca'])); ex=T('texto')-.10
    if 'design' in A: balao(F,t,'04',610,420,COR['design'],alvo=P('design',-250),pal=pal('04'),t1=ex); tag(F,t,'design',255,F.proj(A['design']['pos'])[1]+70,T('design')+.05,ex)
    balao(F,t,'05',640,415,COR['texto'],alvo=P('texto',-210),pal=pal('05'),t1=T('fotos')-.10); tag(F,t,'texto',250,F.proj(A['texto']['pos'])[1]+110,T('texto')+.06,T('fotos')-.10)
    balao(F,t,'06',440,415,COR['fotos'],alvo=P('fotos',-230),pal=pal('06'),t1=T('codigo')-.10); tag(F,t,'fotos',840,F.proj(A['fotos']['pos'])[1]+110,T('fotos')+.06,T('codigo')-.10)
    balao(F,t,'07',600,415,COR['codigo'],alvo=P('codigo',-230),pal=pal('07'),t1=T('zap')-.10); tag(F,t,'codigo',250,F.proj(A['codigo']['pos'])[1]+110,T('codigo')+.06,T('zap')-.10)
    balao(F,t,'08',440,385,COR['zap'],alvo=P('zap',-250),pal=pal('08'),t1=T('noar')-.08); tag(F,t,'zap',800,F.proj(A['zap']['pos'])[1]+75,T('zap')+.06,T('noar')-.08)
    if t>M('toast')-.02: toast(F,t,M('toast')+.02,T('noar')-.08,y=735)

# ================= 6. NO AR =================
def noar(F,t):
    u=t-T('noar'); k=M('press')-T('noar'); x=u-k; studio(F,mix(1,.62,seg(u,0,k-.1))+(.38+.35*cai(x,.25) if x>0 else 0)); z=seg(u,k-.02,k+.55,o3); F.cam2(mix(V(0,1.55,1.6),V(0,2.30,.6),z),mix(3.05-.35*seg(u,0,k,ss),5.0,z),.10*(1-z)-.05*u,mix(.06,.03,z),30,desl=treme(t,M('press'),.11,.18))
    c=Cel(F); c.corpo('p_full' if x>0 else 'p_full'); luzTela(F,c,(1,.82,.62),2.0+3*cai(x,.3)*(x>0)); r=np.random.default_rng(5); RR=[(unit(V(r.uniform(-1,1),r.uniform(.1,1.2),r.uniform(-.2,1))),r.uniform(4,9),r.uniform(-6,6)) for _ in range(40)]
    if x<0: andaime(F)
    elif x<.9: andaime(F,exp=lambda i:(V(RR[i][0][0]*RR[i][1]*x*1.6,RR[i][0][1]*RR[i][1]*x*1.2-5*x*x,RR[i][0][2]*RR[i][1]*x),Rz(RR[i][2]*x*2)@Rx(RR[i][2]*x)))
    ap=seg(u,k-.02,k+.03,lin)*(1-.35*seg(x,.12,.4)) if x>-.05 else 0; botao(F,(0,0,2.45),ap,1.15,emis=.35+2.2*cai(x,.3)*(x>0)); F.quad((0,.17,3.18),V(.50,0,0),V(0,.125,0),'publicar',coat=0)
    if u<k: yy=mix(.35,1.55,o3(cl(u/(k*.72)))) if u<k*.78 else mix(1.55,.62,i3(cl((u-k*.78)/(k*.22)))); s=.10 if u<k*.7 else .28; pz=dict(hl=(-.62,.95,.1),hr=(.62,.95,.1),mouth=None,eyeScale=1.1)
    else: hop,sq=salto(t,M('press')+.20,.42,.75); hop2,sq2=salto(t,M('press')+.74,.42,.6); yy=.36+hop+hop2; s=-.38*cai(x,.08)+sq+sq2; g=math.sin(t*18); pz=dict(hl=(-.60,.95+.1*g,.1),hr=(.60,.95-.1*g,.1),smile=1.25,eyeScale=1.08)
    P=ator(F,t,'publicar',(0,yy+.10,2.45),size=1.12,sq=s,yaw=.0+.05*math.sin(t*7),**pz)
    for i,(n,X,Z) in enumerate((('design',-1.55,1.7),('texto',-.88,1.0),('fotos',.88,1.0),('codigo',1.45,1.75),('zap',-2.1,.9))):
        n2={'zap':'zap'}.get(n,n); X=X if n!='zap' else 2.05; Z=Z if n!='zap' else 1.0; h,q=salto(t,M('press')+.10+.06*i,.44,.7+.1*(i%2)); h2,q2=salto(t,M('press')+.66+.05*i,.44,.6); up=seg(x,.0,.15); g=math.sin(t*17+i); B=ator(F,t,n,(X,h+h2,Z),size=1.0,yaw=-.22*X,sq=q+q2,hl=mix(V(-.30,.30,.45),V(-.58,.95+.08*g,.1),up),hr=mix(V(.30,.30,.45),V(.58,.95-.08*g,.1),up),gaze=mix(V(-.5*X,.7),V(0,0),up),smile=1.2,mouth=.7*up if up>0 else .15,mRound=.6,happy=1 if up>.5 and i%2 else 0,eyeScale=1.1)
        if n=='design': oculos(F,B)
    if x>0:
        impacto(F,t,M('press'),(0,0,2.45),COR['publicar'],5.,2.2); impacto(F,t,M('press')+.08,(0,0,2.45),(1,1,1),4.,1.4); confete(F,t,M('press')+.02,(0,.8,2.3),95,7.4,3,6.,1.15); F.glow((0,.9,2.4),3.8,np.array((2.2,1.4,3.4))*cai(x,.12))
        q=mola(x-.10,2.1,.38)
        if x>.10: R=Rz(.10*osc(x-.2,1.6,.5)); C=V(0,mix(8.2,5.06,q),.75); on=1. if x>.52 or int(x*32)%2 else .25; F.slab(C,1.52,.40,.05,R,rc=.14,rb=.03,col=(.16,.02,.05),emis=.2); F.quad(C+R@V(0,0,.056),R@V(1.40,0,0),R@V(0,.342,0),'noar',tint=np.array((4.2,.55,.75))*on,coat=0); F.glow(C+V(0,.1,-.45),2.3,np.array((1.25,.11,.19))*on); F.glow(C+V(0,0,.45),1.75,np.array((1.1,.10,.17))*on*.30); [F.cap(C+R@V(sg*1.2,.39,0),C+R@V(sg*1.2,4,0),.014,col=ACO,metal=.6) for sg in(-1,1)]
    p=F.proj(P['boca']); balao(F,t,'09a',815,455,COR['publicar'],alvo=(p[0]+150,p[1]-110),pal=pal('09a'),t1=M('press')-.10)

# ================= 7. MONTAGEM =================
NEG=[('loja','design'),('oficina','codigo'),('salao','publicar'),('pousada','texto'),('pet','zap')]
def fila(F,t,y0=0.,quem=None,mao=1.,z=2.05,lar=.74,size=.95,pul=True,**k):
    A={}
    for i,n in enumerate(ORD):
        b=(t/B); h=0;sq=0
        if pul: ph=(b+.0*i)%1; h=.30*4*ph*(1-ph)*(1 if (int(b)+i)%2 else .35); sq=.10*(1-2*abs(ph-.5))-.10*math.exp(-(ph/.10)**2)-.10*math.exp(-((1-ph)/.10)**2)
        g=math.sin(t*TAU/B/2+i*PI); A[n]=ator(F,t,n,(-1.85+lar*i,y0+h,z+.25*(i%2)),size=size,yaw=-.06*(i-2.5),sq=sq,hl=mix(V(-.60,.24,.18),V(-.56,.85+.15*g,.12),mao),hr=mix(V(.60,.24,.18),V(.56,.85-.15*g,.12),mao),smile=1.2,**k)
    return A
def montagem(F,t):
    u=t-T('montagem'); studio(F); b=u/B; i=min(4,int(b)); f=b-i; g=seg(f,-.02,.46,o3) if i or f>0 else 1; ang=TAU*g; ant='p_full' if i==0 else 'm_'+NEG[i-1][0]; at='m_'+NEG[i][0]; tx=at if g>.25 else ant; lz=[(1,.72,.5),(.35,.5,.8),(1,.62,.7),(.8,.85,.5),(.5,1,.95)][i]
    F.cam2(V(0,2.25,.6),4.35-.10*u,-.10+.10*u,.03,30,desl=treme(t,T('montagem',i),.02,.07)); c=Cel(F,c=(0,2.42+.05*math.sin(u*5),0),R=Ry(ang-.0),k=1.); c.corpo(tx); luzTela(F,c,lz,2.2); F.blob(0,.12,.75,.55,np.array(lz)*.035)
    fila(F,t); confete(F,t,T('montagem')-.9,(0,2.5,1.6),60,6.5,8,5.,1.1,vida=2.6)
    k=T('montagem',i); 
    if 0<t-k<.34: F.quad(V(0,2.4,-.3),V(2.2+1.2*(t-k),0,0),V(0,3.2,0),'glow',mode=1,tint=np.array(lz)*.9*(1-(t-k)/.34))
    balao(F,t,'n_'+NEG[i][0],540,308,(1,1,1),pal=[k-.03 if i else -1,k-.03 if i else -1,k],fundo=False,t0=k-.03,t1=(k+B-.06 if i<4 else T('quanto')-.12))

# ================= 8. POR QUANTO? =================
def quanto(F,t):
    u=t-T('quanto'); studio(F,.9); q=seg(u,0,.30,o3); F.cam2(mix(V(0,1.8,1.6),V(.06,.98,2.5),q),mix(4.0,2.05,q)-.12*u,mix(0,.06,q),.02,30); c=Cel(F); c.corpo('m_pet'); luzTela(F,c,(.5,1,.95),1.5)
    for i,n in enumerate(o for o in ORD if o!='design'): ator(F,t,n,([-1.55,-.95,1.0,1.62,.45][i],0,[.9,.35,.45,.95,.05][i]),size=1.0,yaw=-.15*([-1.55,-.95,1.0,1.62,.45][i]),gaze=(.3*(-1 if [-1.55,-.95,1.0,1.62,.45][i]>0 else 1),-.2),smile=.6)
    h,s=salto(t,T('quanto')-.05,.26,.35); w=pt('10_design_quanto',4); d=seg(t,w-.12,w+.08,back); sb=seg(u,.10,.28,back)
    A=ator(F,t,'design',(0,h,2.5),size=1.32,yaw=.10-.16*d,roll=.10*d,sq=s,hr=mix(V(.60,.24,.2),V(.24,.10,.44),d),hl=(-.58,.26,.24),eye=(1,mix(1,.46,sb)),gaze=mix(V(0,.1),V(.15,.25),d),smile=mix(.9,-.2,sb),mW=.85,hatTilt=(.12,0)); oculos(F,A,sobe=.52*sb); p=F.proj(A['boca']); balao(F,t,'10',540,430,COR['design'],alvo=(p[0],p[1]-330),pal=pal('10'),t1=T('preco')-.06)

# ================= 9. TREZENTOS =================
def preco300(F,t,t0,x=540,y=560,w=1010,z=6.,grande=1.):
    u=t-t0
    if u<0: return
    d=1-seg(u,0,.34,o5); s=1+1.6*(1-seg(u,0,.20,o3)); h=w*460/1200; F.bill(x,y,w*s,h*s,'r300',z=z,dispx=(760*d+16*math.sin(t*2.1)+10,-160*d-7,900*d+110),gain=1.55+2.2*cai(u-.18,.12)*(u>.18),nl=32)
def preco(F,t):
    u=t-T('preco'); studio(F,.62,.6); F.S['amb']=.16; F.cam2(V(0,1.55,2.4),2.75-.14*u,-.05+.05*u,.0,32,desl=treme(t,T('preco')+.10,.05)); F.light((0,6,5),(0,.6,2.4),.9,.9,(6,5.4,4.6),mask=1); q=seg(u,-.02,.24,o3); A=ator(F,t,'texto',(mix(-2.6,0,q),0,2.4),size=1.62,yaw=.30*(1-q)+.08,roll=-.16*(1-q)-.05,eye=(.52,.52),smile=1.25,gaze=(0,0),hl=(-.58,.30,.25),hr=mix(V(.6,.24,.2),V(.50,.74,.42),seg(u,.25,.45,back)),hatTilt=(-.14,0),pitch=-.04)
    preco300(F,t,T('preco')+.06,540,560,1010,5.4); F.blob(0,.42,.8,.30,(.05,.045,.03))

# ================= 10. SO?! =================
def so(F,t):
    u=t-T('so'); studio(F,1.05); F.cam2(V(0,1.72,1.8),4.1-.75*seg(u,0,.16,o3)-.12*u,0,.02,30,desl=treme(t,T('so')+.02,.07,.2)); q=seg(u,0,.10,o3); k=[(-1.18,.55,2.5,1.0),(-.42,0,2.9,1.05),(.44,0,2.9,1.05),(1.22,.50,2.5,1.0),(-.62,1.02,1.9,1.0),(.62,1.05,1.9,1.0)]
    for i,n in enumerate(ORD):
        X,Y,Z,s=k[i]; ho=1-.62*math.sin(PI*cl((u-.02-.012*i)/.62))**.7 if 0<u-.02-.012*i<.62 else 1; A=ator(F,t,n,(X,Y+.10*abs(math.sin(u*9+i))*cai(u,.4),Z),size=s*1.05,yaw=-.10*X,sq=.22*q*cai(u,.35)+.05,eyeScale=1.0+.34*q,mouth=.95*q,mRound=1.,smile=-.5,hat=ho,hl=(-.52,.34,.42),hr=(.52,.34,.42),gaze=(0,.15),vivo=.3)
    preco300(F,t,T('preco')+.06,540,330,700,7.); balao(F,t,'12',540,610,(1,1,1),pal=[pt('12_so',0)-.02],esc=1.)

# ================= 11. REGIAO =================
MP=json.load(open(HERE+'/tex/mapa.json')); ES=4.3/MP['W']; RS=next(k for k,v in MP['mun'].items() if v['n']=='Rio do Sul'); CR=MP['mun'][RS]['c']
def mp(x,y,h=0.): return V((x-CR[0])*ES,h,(y-CR[1])*ES)
_d={k:math.hypot(v['c'][0]-CR[0],v['c'][1]-CR[1]) for k,v in MP['mun'].items()}; _o=sorted(MP['mun'],key=lambda k:_d[k])
ROT={'Ituporanga':(0,18),'Ibirama':(74,-34),'Taió':(-6,-8),'Pouso Redondo':(-22,26),'Rio do Campo':(-10,-6),'Santa Terezinha':(40,-6)}
def regiao(F,t):
    import unicodedata
    u=t-T('regiao'); studio(F,.8,.8); F.S['floorRefl']=.10; F.S['fog']=.05; F.S['poolGain']=.05; q=seg(u,0,1.3,o3); z=seg(u,1.8,3.9,ss); W,H=MP['W'],MP['H']; ctr=mp(W/2,H/2); n=5
    F.cam2(mix(V(-.05,.15,.05),ctr+V(.0,.0,.40),q),mix(2.7,5.30,q)-.22*z,mix(-.40,.0,q)+.10*z,mix(.70,1.02,q),30)
    for j in range(n): F.quad(ctr+V(0,.012+.022*j,0),V(W*ES/2,0,0),V(0,0,-H*ES/2),'mapa_sil' if j<n-1 else 'mapa',tint=(.022,.09,.12) if j<n-1 else (1.25,1.3,1.35),coat=0 if j<n-1 else .25,z=j*.01)
    tr=pt('13_luz_regiao',2)+.02; tg=pt('13_luz_regiao',5); top=.012+.022*(n-1); some=1-seg(t,T('final')-.16,T('final')-.04,i3)
    for i,k in enumerate(_o):
        m=MP['mun'][k]; t0=tr if i==0 else tg-.06+.030*i; x=t-t0
        if x<0: continue
        e=mola(x,3.,.45); up=(.14 if i==0 else .055+.02*(i%3))*e; bx=m['box']; cx,cy=(bx[0]+bx[2])/2,(bx[1]+bx[3])/2; col=np.array((.80,.86,.95)) if i==0 else spec(((i*.137)%1.))*.40+.08; fl=1+1.8*cai(x,.16)
        for j in range(5): h=top+up*(j+1)/5; F.quad(mp(cx,cy,h),V((bx[2]-bx[0])*ES/2,0,0),V(0,0,-(bx[3]-bx[1])*ES/2),'mun_'+k,tint=col*(fl*.92 if j==4 else .26),coat=.2 if j==4 else 0,z=20+j*.01+i*.05)
        c=mp(*m['c'],top+up+.02); F.quad(c+V(0,.05,0),F.cr*(.26 if i else .42),F.cu*(.26 if i else .42),'glow',mode=1,tint=col*(.75*fl+.2),z=30)
        if 0<i<20:
            a=mp(*CR,top+.2); d=seg(x,-.02,.20,o3); P=[mix(a,c,s)+V(0,(.18+.24*_d[k]*ES)*4*s*(1-s),0) for s in np.linspace(0,d,7)]; [F.beam(P[s],P[s+1],sigma=.010,col=col*1.6+.12,gain=1.9*(1-seg(x,.35,.95)),halo=.06,haloS=.03) for s in range(6)] if x<.95 else None
    for i,(nm,of) in enumerate(ROT.items()):
        k=next(a for a in MP['mun'] if MP['mun'][a]['n']==nm); a=mola(t-(tg+.16+.09*i),3.4,.5)*some
        if a<=.01: continue
        id_='c_'+''.join(ch for ch in unicodedata.normalize('NFD',nm) if ch.isalpha() and ord(ch)<128).lower(); M_=META[id_]; w=M_['words'][0]; p=F.proj(mp(*MP['mun'][k]['c'],top+.10)); F.ui2(p[0]+of[0],p[1]+of[1],w[3]*a,w[4]*a,id_,uv=(w[1]/M_['w'],w[2]/M_['h'],(w[1]+w[3])/M_['w'],(w[2]+w[4])/M_['h']))
    # Luz desce em arco-iris e pousa em Rio do Sul
    x=t-tr; P0=mp(*CR,top+.15)
    if x<0: a=cl(1+x/.62); de=V(1.25,2.5,-.6); pos=mix(de,P0,a*a); sq=.30*a; F.glow(pos+V(0,.3,0),.8,(1.,1.1,1.3)); [F.beam(pos+V(.03*(j-2.5),.30,0),pos+V(.03*(j-2.5),.3,0)+unit(de-P0+V(.05,.4,0))*2.2,sigma=.028,col=COR[ORD[j]]*1.5+.03,gain=1.7,halo=.05,fb=1.6) for j in range(6)]
    else: pos=P0+V(0,salto(t,tg-.05,.34,.24)[0]+salto(t,tg+1.2,.34,.24)[0],0); sq=-.36*cai(x,.08)*math.cos(TAU*3*x); impacto(F,t,tr,mp(*CR,top+.17),(1,1,1.1),1.5,1.0)
    g=math.sin(t*11); ab=seg(x,.35,.55,back) if x>0 else 0; ator(F,t,'luz',pos,size=.74,sq=sq,yaw=.1*math.sin(t*2),pitch=-.45,emis=.34,hl=mix(V(-.6,.3,.2),V(-.70,.80+.05*g,.2),ab),hr=mix(V(.6,.3,.2),V(.70,.80-.05*g,.2),ab),smile=1.2)
    balao(F,t,'13a',540,345,(1,1,1),pal=pal('13a'),fundo=False,t1=T('final')-.14)
    tp=pt('13_luz_regiao',7); a=mola(t-tp,3.,.5)*some
    if a>.01: F.ui2(540,1338,640*a,107*a,'apenas')
    b=mola(t-pt('13_luz_regiao',9),3.2,.42)*some
    if b>.01: F.ui2(540,1506,690*b,264*b,'r300cor')

# ================= 12. CARTAO FINAL =================
def final(F,t):
    u=t-T('final'); S=F.S; studio(F,1.); S['bgTop']=(1.05,1.07,1.09); S['bgBot']=(.92,.95,.97); S['envTop']=(.9,.95,1.); S['envBot']=(.6,.65,.7); S['floorCol']=(.80,.84,.87); S['floorRefl']=.35; S['poolGain']=.10; S['fog']=.05; S['amb']=.42; S['shadow']=.5; F.bl.clear(); F.cam2(V(0,2.74,1.2),4.45-.10*max(u,0)/4.8,0,.02,30)
    td=[.10,.16,.22,.28,.34,.40]
    for i,n in enumerate(ORD):
        x=u-td[i]; X=[-1.80,-1.22,-.70,.70,1.22,1.80][i]; Z=[1.9,1.45,2.15,2.15,1.45,1.9][i]; h=max(0,-x)*16; sq=.3*min(1,max(0,-x)*10) if x<0 else -.34*cai(x,.075)*math.cos(TAU*3*x); y2,s2=salto(t,T('final')+2.40+.05*i,.36,.24); y3,s3=salto(t,T('final')+3.90+.04*i,.34,.20) if u<4.8 else salto(t,T('final',13)-.02+.03*i,.40,.30); g=math.sin(t*9+i*1.3); up=seg(u,2.35+.05*i,2.5+.05*i)*(1-seg(u,3.2,3.5)) if u<4.8 else seg(u,13*B-.14+.03*i,13*B+.02+.03*i); A=ator(F,t,n,(X,h+y2+y3,Z),size=.88,yaw=-.10*X,sq=sq+s2+s3,smile=1.2,hl=mix(V(-.60,.22,.18),V(-.56,.92+.08*g,.12),up),hr=mix(V(.60,.22,.18),V(.56,.92-.08*g,.12),up),gaze=(0,.5*(1-up)),pool=.6,emis=.26,hatCol=(.60,.70,.80))
        if n=='design': oculos(F,A)
    y,s=salto(t,T('final')+2.38,.38,.27); g=math.sin(t*12); x=u-.05; ator(F,t,'luz',(0,max(0,-x)*16+y+salto(t,T('final')+3.88 if u<4.8 else T('final',13)-.03,.36 if u<4.8 else .42,.24 if u<4.8 else .34)[0],2.55),size=1.0,sq=s-(.34*cai(x,.075)*math.cos(TAU*3*x) if x>0 else 0),hr=(.66,.86+.07*g,.2),hl=(-.60,.24,.2),smile=1.2,irid=1,emis=.30,halo=0)
    cq=seg(u,.35,1.0,ss)*(1-seg(u,1.72,2.05,ss))
    if cq>.01: F.ui2(540+50*(u-1.1),985,1500,560,'arco',rot=-.30,op=cq,mode=2)
    e=lambda a,f=3.,z=.55:mola(u-a,f,z); a=e(.10); F.ui2(540,388,452*(.8+.2*a),282*(.8+.2*a),'logo',op=seg(u,.08,.26),mode=2)
    w1,w2=(VX['14a_luz']['pal'][0][0]+.30,VX['14a_luz']['pal'][3][0]+.30) if '14a_luz' in VX else (.45,1.35)
    for id_,y,a in(('f_slogan1',612,w1-.06),('f_slogan2',722,w2-.06)): q=e(a); F.ui2(540,y+40*(1-q),1000,130,id_,op=seg(u,a,a+.12)) if u>a else None
    q=e(1.90); 
    if u>1.90: F.ui2(540,846,590*q,76*q,'f_por'); q2=e(1.98,3.2,.42); F.ui2(540,1000,700*q2,268*q2,'r300cor'); q3=e(2.10); F.ui2(540,1160,760*q3,81*q3,'f_reg')
    x=u-3.05
    if 0<x<.62: F.ui2(110+860*io3(x/.62),1000,250,330,'glow',mode=1,cor=(1,1,1),op=.85*math.sin(PI*x/.62))
    x=u-4.80
    a=2.32; q=e(a,3.,.66); 
    if u>a: pu=1+.022*math.sin((u-a)*TAU/B/2)*seg(u,a+.6,a+1.); F.ui2(540,1302,880*q*pu,150*q*pu,rad=75*q*pu,cor=hexl('#12B455'),sombra=-30); F.ui2(540,1302,900*q*pu*.94,150*q*pu*.94,'f_zap')
    if 0<x<.62: F.ui2(130+820*io3(x/.62),1302,190,150,'glow',mode=1,cor=(1,1,1),op=.70*math.sin(PI*x/.62)) # brilho passa no botao

CENAS=dict(gancho=gancho,equipe=equipe,prisma=prisma,pouso=pouso,design=obra,texto=obra,fotos=obra,codigo=obra,zap=obra,noar=noar,montagem=montagem,quanto=quanto,preco=preco,so=so,regiao=regiao,final=final)
def build(F,t):
    n,_=cena(t); F.nome=n; CENAS[n](F,t)
def flash(t):
    """clarao em sRGB nos cortes de luz"""
    f=0.
    for t0,a,d in((T('prisma')+.07,.50,.06),(T('fotos')+.10,.40,.05),(M('press'),.60,.09),(T('final'),1.0,.13)): 
        if t>=t0-1e-6: f=max(f,a*math.exp(-(t-t0)/d))
    f=max(f,seg(t,T('final')-.20,T('final'),i3) if t<T('final') else 0); return f if f>.004 else 0.
def palpebra(img,t):
    k=pt('07_codigo',2)+.02; x=t-k
    if not -.10<x<.14: return img
    o=1-(ss(cl((x+.10)/.09)) if x<0 else 1-ss(cl((x-.02)/.11))); H,W=img.shape[:2]; yy,xx=np.mgrid[0:H,0:W].astype('f4'); cx=(xx/W-.5)*2; cv=1-.32*cx*cx; ab=(o*1.25)*cv*H*.5; d=(np.abs(yy-H*.47)-ab)/(W*.012); m=np.clip(.5-d,0,1)[...,None]; return (img*m+np.array((.010,.022,.040),'f4')*(1-m)).astype('f4')
def quadro(i,W=1080,H=1920,K=16,spp=2,shutter=.5,threads=4):
    t=i/FPS; n,_=cena(t); hdr=render(build,t,W,H,K=K,spp=spp,shutter=shutter,fps=FPS,threads=threads,seed=i*131+7); cl_=n=='final'
    img=post(hdr,t,bloom=.35 if cl_ else 1.,vig=.0 if cl_ else .35,grain=.006 if cl_ else .011,white=flash(t+.25/FPS),ui=render.ui)
    return palpebra(img,t+.25/FPS)
if __name__=='__main__':
    import sys,time
    # prancha: film.py inicio fim n saida [larg]
    a,b,n,o=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; W=int(sys.argv[5]) if len(sys.argv)>5 else 270; H=W*16//9; ims=[]; tt=time.time()
    for t in np.linspace(a,b,n): im=cv2.cvtColor(to8(quadro(int(round(t*FPS)),W,H,K=4,spp=4)),cv2.COLOR_RGB2BGR); cv2.putText(im,'%.2f'%t,(6,H-8),0,.45,(255,255,255),1,cv2.LINE_AA); ims.append(im)
    c=min(n,8); 
    while len(ims)%c: ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(o,np.vstack([np.hstack(ims[i:i+c]) for i in range(0,len(ims),c)])); print('%.1fs'%(time.time()-tt))
