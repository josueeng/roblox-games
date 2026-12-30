"""Ponte Python <-> renderizador (ISPC). Cena, texturas, camera e pos-producao."""
import ctypes as C, numpy as np, cv2, os, math
HERE=os.path.dirname(os.path.abspath(__file__)); L=C.CDLL(HERE+'/engine/libprisma.so')
f='f4'; i='i4'
dCam=np.dtype([('pos',f,3),('right',f,3),('up',f,3),('fwd',f,3),('tanx',f),('tany',f)])
dAgent=np.dtype([('pos',f,3),('R',f,9),('size',f),('sq',f,3),('bend',f,2),('col',f,3),('emis',f),('eyeL',f),('eyeR',f),('happy',f),('gaze',f,2),('eyeScale',f),
 ('mOpen',f),('mW',f),('smile',f),('mRound',f),('mY',f),('hL',f,3),('hR',f,3),('hS',f),('hat',f),('hatTilt',f,2),('hatCol',f,3),('irid',f),('blush',f),('pool',f),('ctr',f,3),('bound',f),('fade',f)])
dSlab=np.dtype([('pos',f,3),('R',f,9),('hx',f),('hy',f),('hz',f),('rc',f),('rb',f),('col',f,3),('metal',f),('emis',f),('coat',f),('tex',i),('uv',f,4),('texGain',f),('lod',i),('bound',f),('fade',f)])
dCap=np.dtype([('a',f,3),('b',f,3),('ra',f),('rb',f),('col',f,3),('metal',f),('emis',f),('coat',f),('c',f,3),('bound',f)])
dQuad=np.dtype([('c',f,3),('u',f,3),('v',f,3),('n',f,3),('uv',f,4),('tex',i),('mode',i),('lod',i),('tint',f,3),('gain',f),('opacity',f),('rad',f),('coat',f),('disp',f,3),('nl',i),('bound',f),('aspect',f)])
dGlass=np.dtype([('np',i),('n',f,72),('d',f,24),('iorA',f),('iorB',f),('absorb',f,3),('bevel',f),('glow',f,3),('ctr',f,3),('bound',f),('gain',f)])
dLight=np.dtype([('c',f,3),('u',f,3),('v',f,3),('n',f,3),('hu',f),('hv',f),('col',f,3),('soft',f),('mask',i)])
dBeam=np.dtype([('a',f,3),('b',f,3),('sigma',f),('halo',f),('haloS',f),('col',f,3),('gain',f),('fa',f),('fb',f),('noise',f),('inside',i)])
dFan=np.dtype([('o',f,3),('e1',f,3),('e2',f,3),('n',f,3),('a0',f),('a1',f),('r0',f),('r1',f),('w',f),('sigma',f),('gain',f),('soft',f),('open',f),('clipN',f,3),('clipD',f),('inside',i)])
dBlob=np.dtype([('c',f,2),('r',f,2),('col',f,3)])
dScene=np.dtype([('cam',dCam)]+[(k,i) for k in('nAgents','nSlabs','nQuads','nGlass','nLights','nBeams','nFans','nBlobs','nCaps','floorOn')]+[('floorY',f),('floorCol',f,3),('floorRefl',f),('floorRough',f),('poolGain',f),('shadow',f),('fog',f),
 ('bgTop',f,3),('bgBot',f,3),('envTop',f,3),('envBot',f,3),('keyDir',f,3),('keyCol',f,3),('fillDir',f,3),('fillCol',f,3),('amb',f),('scrPos',f,3),('scrN',f,3),('scrCol',f,3),('time',f),('mapGlow',f)])
class TexH(C.Structure): _fields_=[('data',C.c_void_p*10),('w',C.c_int*10),('h',C.c_int*10),('levels',C.c_int)]
o=(C.c_int*11)(); L.sizes(o); assert list(o)==[d.itemsize for d in(dScene,dAgent,dSlab,dQuad,dGlass,dLight,dBeam,dFan,dBlob)]+[C.sizeof(TexH),dCap.itemsize],(list(o),[d.itemsize for d in(dScene,dAgent,dSlab,dQuad,dGlass,dLight,dBeam,dFan,dBlob)])

# ---------- algebra ----------
def V(*a): return np.array(a,dtype=np.float64)
def unit(v): v=np.asarray(v,float); return v/ (np.linalg.norm(v)+1e-12)
def Rx(a): c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def s2l(c): c=np.asarray(c,float); return np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
def l2s(c): return np.where(c<=0.0031308,c*12.92,1.055*np.power(np.maximum(c,1e-9),1/2.4)-0.055)
def hexl(h): h=h.lstrip('#'); return s2l([int(h[k:k+2],16)/255 for k in(0,2,4)])

# ---------- espectro: soma das cores = branco ----------
def spectrum(s):
    """arco-iris vivo (vermelho, laranja, amarelo, verde, ciano, azul, violeta); a media das cores da branco"""
    s=np.asarray(s,float); st=lambda a,b:(lambda t:t*t*(3-2*t))(np.clip((s-a)/(b-a),0,1))
    r=1-st(.28,.47)+.62*st(.78,.97); g=st(.05,.33)*(1-st(.56,.74)); b=st(.42,.60)*(1-.35*st(.88,1.0))
    return np.stack([r,g*.92,b],-1)
_s=(np.arange(256)+0.5)/256; SPEC=spectrum(_s); SPEC=SPEC/SPEC.mean(0); SPEC=SPEC.astype('f4')
def spec(s): 
    x=np.clip(np.asarray(s)*255,0,255).astype(int); return SPEC[x]
def _fan():
    xs=(np.arange(512)+0.5)/512; s=(xs-0.25)*2; out=np.zeros((16,512,3))
    fine=(np.arange(1024)+0.5)/1024; fc=spectrum(fine)/spectrum(_s).mean(0); 
    for b in range(16):
        w=max(0.012,(b/15.0))*0.62; k=np.exp(-0.5*((s[:,None]-fine[None,:])/w)**2)/ (w*math.sqrt(2*math.pi)); out[b]=(k[:,:,None]*fc[None]).mean(1)
        if b==0:
            e=np.clip((0.5-np.abs(s-0.5))/0.05+0.5,0,1); out[b]=np.stack([np.interp(s,fine,fc[:,c],left=0,right=0) for c in range(3)],-1)*(e*e*(3-2*e))[:,None]
    return out.astype('f4')
FAN=_fan()

# ---------- texturas ----------
class Texs:
    def __init__(s): s.names={}; s.arr=[]; s.keep=[]; s.dim=[]
    def add(s,name,rgba):
        """rgba uint8 (H,W,4) alpha direto, sRGB"""
        a=rgba[...,3:4].astype('f4')/255; lin=s2l(rgba[...,:3].astype('f4')/255).astype('f4')*a; img=np.concatenate([lin,a],-1); T=TexH(); lv=0
        while lv<10:
            h,w=img.shape[:2]; enc=np.concatenate([l2s(np.clip(img[...,:3],0,1)),np.clip(img[...,3:],0,1)],-1); p=np.ascontiguousarray((enc*255+0.5).astype(np.uint8)); s.keep.append(p)
            T.data[lv]=p.ctypes.data; T.w[lv]=w; T.h[lv]=h; lv+=1
            if min(h,w)<8: break
            img=cv2.resize(img,(max(1,w//2),max(1,h//2)),interpolation=cv2.INTER_AREA)
        T.levels=lv; s.names[name]=len(s.arr); s.arr.append(T); s.dim.append(rgba.shape[:2][::-1]); s._c=None; return s.names[name]
    def load(s,name,path):
        im=cv2.imread(path,cv2.IMREAD_UNCHANGED); assert im is not None,path
        if im.ndim==2: im=cv2.cvtColor(im,cv2.COLOR_GRAY2BGRA)
        if im.shape[2]==3: im=np.dstack([im,np.full(im.shape[:2],255,np.uint8)])
        return s.add(name,cv2.cvtColor(im,cv2.COLOR_BGRA2RGBA))
    def id(s,name):
        if name not in s.names: s.load(name,HERE+'/tex/'+name+'.png')
        return s.names[name]
    def ptr(s):
        if getattr(s,'_c',None) is None: s._c=(TexH*max(1,len(s.arr)))(*s.arr)
        return s._c
TEX=Texs()
def _glow(n=256,p=2.0):
    y,x=np.mgrid[0:n,0:n]; r=np.hypot(x-n/2+.5,y-n/2+.5)/(n/2); a=np.clip(1-r,0,1)**p; im=np.zeros((n,n,4),np.uint8); im[...,:3]=255; im[...,3]=(a*255).astype(np.uint8); return im
TEX.add('glow',_glow(256,2.2))

# ---------- quadro ----------
class Frame:
    def __init__(s,t=0.0,W=1080,H=1920):
        s.W,s.H=W,H; s.ag=[];s.sl=[];s.qd=[];s.gl=[];s.li=[];s.be=[];s.fa=[];s.bl=[];s.cp_=[];s.ui=[]
        s.S=np.zeros((),dScene); S=s.S; S['time']=t; S['floorOn']=0; S['fog']=0.03; S['poolGain']=1; S['amb']=0.25
        S['keyDir']=unit((-.45,.75,.6)); S['keyCol']=(1.0,1.0,1.05); S['fillDir']=unit((.9,.1,.35)); S['fillCol']=(.18,.28,.42); S['scrN']=(0,0,1)
        s.cam((0,1,6),(0,1,0),34)
    def cam(s,pos,tgt,fov,roll=0.0):
        pos=np.asarray(pos,float); fw=unit(np.asarray(tgt,float)-pos); r=unit(np.cross(fw,(0,1,0))); u=np.cross(r,fw)
        if roll: r,u=r*math.cos(roll)+u*math.sin(roll),u*math.cos(roll)-r*math.sin(roll)
        c=s.S['cam']; c['pos']=pos;c['right']=r;c['up']=u;c['fwd']=fw; ty=math.tan(math.radians(fov)/2); c['tany']=ty; c['tanx']=ty*s.W/s.H; s.cp,s.cr,s.cu,s.cf,s.ty=pos,r,u,fw,ty
    def cam2(s,alvo,larg,yaw=0.,pitch=0.,fov=30,roll=0.,desl=(0,0,0)):
        """camera orbitando o alvo; larg = largura do quadro (mundo) na distancia do alvo"""
        a=np.asarray(alvo,float); D=larg/(2*math.tan(math.radians(fov)/2)*s.W/s.H); p=a+D*V(math.sin(yaw)*math.cos(pitch),math.sin(pitch),math.cos(yaw)*math.cos(pitch)); d=np.asarray(desl,float); s.cam(p+d,a+d,fov,roll)
    def ui2(s,x,y,w,h,tex=None,uv=(0,0,1,1),rot=0.,cor=(1,1,1),op=1.,rad=0.,sombra=0.,mode=0):
        """elemento de tela (px da base), aplicado depois do brilho: sempre nitido e por cima"""
        if w>.5 and h>.5 and op>.003: s.ui.append((x,y,w,h,tex,tuple(uv),rot,tuple(np.asarray(cor,float)),op,rad,sombra,mode))
    def proj(s,p):
        d=np.asarray(p,float)-s.cp; z=d@s.cf; return ((d@s.cr)/(z*s.ty*s.W/s.H)*.5+.5)*1080,(.5-(d@s.cu)/(z*s.ty)*.5)*1920,z
    def unproj(s,x,y,z):
        """ponto no mundo para pixel (base 1080x1920) a profundidade z"""
        nx=(x/1080-.5)*2; ny=(.5-y/1920)*2; return s.cp+s.cf*z+s.cr*(nx*z*s.ty*s.W/s.H)+s.cu*(ny*z*s.ty)
    def px(s,z): """tamanho em mundo de 1 px (base 1080x1920) na profundidade z"""; return 2*z*s.ty/1920
    def agent(s,pos,col,size=1.0,yaw=0,pitch=0,roll=0,sx=1,sy=1,sz=None,bend=(0,0),emis=.22,eye=(1,1),happy=0,gaze=(0,0),eyeScale=1,mouth=0,mW=1,smile=1,mRound=.15,mY=0,hl=(-.60,.20,.16),hr=(.60,.20,.16),hS=1,hat=1,hatTilt=(0,0),hatCol=(.92,.94,1.0),irid=0,blush=.5,pool=.5,pivot='base',fade=1,halo=0.0):
        a=np.zeros((),dAgent); R=Ry(yaw)@Rx(pitch)@Rz(roll); pos=np.asarray(pos,float)
        if pivot=='c': pos=pos-R@V(0,.44*sy,0)*size
        if sz is None: sz=sx
        a['pos']=pos;a['R']=R.reshape(-1);a['size']=size;a['sq']=(sx,sy,sz);a['bend']=bend;a['col']=col;a['emis']=emis;a['eyeL'],a['eyeR']=eye;a['happy']=happy;a['gaze']=gaze;a['eyeScale']=eyeScale
        a['mOpen']=mouth;a['mW']=mW;a['smile']=smile;a['mRound']=mRound;a['mY']=mY;a['hL']=hl;a['hR']=hr;a['hS']=hS;a['hat']=hat;a['hatTilt']=hatTilt;a['hatCol']=hatCol;a['irid']=irid;a['blush']=blush;a['pool']=pool;a['fade']=fade
        c=pos+R@V(0,.52*sy,0)*size; a['ctr']=c; ext=max(.72*max(sx,1),.62*sy+.12,*(np.linalg.norm(np.asarray(h)-V(0,.52*sy,0))+.1 for h in(hl,hr) if hS>.01)) ; a['bound']=(ext+(abs(bend[0])+abs(bend[1]))*.5+(1-hat if hat>.02 else 0)*.5)*size
        s.ag.append(a)
        if halo>0: s.glow(c-s.cf*-.6*size,size*1.7,np.asarray(col)*halo)
        return c
    def slab(s,pos,hx,hy,hz=.05,R=None,rc=.05,rb=.02,col=(.05,.06,.08),metal=0,emis=0,coat=1,tex=None,uv=(0,0,1,1),gain=1,fade=1):
        b=np.zeros((),dSlab); R=np.eye(3) if R is None else R; b['pos']=pos;b['R']=R.reshape(-1);b['hx'],b['hy'],b['hz']=hx,hy,hz; m=min(hx,hy); b['rc']=min(rc,m*.999); b['rb']=min(rb,hz*.95,b['rc'] if rc>0 else rb); b['col']=col;b['metal']=metal;b['emis']=emis;b['coat']=coat;b['texGain']=gain;b['uv']=uv;b['fade']=fade
        b['tex']=-1 if tex is None else TEX.id(tex)
        if tex is not None: b['lod']=s._lod(tex,uv,pos,hx,hy)
        b['bound']=math.sqrt(hx*hx+hy*hy+hz*hz); s.sl.append(b)
    def cap(s,a,b,ra,rb=None,col=(.5,.5,.5),metal=0,emis=.1,coat=1):
        """haste de a ate b, raios ra e rb, pontas redondas"""
        e=np.zeros((),dCap); a=np.asarray(a,float); b=np.asarray(b,float); rb=ra if rb is None else rb; e['a']=a;e['b']=b;e['ra']=ra;e['rb']=rb;e['col']=col;e['metal']=metal;e['emis']=emis;e['coat']=coat;e['c']=(a+b)/2;e['bound']=np.linalg.norm(b-a)/2+max(ra,rb)+1e-3; s.cp_.append(e)
    def _lod(s,tex,uv,c,hw,hh):
        z=max(.05,(np.asarray(c)-s.cp)@s.cf); pw=2*hw/(2*z*s.ty*s.W/s.H)*s.W; tw=abs(uv[2]-uv[0])*TEX.dim[TEX.id(tex)][0]; return max(0,int(math.floor(math.log2(max(tw/max(pw,1),1e-3))+.35)))
    def quad(s,c,u,v,tex=None,uv=(0,0,1,1),mode=0,tint=(1,1,1),gain=1,op=1,rad=0,coat=0,disp=None,nl=24,z=0.0):
        """u,v: vetores de meia largura/altura"""
        q=np.zeros((),dQuad); u=np.asarray(u,float);v=np.asarray(v,float);c=np.asarray(c,float); n=unit(np.cross(u,v)); q['c']=c;q['u']=u;q['v']=v;q['n']=n;q['uv']=uv;q['tex']=-1 if tex is None else TEX.id(tex);q['mode']=mode;q['tint']=tint;q['gain']=gain;q['opacity']=op;q['rad']=rad;q['coat']=coat;q['nl']=nl
        hw,hh=np.linalg.norm(u),np.linalg.norm(v); q['aspect']=hw/max(hh,1e-9); b=math.hypot(hw,hh)
        if disp is not None: q['mode']=2; q['disp']=disp; b+=np.linalg.norm(disp)*.5
        if tex is not None: q['lod']=s._lod(tex,uv,c,hw,hh)
        q['bound']=b; s.qd.append(((c-s.cp)@s.cf-z,q))
    def glow(s,c,r,col,op=1): s.quad(c,s.cr*r,s.cu*r,'glow',mode=1,tint=col,op=op)
    def bill(s,x,y,w,h,tex,z=3.0,uv=(0,0,1,1),rot=0,tilt=(0,0),**k):
        """placa voltada para a camera, em pixels da base 1080x1920"""
        c=s.unproj(x,y,z); p=s.px(z); r,u=s.cr,s.cu
        if rot: r,u=r*math.cos(rot)+u*math.sin(rot),u*math.cos(rot)-r*math.sin(rot)
        if tilt[0]: r=r*math.cos(tilt[0])+s.cf*math.sin(tilt[0])
        if tilt[1]: u=u*math.cos(tilt[1])+s.cf*math.sin(tilt[1])
        d=k.pop('dispx',None)
        if d is not None: k['disp']=(s.cr*d[0]-s.cu*d[1])*p+s.cf*(d[2] if len(d)>2 else 0)*p
        s.quad(c,r*w*.5*p,u*h*.5*p,tex,uv,**k)
    def prism(s,ctr,R,side=1.0,length=2.0,ior=(1.46,1.62),absorb=(.10,.05,.04),bevel=.05,cham=.03,glow=(0,0,0)):
        g=np.zeros((),dGlass); ap=side/(2*math.sqrt(3)); N=[];D=[]
        for k in range(3):
            a=math.radians(-90+120*k); N.append((math.cos(a),math.sin(a),0)); D.append(ap)
        N+= [(0,0,1),(0,0,-1)]; D+=[length/2,length/2]
        for k in range(3):
            a=math.radians(-90+120*k+60); N.append((math.cos(a),math.sin(a),0)); D.append(2*ap-cham)
        N=np.array(N,float)@R.T; ctr=np.asarray(ctr,float); D=np.array(D)+N@ctr; m=len(D); g['np']=m; g['n'][:m*3]=N.reshape(-1); g['d'][:m]=D; g['iorA'],g['iorB']=ior; g['absorb']=absorb; g['bevel']=bevel; g['glow']=glow; g['ctr']=ctr; g['bound']=math.hypot(2*ap,length/2); g['gain']=1; s.gl.append(g)
    def light(s,c,to,hu,hv,col,soft=.35,mask=3,up=(0,1,0)):
        l=np.zeros((),dLight); c=np.asarray(c,float); n=unit(np.asarray(to,float)-c); u=unit(np.cross(up,n)); l['c']=c;l['u']=u;l['v']=np.cross(n,u);l['n']=n;l['hu'],l['hv']=hu,hv;l['col']=col;l['soft']=soft;l['mask']=mask; s.li.append(l)
    def beam(s,a,b,sigma=.012,col=(1,1,1),gain=2,halo=.05,haloS=.08,fa=0,fb=0,noise=.2,inside=0):
        e=np.zeros((),dBeam); e['a']=a;e['b']=b;e['sigma']=sigma;e['col']=col;e['gain']=gain;e['halo']=halo;e['haloS']=haloS;e['fa']=fa;e['fb']=fb;e['noise']=noise;e['inside']=inside; s.be.append(e)
    def fan(s,o,e1,e2,a0,a1,r0,r1,w=.03,sigma=1,gain=1,soft=1,clipN=(0,0,0),clipD=-1,inside=0):
        e=np.zeros((),dFan); e['o']=o;e['e1']=e1;e['e2']=e2;e['n']=unit(np.cross(e1,e2));e['a0'],e['a1'],e['r0'],e['r1']=a0,a1,r0,r1;e['w']=w;e['sigma']=sigma;e['gain']=gain;e['soft']=soft;e['clipN']=clipN;e['clipD']=clipD;e['inside']=inside; s.fa.append(e)
    def blob(s,cx,cy,rx,ry,col): b=np.zeros((),dBlob); b['c']=(cx,cy);b['r']=(rx,ry);b['col']=col; s.bl.append(b)
    def go(s,acc,base,spp,total,seed,threads):
        q=[x for _,x in sorted(s.qd,key=lambda e:e[0])]; S=s.S
        arr=[]
        for nm,lst,dt in(('nAgents',s.ag,dAgent),('nSlabs',s.sl,dSlab),('nQuads',q,dQuad),('nGlass',s.gl,dGlass),('nLights',s.li,dLight),('nBeams',s.be,dBeam),('nFans',s.fa,dFan),('nBlobs',s.bl,dBlob),('nCaps',s.cp_,dCap)):
            S[nm]=len(lst); a=np.zeros(max(1,len(lst)),dt)
            for k,x in enumerate(lst): a[k]=x
            arr.append(a)
        p=lambda a:a.ctypes.data_as(C.c_void_p); S0=np.array([S],dScene)
        L.renderScene(p(S0),*[p(a) for a in arr],TEX.ptr(),p(SPEC),p(FAN),p(acc),s.W,s.H,base,spp,total,C.c_uint(seed),threads)

def render(build,t,W=1080,H=1920,K=8,spp=2,shutter=.5,fps=30,threads=4,seed=None):
    acc=np.zeros((H,W,3),'f4'); tot=K*spp; render.ui=[]; sd=int(round(t*fps))*131+7 if seed is None else seed
    for k in range(K):
        tt=t+(k+.5)/K*shutter/fps if K>1 else t
        fr=Frame(tt,W,H); build(fr,tt); render.ui.append(fr.ui); render.F=fr; fr.go(acc,k*spp,spp,tot,sd,threads)
    return acc/tot

# ---------- pos ----------
_vig={}
_mip={}
def _tx(name,lv):
    k=(name,lv)
    if k not in _mip:
        T=TEX.arr[TEX.id(name)]; lv=min(lv,T.levels-1); w,h=T.w[lv],T.h[lv]; a=np.ctypeslib.as_array(C.cast(T.data[lv],C.POINTER(C.c_uint8)),(h,w,4)).astype('f4')/255; al=a[...,3:]; lin_=s2l(a[...,:3]); rgb=np.where(al>1e-4,lin_/np.maximum(al,1e-4),0); _mip[k]=np.dstack([l2s(np.clip(rgb,0,1)).astype('f4')*al,al]).astype('f4')
    return _mip[k]
def compor(img,ui):
    """desenha os elementos de tela sobre a imagem sRGB (float)"""
    H,W=img.shape[:2]; k=W/1080
    for x,y,w,h,tex,uv,rot,cor,op,rad,som,mode in ui:
        x,y,w,h,rd,sm=x*k,y*k,w*k,h*k,rad*k,abs(som)*k; m=math.hypot(w,h)/2+2+sm*2.2; x0,x1,y0,y1=max(0,int(x-m)),min(W,int(x+m)+2),max(0,int(y-m)),min(H,int(y+m)+2)
        if x1<=x0 or y1<=y0: continue
        c,s_=math.cos(rot),math.sin(rot); cs=l2s(np.clip(np.asarray(cor),0,1)).astype('f4'); R=img[y0:y1,x0:x1]
        if tex is None:
            yy,xx=np.mgrid[y0:y1,x0:x1].astype('f4'); dx,dy=xx+.5-x,yy+.5-y; u=dx*c-dy*s_; v=dx*s_+dy*c; rd=min(rd,min(w,h)/2)
            sd=lambda u,v:(lambda ax,ay:np.hypot(np.maximum(ax,0),np.maximum(ay,0))+np.minimum(np.maximum(ax,ay),0)-rd)(np.abs(u)-w/2+rd,np.abs(v)-h/2+rd)
            if sm>0: a=np.clip(1-sd(u,v-sm*.45)/(sm*1.6),0,1)[...,None]; R[:]=R*(1-(a*a*(3-2*a))*(.42 if som>0 else .16)*op)
            a=np.clip(.5-sd(u,v),0,1)[...,None]*op; R[:]=R*(1-a)+cs*a
        else:
            tw,th=TEX.dim[TEX.id(tex)]; pw=abs(uv[2]-uv[0])*tw; lv=max(0,int(math.floor(math.log2(max(pw/max(w,1),1e-3))+.25))); T=_tx(tex,lv); hh,ww=T.shape[:2]
            # mapa inverso: pixel -> textura
            sx,sy=(uv[2]-uv[0])*ww/w,(uv[3]-uv[1])*hh/h; ox,oy=(uv[0]+uv[2])/2*ww,(uv[1]+uv[3])/2*hh; ax,ay=x0+.5-x,y0+.5-y
            M=np.array([[c*sx,-s_*sx,ox+(ax*c-ay*s_)*sx-.5],[s_*sy,c*sy,oy+(ax*s_+ay*c)*sy-.5]],'f4'); P=cv2.warpAffine(T,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
            yy,xx=np.mgrid[y0:y1,x0:x1].astype('f4'); dx,dy=xx+.5-x,yy+.5-y; u=dx*c-dy*s_; v=dx*s_+dy*c; cut=(np.clip(w/2-np.abs(u)+.5,0,1)*np.clip(h/2-np.abs(v)+.5,0,1))[...,None]*op; P=P*cut
            if mode==1: R[:]=1-(1-R)*(1-np.clip(P[...,:3]*cs,0,1))
            elif mode==2: R[:]=R*(1-P[...,3:]+P[...,:3])
            else: R[:]=R*(1-P[...,3:])+P[...,:3]*cs
    return img
def post(h,t=0,bloom=1.0,vig=.35,grain=.012,expo=1.0,white=0.0,seed=0,ui=None):
    H,W=h.shape[:2]; k=W/1080; x=h*expo
    if bloom>0:
        b=np.minimum(x,6.0); th=np.maximum(b-.55,0)*.9+b*.10; s=cv2.resize(th,(W//2,H//2),interpolation=cv2.INTER_AREA); acc=0
        for sg,wt in((3,.20),(9,.15),(26,.11),(80,.085)):
            sg=sg*k; f_=max(1,int(sg/5)); ss=cv2.resize(s,(max(2,W//2//f_),max(2,H//2//f_)),interpolation=cv2.INTER_AREA) if f_>1 else s
            g=cv2.GaussianBlur(ss,(0,0),max(.6,sg/f_),borderType=cv2.BORDER_REPLICATE); g=cv2.resize(g,(W//2,H//2),interpolation=cv2.INTER_CUBIC) if f_>1 else g; acc=acc+g*wt
        x=x+cv2.resize(acc,(W,H),interpolation=cv2.INTER_LINEAR)*bloom
    if vig>0:
        if (W,H) not in _vig: yy,xx=np.mgrid[0:H,0:W].astype('f4'); r=np.hypot((xx/W-.5)*1.15,(yy/H-.5)*1.05); _vig[W,H]=np.clip((r-.25)/.55,0,1)[...,None]**2
        x=x*(1-vig*_vig[W,H])
    # ombro suave por canal com leve cruzamento (cor muito forte caminha para o branco)
    m=x.max(-1,keepdims=True); over=np.maximum(m-1.1,0); x=x+over*.10
    p=3.2; x=np.maximum(x,0); y=x/np.power(1+np.power(x,p),1/p); y=y/ (1/2**(1/p))**0  # assintota 1
    y=np.clip(y*1.045,0,1); s=l2s(y).astype('f4')
    if white>0: s=s+(1-s)*white
    if ui:
        us=[u for u in ui]; 
        if len(us)>1 and any(a!=us[0] for a in us[1:]):
            mov=max((math.hypot(a[0]-b[0],a[1]-b[1])+abs(a[2]-b[2])/2+abs(a[3]-b[3])/2 for a,b in zip(us[0],us[-1])),default=0) if len(us[0])==len(us[-1]) else 40
            nq=min(len(us),max(4,int(math.ceil(mov*W/1080/2.2)))); q=[us[int(round(v))] for v in np.linspace(0,len(us)-1,nq)]; box=[1e9,1e9,-1,-1]
            for u in q:
                for e in u: m=math.hypot(e[2],e[3])/2+4+abs(e[10])*2.3; box=[min(box[0],e[0]-m),min(box[1],e[1]-m),max(box[2],e[0]+m),max(box[3],e[1]+m)]
            kk=W/1080; x0,y0,x1,y1=max(0,int(box[0]*kk)),max(0,int(box[1]*kk)),min(W,int(box[2]*kk)+2),min(H,int(box[3]*kk)+2)
            if x1>x0 and y1>y0:
                acc=0
                for u in q: 
                    c_=np.zeros_like(s); c_[y0:y1,x0:x1]=s[y0:y1,x0:x1]; compor(c_,u); acc=acc+c_[y0:y1,x0:x1]
                s[y0:y1,x0:x1]=acc/len(q)
        elif us: compor(s,us[0])
    if grain>0:
        rng=np.random.default_rng(seed+int(t*1000)); n=rng.normal(0,1,(H,W,1)).astype('f4'); n=cv2.GaussianBlur(n,(0,0),.55)[...,None]*1.6; s=s+n*grain*(.35+.65*(1-np.abs(2*s.mean(-1,keepdims=True)-1)))
    return np.clip(s,0,1).astype('f4')
def to8(s,seed=0): 
    rng=np.random.default_rng(seed); return np.clip(s*255+rng.random(s.shape,dtype='f4'),0,255).astype(np.uint8)
def save(path,s): cv2.imwrite(path,cv2.cvtColor(to8(s),cv2.COLOR_RGB2BGR))
