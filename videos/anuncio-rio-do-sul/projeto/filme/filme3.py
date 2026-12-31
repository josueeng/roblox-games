# montagem da versao 3: uma historia so, 672 quadros.   filme3.py q t1 t2 ... -> prova/     filme3.py r q0 q1 saida.mp4
import os,sys,json,subprocess,cv2,numpy as np
cv2.setNumThreads(1); D=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path[:0]=[D,D+'../mesa',D+'../pedido']
import compoe as mesa, geo as g, exr, viva, plano_f
T=json.load(open(D+'tempo.json')); FPS,W,H=24,1080,1920; N=int(round(T['fim']*FPS)); CAM=os.environ.get('CAM',D+'cam/'); LUM=np.array([.2126,.7152,.0722],'f4'); INI=json.load(open(D+'../mesa/inicio.json'))
YY=np.arange(H,dtype='f4')[:,None]; XX=np.arange(W,dtype='f4')[None]
P=lambda t,a,d:min(1.,max(0.,(t-a)/d)); io=lambda x:4*x**3 if x<.5 else 1-(-2*x+2)**3/2; o3=lambda x:1-(1-x)**3
def ss(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def lin(i): return ((i[...,::-1].astype('f4')/255)**2.2).astype('f4')
def le(f):
    i=cv2.imread(f)
    if i is None: raise SystemExit('falta '+f)
    return lin(i)
def cor(x,ev=0.,wb=(1,1,1),sat=1.04,con=.16):                         # exposicao, balanco, ombro suave, contraste, sombras frias e luzes quentes
    x=x*(np.array(wb,'f4')*2**ev); x=x*(1+x*.10)/(1+x*.24); v=np.clip(np.maximum(x,0)**(1/2.2),0,1); v=v+con*(v*v*(3-2*v)-v); l=(v@LUM)[...,None]; v=l+(v-l)*sat; s,h=(1-l)**3,l*l
    v=v+s*np.array([-.010,.002,.014],'f4')+h*np.array([.010,.003,-.012],'f4'); return np.clip(v,0,1)**2.2
def recorte(i,esc,x0,y0,nit=.35):                                      # recorte ampliado, com nitidez de volta
    v=np.maximum(i,0)**(1/2.2); r=cv2.warpAffine(v,np.array([[esc,0,-x0*esc],[0,esc,-y0*esc]],'f4'),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    r=r+(r-cv2.GaussianBlur(r,(0,0),2.0))*nit; return np.clip(r,0,1)**2.2
VIN=1-.20*ss((np.hypot((XX-540)/760,(YY-900)/1240)-.55)/.75)[...,None]; VME=1-.34*ss((np.hypot((XX-560)/760,(YY-1010)/1240)-.45)/.8)[...,None]
BAIXO=(1-.66*ss((YY-1010)/430.))[...,None]                             # base escura atras da legenda
# ---------------------------------------------------------------- planos
def pA(n,t):
    k=n; u=t/T['foto']; e=1.7778*(1.0+.045*u); return cor(recorte(le(D+f'cache/a/{k:03d}.jpg'),e,150-(W/e-W/1.7778)*.5,(1080-H/e)*.55),.55,(1.02,1,.97),1.05,.18)
def pB(n,t):
    k=73+n-36; return cor(recorte(le(D+f'../clique/q/{k:04d}.jpg'),1920/1080.,INI['x0'][str(k)] if isinstance(INI['x0'],dict) else INI['x0'][k-70],0),.60,(1.03,1,.96),1.02,.16)
def pagina(n): return le(CAM+f'pg/{n:04d}.jpg')
_e={}
def desrevela(y,exp=1.45,con=.34,sat=1.10):
    if 'lut' not in _e: v=np.linspace(0,1,4096,dtype='f4'); _e['lut']=(v+con*(v*v*(3-2*v)-v),v)
    v=np.clip(y,0,.985)**(1/2.2); l=(v@LUM)[...,None]; v=np.clip(l+(v-l)/sat,0,.993); v=np.interp(v,*_e['lut']).astype('f4'); return -np.log(1-np.minimum(v**2.2,.975))/exp
def pMesa(n,t):
    p0=pagina(n); w=float(ss((t-5.42)/.45)); pg=(p0*1.5*(1-w) if w<1 else 0)+(desrevela(p0*.86)/.92*w if w>0 else 0); cl=float(ss((t-5.9)/2.2)); amb=.36+.40*cl; kw=dict(amb=amb,sol=3.2-.9*cl,vid=1-.72*float(ss((t-5.6)/.7)),vidro=.62+.30*w)
    if n<=162: x=mesa.cena(n,pg,**kw)
    else:
        e=g.est(t,T)
        if 'r' not in _e: r=exr.le(D+'../mesa/q3/0162.npz'); _e['r']=r if r.shape[0]==H else cv2.resize(r,(W,H),interpolation=cv2.INTER_CUBIC)
        A=g.Hz(g.Mt(e),g.FA)@np.linalg.inv(g.Hz(g.Mt(1.),g.FA)); x=mesa.cena(n,pg,e=e,tresd=cv2.warpPerspective(_e['r'],A,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),**kw)
    x=mesa.revela(x,halo=.5-.40*w)*(VME*(1-.45*w)+.45*w)
    if T['fala2a']-.05<t<T['faz']: x=letreiro(x,n,t)
    return x
def gira(v,t):                                                         # sai girando no mesmo sentido em que o plano da cliente chega
    k=P(t,T['mao']-.21,.21)
    if k<=0 or t>=T['mao']: return v
    def A(k): a=np.radians(-2.9*k**3); s=1-.040*k**3; c,sn=np.cos(a)*s,np.sin(a)*s; return np.array([[c,-sn,540-c*540+sn*960],[sn,c,960-sn*540-c*960-134*k**3]],'f4')
    m=16; v=v.astype('f4'); return sum(cv2.warpAffine(v,A(k+j/(m-1)*.5/FPS/.21),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101) for j in range(m))/m
def letreiro(x,n,t):                                                   # texto preso na mesa: segue a camera
    f=CAM+f'tb/{n:04d}.png'; i=cv2.imread(f,-1)
    if i is None: raise SystemExit('falta '+f)
    i=i.astype('f4')/255; e0=g.anda(4.75,T); B=np.linalg.inv(g.Hz(g.Mt(e0))); a,b=g.anda(t,T),g.anda(t+.5/FPS,T); q=np.array([[84,262,1],[700,262,1],[84,500,1],[700,500,1.]]).T; pr=lambda e:(lambda v:v[:2]/v[2])(g.Hz(g.Mt(e))@B@q); m=int(np.clip(np.ceil(np.hypot(*(pr(a)-pr(b))).max()/2.4)+1,1,40)); ac=np.zeros((H,W,4),'f4')
    for j in range(m): ac+=cv2.warpPerspective(i,g.Hz(g.Mt(a+(b-a)*j/max(m-1,1)))@B,(W,H),flags=cv2.INTER_CUBIC if m==1 else cv2.INTER_LINEAR)
    ac=np.clip(ac/m,0,1); v=np.clip(x,0,1)**(1/2.2); return (v*(1-ac[...,3:])+ac[...,2::-1])**2.2
def pF(n,t):
    x=plano_f.plano(t,pagina(n)); x=cor(x,-.12,(1.0,1,1.0),1.04,.14); return x*(1-.10*ss((420-YY)/420.))[...,None]*0+x
def pG(n,t):
    k=n-int(T['sorriso']*FPS); u=k/60.; e=1.7778*(1.0+.03*u); x0=125+34*u; x=cor(recorte(le(D+f'cache/g/{k:03d}.jpg'),e,x0,(1080-H/e)*.4,.30),-.05,(1,1,1),1.02,.14); return x*(1-.55*ss((YY-1060)/330.))[...,None]
def disco(x,r):                                                        # desfoque de lente
    if r<.6: return x
    q=1 if r<5 else 2 if r<12 else 4; y=x if q==1 else cv2.resize(x,(W//q,H//q),interpolation=cv2.INTER_AREA); a=r/q; m=int(np.ceil(a))+1; yy,xx=np.mgrid[-m:m+1,-m:m+1]; k=np.clip(a+.5-np.hypot(xx,yy),0,1).astype('f4'); y=cv2.filter2D(y,-1,k/k.sum(),borderType=cv2.BORDER_REPLICATE)
    if q>1: y=cv2.GaussianBlur(y,(0,0),.8); y=cv2.resize(y,(W,H),interpolation=cv2.INTER_CUBIC)
    return y
def pH(n,t):
    k=min(326+n-int(T['pedido']*FPS),387); b=viva.base(k); q=np.linalg.inv(g.Hz(g.P(g.K0,g.R0,g.C0)))@np.array([[.5,0,1100],[0,.5,0],[0,0,1.]]); mesa._c.pop('viva',None); u=t-T['pedido']; e=-.004-.030*(1-np.exp(-max(0,u)/6.))*1.0
    r=exr.le(D+'../mesa/q3/0900.npz'); r=r if r.shape[0]==H else cv2.resize(r,(W,H),interpolation=cv2.INTER_CUBIC); r=r.copy(); r[...,:3]/=(.90/mesa.AMB0)**.8
    A=g.Hz(g.Mt(e),g.FA*.6)@np.linalg.inv(g.Hz(g.Mt(0.),g.FA*.6)); r=cv2.warpPerspective(r,A,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    d=float(ss((t-T['foco'])/.62)); x=mesa.cena(n,pagina(min(n,472)),base=(mesa.pir('viva',b),q),amb=.92,sol=2.7+.5*float(ss((t-T['marca'])/1.6)),e=e,tresd=r)
    if d>0: x=disco(x,30*d**1.25)
    x=mesa.revela(x*(1+.35*d),exp=1.25,sat=1.10+.35*d)*(VME*(1-d)+d)
    if d>0:                                                            # o fundo clareia para o texto escuro
        v=(.66-.26*ss((YY-820)/700.))[...,None]*d; x=x*(1-v)+np.array([1.,.982,.955],'f4')*v
    return x
FUNDO,N0=D+'fundo_final.mp4',432
def fundo(n):                                                          # final ja pronto e sem textos: basta ele para trocar preco ou telefone
    if _e.get('fn')!=n: _e['fv']=cv2.VideoCapture(FUNDO); _e['fv'].set(1,n-N0)
    i=_e['fv'].read()[1]; _e['fn']=n+1; return lin(i)
def plano(n,t):
    if t<T['foto']: return pA(n,t)*VIN*BAIXO
    if t<T['mesa']: return pB(n,t)*VIN*BAIXO
    if t<T['mao']: return pMesa(n,t)
    if t<T['sorriso']: return pF(n,t)*VIN
    if t<T['pedido']: return pG(n,t)*VIN
    if n>=N0 and os.path.exists(FUNDO) and not os.path.exists(D+'../mesa/placa.png'): return fundo(n)
    return pH(n,t)
def quadro(n,ui=True):
    t=n/FPS+1e-6; x=plano(n,t); v=np.clip(x,0,1)**(1/2.2)
    if ui:
        f=CAM+f'tp/{n:04d}.png'; u=cv2.imread(f,-1)
        if u is None: raise SystemExit('falta '+f)
        u=u.astype('f4')/255; a=max(0.,t-T['chame']-.8)
        if a>0: z=1+.0052*a*a/(a+.8); u=np.clip(cv2.warpAffine(u,np.array([[z,0,540*(1-z)],[0,z,930*(1-z)]],'f4'),(W,H),flags=cv2.INTER_CUBIC),0,1)
        v=v*(1-u[...,3:])+u[...,2::-1]
    v=gira(v,t); z=cv2.GaussianBlur(np.random.default_rng(9000+n).standard_normal((H,W),'f4'),(0,0),.62)*1.75; l=v@LUM; c=P(t,T['pedido'],1.2); v=v+(z*(.0085-.0040*c)*(.45+1.1*np.sqrt(np.clip(l*(1-l),0,.25))))[...,None]; return np.clip(v,0,1)
if __name__=='__main__':
    if sys.argv[1]=='q':
        os.makedirs(D+'prova',exist_ok=True); ui=sys.argv[2]!='sem'
        for a in sys.argv[2 if ui else 3:]: n=int(round(float(a)*FPS)); cv2.imwrite(D+f'prova/{n:04d}.jpg',(quadro(n,ui)[...,::-1]*255+.5).astype('u1'),[1,95])
    elif sys.argv[1]=='fundo':                                          # filme3.py fundo q0 q1 saida.mp4 : o trecho sem textos nem grao, em RGB
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264rgb','-crf','9','-preset','slow','-threads','1','-g','48',o],stdin=subprocess.PIPE)
        for n in range(a,b): ff.stdin.write((np.clip(pH(n,n/FPS+1e-6),0,1)[...,::-1]**(1/2.2)*255+.5).astype('u1').tobytes())
        ff.stdin.close(); ff.wait(); print('FUNDO_OK',a,b,ff.returncode,flush=True)
    else:
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        # cada trecho ja sai na qualidade de entrega, com quadro-chave no inicio: juntar nao recomprime
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p','-c:v','libx264','-profile:v','high','-level','4.2','-preset','slow','-b:v','18M','-maxrate','24M','-bufsize','36M','-g','48','-threads','1','-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709:range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',o],stdin=subprocess.PIPE)
        for n in range(a,b): ff.stdin.write((quadro(n)*255+.5).astype('u1').tobytes())
        ff.stdin.close(); ff.wait(); print('TRECHO_OK',a,b,ff.returncode,flush=True)
