# plano F: o mesmo site no celular da cliente (tomada nitida) e o toque da outra mao dela, recortada de outra tomada da mesma sessao
import cv2,numpy as np,json,os
D=os.path.dirname(os.path.abspath(__file__))+'/../cliente/'; W,H,FPS=1080,1920,24; z=np.load(D+'tela.npz'); Q=z['Q']; TR=z['H']; K0=int(z['k0']); _c={}
T=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/tempo.json'))
io=lambda x:np.where(np.clip(x,0,1)<.5,4*np.clip(x,0,1)**3,1-(-2*np.clip(x,0,1)+2)**3/2); o3=lambda x:1-(1-np.clip(x,0,1))**3; s5=lambda x:(lambda x:x**3*(x*(6*x-15)+10))(np.clip(x,0,1)); o5=lambda x:1-(1-np.clip(x,0,1))**5
PAG=np.array([[0,0],[390,0],[390,693],[0,693]],'f4'); HP=cv2.getPerspectiveTransform(PAG,Q.astype('f4')); PAD=420
def lin(i): return (i.astype('f4')/255)**2.2
def placa():
    if 'p' not in _c:
        k=2 if os.path.exists(D+'ref_sr.npy') else 1
        if k==2: i=np.load(D+'ref_sr.npy').astype('f4')/255
        else: i=cv2.imread(D+'a/0080.jpg')[...,::-1].astype('f4')/255
        # verde da tela que sobra na borda vira cinza
        h=i.shape[0]; lo=i[:6].mean(0); ext=[]                       # fundo desfocado continua para cima
        for d in range(PAD*k,0,-1): ext.append(cv2.GaussianBlur(lo[None],(0,0),(3+.30*d/k)*k,borderType=cv2.BORDER_REPLICATE)[0] if d%(6*k)==0 or not ext else ext[-1])
        e=cv2.GaussianBlur(np.stack(ext),(0,0),4*k,borderType=cv2.BORDER_REPLICATE); b=i[-1:-1-PAD*k//3:-1]; b=cv2.GaussianBlur(b,(0,0),5*k)
        a=np.concatenate([e,i,b],0); f=np.clip(np.arange(8*k)/(8*k),0,1)[:,None,None]; a[PAD*k:PAD*k+8*k]=a[PAD*k:PAD*k+8*k]*f+e[-1:]*(1-f)
        _c['p']=np.clip(a,0,1)**2.2; _c['pk']=k
    return _c['p'],_c['pk']
def cam(t):                                                          # referencia -> tela: chega andando do plano anterior e assenta
    k=float(o5((t-T['mao'])/.55)); u=(t-T['mao'])/(T['sorriso']-T['mao']); s=1.60*(1.07-.07*k)*(1+.022*u); th=np.radians(24+4.5*(1-k)); c,sn=np.cos(th),np.sin(th); p=np.array([1053.,502.])
    q=np.array([565-8*(1-k),1125+210*(1-k)]); A=s*np.array([[c,sn],[-sn,c]]); return np.vstack([np.hstack([A,(q-A@p)[:,None]]),[0,0,1.]])
def track(t):
    x=np.clip(8+(t-T['mao'])*29.97*.55,0,len(TR)-1.001); a=int(x); M=TR[a]*(1-(x-a))+TR[a+1]*(x-a); return np.vstack([M,[0,0,1]])
ALVO=(HP@np.array([212,560,1.])); ALVO=ALVO[:2]/ALVO[2]; TOQ=np.array([1046.,703.])      # ponto do botao e ponta do dedo no quadro 148
def mao(k):
    if ('m',k) not in _c:
        i=lin(cv2.imread(D+f'b/{k:04d}.jpg')[...,::-1]); m=np.zeros((1080,1920),'f4'); m[56:,600:1624]=cv2.imread(D+f'm_{k:04d}.png',0)/255.
        b=(m>.32).astype('u1'); b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(23,23))); n,l,s,_=cv2.connectedComponentsWithStats(b); b=np.isin(l,[j for j in range(1,n) if s[j,4]>6000]).astype('u1')
        f=1-b; n,l,s,_=cv2.connectedComponentsWithStats(f); b|=np.isin(l,[j for j in range(1,n) if s[j,4]<2500]).astype('u1')
        a=cv2.GaussianBlur(cv2.erode(b,cv2.getStructuringElement(2,(5,5))).astype('f4'),(0,0),1.7)
        g=np.minimum(i[...,1],i[...,0]*.62+i[...,2]*.30); i=np.dstack([i[...,0],g,i[...,2]])                      # tira o verde refletido na pele
        c=cv2.erode(b,cv2.getStructuringElement(2,(13,13))).astype('f4')[...,None]; w=cv2.GaussianBlur(c,(0,0),6); ce=cv2.GaussianBlur(i*c,(0,0),6)/np.maximum(w[...,None] if w.ndim==2 else w,1e-3)
        e=np.clip((a[...,None]-c),0,1); i=i*(1-e)+ce*e                                                          # a cor da borda vem de dentro do dedo
        r=80; i=np.concatenate([i,i[-2:-2-r:-1]],0); a=np.concatenate([a,a[-2:-2-r:-1]],0); _c['m',k]=(i*a[...,None],a)
        for q in [q for q in _c if isinstance(q,tuple) and abs(q[1]-k)>3]: _c.pop(q)
    return _c['m',k]
def gesto(t):                                                        # quadro do recorte e deslocamento (px da referencia)
    d=t-T['toque']
    if d<0: k=148+round(d*24); y=330*(1-float(o3((d+.62)/.54))); x=-34*(1-float(o3((d+.62)/.5)))
    else: k=148-round(24*max(0,d-.12)); y=250*float(io((d-.12)/.62)); x=10*float(io((d-.12)/.6))
    return np.clip(k,134,148),x,y+ -3.2*float(np.exp(-(d/.05)**2))
def plano(t,pag,sub=None,dt=.5/FPS):
    """t: segundos; pag: pagina linear RGB 780x1718. devolve linear RGB"""
    pl,k=placa(); a=cam(t)@track(t); b=cam(t+dt)@track(t+dt); c=np.array([[600,100,1],[1450,250,1],[1000,1000,1.]]).T; pr=lambda M:(M@c)[:2]
    kg,xg,yg=gesto(t); _,xh,yh=gesto(t+dt); N=sub or int(np.clip(np.ceil(np.hypot(*(pr(a)-pr(b))).max()/2.2)+1,1,40)); Nm=sub or int(np.clip(np.ceil(np.hypot(xh-xg,yh-yg)*1.6/4)+1,1,20)); N=max(N,Nm if t>T['toque']-.62 else 1)
    pp=[pag[:1386]]; 
    x=np.zeros((H,W,3),'f4'); tl=x.copy(); ma=np.zeros((H,W),'f4'); hc=x.copy(); ha=ma.copy(); so=ma.copy(); P0=np.array([[1/k,0,0],[0,1/k,-PAD],[0,0,1.]])
    on=T['toque']-.64<t<T['sorriso']; f0=int(kg); w=kg-f0
    if on: h0=mao(f0); h1=mao(min(f0+1,148)); hp,hh=(h0[0]*(1-w)+h1[0]*w,h0[1]*(1-w)+h1[1]*w) if w>.02 else h0
    msk=np.ones((1386,780),'f4')
    for j in range(N):
        u=j/max(N-1,1) if N>1 else 0.; tt=t+dt*u; M=cam(tt)@track(tt); x+=cv2.warpPerspective(pl,M@P0,(W,H),flags=cv2.INTER_AREA if k>1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        G=M@HP@np.diag([.5,.5,1.]); tl+=cv2.warpPerspective(pp[0],G,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        e=M@np.array([*((Q-Q.mean(0))*1.0032+Q.mean(0)).T,[1]*4]); pg=np.zeros((H,W),'u1'); cv2.fillConvexPoly(pg,((e[:2]/e[2]).T*16).round().astype('i4'),255,cv2.LINE_AA,4); ma+=pg/255.
        if on:
            dx,dy=ALVO-TOQ+[xg+(xh-xg)*u,yg+(yh-yg)*u]; O=M@np.array([[1,0,dx],[0,1,dy],[0,0,1.]]); hc+=cv2.warpPerspective(hp,O,(W,H),flags=cv2.INTER_LINEAR); ha+=cv2.warpPerspective(hh,O,(W,H),flags=cv2.INTER_LINEAR); O2=M@np.array([[1,0,dx+13],[0,1,dy+9],[0,0,1.]]); so+=cv2.warpPerspective(hh,O2,(W,H),flags=cv2.INTER_LINEAR)
    x,tl,ma,hc,ha,so=[q/N for q in (x,tl,ma,hc,ha,so)]; ma=ma[...,None]; ha=np.clip(ha,0,1)[...,None]
    y=np.linspace(0,1,H)[:,None,None]; rf=.030+.035*np.clip(1-np.abs((np.arange(W)[None,:,None]/W-.25)+(y-.45)*.55)/.22,0,1)**2     # reflexo discreto do ceu no vidro
    r=x*(1-ma)+(tl*np.array([.965,.975,.99],'f4')+rf)*ma; so=cv2.GaussianBlur(so,(0,0),15)[...,None]; r=r*(1-.42*so*(1-ha)); return r*(1-ha)+hc*1.0
if __name__=='__main__':
    import sys; pg=lin(cv2.imread(D+'../filme/tst/pg/0320.jpg')[...,::-1]); R=[]
    for t in [float(q) for q in sys.argv[2:]]:
        r=plano(t,pg); R.append(cv2.resize((np.clip(r,0,1)**(1/2.2)*255).astype('u1')[...,::-1],(405,720),interpolation=cv2.INTER_AREA))
    cv2.imwrite(sys.argv[1],np.hstack(R),[1,91])
