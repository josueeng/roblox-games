# Pessoa falando a partir de uma imagem e de um audio (JoyFox LiveTalk-DH / SoulX-FlashHead Lite, Apache 2.0; VAE LTX 0.9, OpenRAIL-M), na CPU.
# uso: fala.py jobs.json saida/     job: {n, img, wav, ini, dur, seed, wh:[704,1280], passos:4}
import os,sys,json,time,math,gc,warnings; warnings.filterwarnings('ignore')
import torch,torch.nn as nn,torch.nn.functional as F,numpy as np,cv2,soundfile as sf
from safetensors.torch import load_file
from einops import rearrange
torch.set_num_threads(int(os.environ.get('T','4'))); torch.set_grad_enabled(False)
W=os.environ.get('PESOS','/tmp/claude-0/s/656662862081/scratchpad/prof/baixado/pesos'); DT=torch.bfloat16
class RMS(nn.Module):
    def __init__(s,d,eps=1e-6): super().__init__(); s.eps=eps; s.weight=nn.Parameter(torch.ones(d))
    def forward(s,x): y=x.float(); return (y*torch.rsqrt(y.pow(2).mean(-1,keepdim=True)+s.eps)*s.weight.float()).to(x.dtype)
def sdpa(q,k,v,n):
    b=q.shape[0]; f=lambda t:t.view(b,t.shape[1],n,-1).transpose(1,2)
    return F.scaled_dot_product_attention(f(q),f(k),f(v)).transpose(1,2).reshape(b,q.shape[1],-1)
def gira(x,cs,sn,n):  # rotacao posicional 3D
    b,s,d=x.shape; y=x.float().view(b,s,n,-1,2); a,c=y[...,0],y[...,1]
    return torch.stack([a*cs-c*sn,a*sn+c*cs],-1).view(b,s,d).to(x.dtype)
class Att(nn.Module):
    def __init__(s,d,n): super().__init__(); s.n=n; s.q=nn.Linear(d,d); s.k=nn.Linear(d,d); s.v=nn.Linear(d,d); s.o=nn.Linear(d,d); s.norm_q=RMS(d); s.norm_k=RMS(d)
    def forward(s,x,ctx=None,rope=None):
        c=x if ctx is None else ctx; q=s.norm_q(s.q(x)); k=s.norm_k(s.k(c)); v=s.v(c)
        if rope is not None: q=gira(q,*rope,s.n); k=gira(k,*rope,s.n)
        return s.o(sdpa(q,k,v,s.n))
class Bloco(nn.Module):
    def __init__(s,d,n,ff):
        super().__init__(); s.self_attn=Att(d,n); s.cross_attn=Att(d,n); s.norm3=nn.LayerNorm(d,eps=1e-6)
        s.ffn=nn.Sequential(nn.Linear(d,ff),nn.GELU(approximate='tanh'),nn.Linear(ff,d)); s.modulation=nn.Parameter(torch.zeros(1,6,d)); s.d=d
    def forward(s,x,ctx,tm,rope):
        e=(s.modulation+tm).chunk(6,1); ln=lambda t:F.layer_norm(t,(s.d,),eps=1e-6)
        x=x+s.self_attn(ln(x)*(1+e[1])+e[0],rope=rope)*e[2]; f=ctx.shape[0]
        x=x+s.cross_attn(rearrange(s.norm3(x),'b (f l) c->(b f) l c',f=f),ctx).flatten(0,1).unsqueeze(0)
        return x+s.ffn(ln(x)*(1+e[4])+e[3])*e[5]
class Rede(nn.Module):
    def __init__(s,d=1536,ent=256,sai=128,ff=8960,n=12,L=30,ps=1,vs=8):
        super().__init__(); s.d=d; s.ps=ps; s.vs=vs; s.sai=sai; s.patch_embedding=nn.Conv3d(ent,d,(1,ps,ps),(1,ps,ps))
        s.time_embedding=nn.Sequential(nn.Linear(256,d),nn.SiLU(),nn.Linear(d,d)); s.time_projection=nn.Sequential(nn.SiLU(),nn.Linear(d,6*d))
        s.blocks=nn.ModuleList([Bloco(d,n,ff) for _ in range(L)])
        s.head=nn.Module(); s.head.head=nn.Linear(d,sai*ps*ps); s.head.modulation=nn.Parameter(torch.zeros(1,2,d))
        a=s.audio_proj=nn.Module(); a.proj1=nn.Linear(5*12*768,512); a.proj1_vf=nn.Linear((4+vs)*12*768,512); a.proj2=nn.Linear(512,512); a.proj3=nn.Linear(512,32*1536); a.norm=nn.LayerNorm(1536)
    def rope(s,f,h,w):
        fr=lambda dim,n:torch.outer(torch.arange(n).double(),1/(10000**(torch.arange(0,dim,2)[:dim//2].double()/dim)))
        a,b,c=fr(44,f),fr(42,h),fr(42,w)
        t=torch.cat([a.view(f,1,1,-1).expand(f,h,w,-1),b.view(1,h,1,-1).expand(f,h,w,-1),c.view(1,1,w,-1).expand(f,h,w,-1)],-1).reshape(1,f*h*w,1,-1)
        return t.cos().float(),t.sin().float()
    def audio(s,A):  # A: (33,5,12,768)
        a=s.audio_proj; u=A[1:].reshape((A.shape[0]-1)//s.vs,s.vs,5,12,768)
        v=torch.cat([u[:,:1,:3].flatten(1,2),u[:,1:-1,2:3].flatten(1,2),u[:,-1:,2:].flatten(1,2)],1)
        z=torch.cat([torch.relu(a.proj1(A[:1].flatten(1))),torch.relu(a.proj1_vf(v.flatten(1)))],0)
        return a.norm(a.proj3(torch.relu(a.proj2(z))).view(-1,32,1536))
    def forward(s,x,t,ctx,y,rope):
        x=s.patch_embedding(torch.cat([x,y],0)[None]); f,h,w=x.shape[2:]; x=x.flatten(2).transpose(1,2)
        p=t.to(DT).double().view(1); sn=torch.outer(p,10000**(-torch.arange(128).double()/128)); te=s.time_embedding(torch.cat([sn.cos(),sn.sin()],1).to(DT)); tm=s.time_projection(te).view(1,6,s.d)
        for b in s.blocks: x=b(x,ctx,tm,rope)
        sh,sc=(s.head.modulation+te.view(1,1,s.d)).chunk(2,1); x=s.head.head(F.layer_norm(x,(s.d,),eps=1e-6)*(1+sc)+sh)
        return rearrange(x[0],'(f h w) (y z c)->c f (h y) (w z)',f=f,h=h,w=w,y=s.ps,z=s.ps)
def carrega():
    t=time.time()
    with torch.device('meta'): m=Rede()
    sd=load_file(W+'/joy/Model_Lite/diffusion_pytorch_model.safetensors'); sd={k:v for k,v in sd.items() if not k.startswith(('audio_emb.','text_embedding.'))}
    m.load_state_dict(sd,assign=True,strict=True); m.eval()
    from diffusers import AutoencoderKLLTXVideo
    v=AutoencoderKLLTXVideo.from_pretrained(W+'/joy/VAE_LTX',torch_dtype=DT).eval(); v.disable_tiling() if hasattr(v,'disable_tiling') else None
    from transformers import Wav2Vec2Model,Wav2Vec2FeatureExtractor
    w=Wav2Vec2Model.from_pretrained(W+'/w2v').eval(); fe=Wav2Vec2FeatureExtractor.from_pretrained(W+'/w2v')
    print('carregou %.0fs'%(time.time()-t),flush=True); return m,v,w,fe
def ouvido(w,fe,a,n):  # 12 camadas do wav2vec2 na cadencia do video
    x=torch.from_numpy(np.squeeze(fe(a,sampling_rate=16000).input_values)).float()[None]
    z=w.feature_extractor(x).transpose(1,2); z=F.interpolate(z.transpose(1,2),size=n,align_corners=True,mode='linear').transpose(1,2)
    h,_=w.feature_projection(z); return torch.stack([q[0] for q in w.encoder(h,output_hidden_states=True,return_dict=True).hidden_states[1:]],1)
def gera(mods,img,a16,seed=0,passos=4,forca=1.0,ctx_s=8,ver=None,guia=1.0,gp=9):
    m,vae,w2v,fe=mods; H,Wd=img.shape[:2]; assert H%32==0 and Wd%32==0; f,h,w=5,H//32,Wd//32; g=torch.Generator().manual_seed(seed)
    mu=vae.latents_mean.view(1,-1,1,1,1).float(); sg=vae.latents_std.view(1,-1,1,1,1).float()
    enc=lambda x:((vae.encode(x.to(DT)).latent_dist.mode().float()-mu)/sg)[0].to(DT); dec=lambda z:vae.decode((z[None].float()*sg+mu).to(DT),return_dict=False)[0].float()
    R=torch.from_numpy(img[...,::-1].copy()).permute(2,0,1)[None,:,None].float()/127.5-1; ref=enc(R.repeat(1,1,33,1,1)); mov=ref[:,:1].clone(); rope=m.rope(f,h,w)
    nulo=m.audio(torch.zeros(33,5,12,768,dtype=DT)); rm,rs=R.mean((3,4),keepdim=True),R.std((3,4),keepdim=True)
    passo=24; n=int(math.ceil(len(a16)/16000*25)); nb=int(math.ceil(n/passo)); a=np.concatenate([np.zeros(16000*ctx_s,np.float32),a16.astype(np.float32),np.zeros(passo*640*2,np.float32)]); saida=[]
    T=[1000.,750.,500.,250.] if passos==4 else ([1000.,500.] if passos==2 else list(np.linspace(1000,1,passos))); T=[5*(x/1000)/(1+4*(x/1000)) for x in T]+[0.]
    idx=(torch.arange(33)[:,None]+torch.arange(5)[None]-2)
    for b in range(nb):
        t0=time.time(); fim=16000*ctx_s+(b+1)*passo*640; E=ouvido(w2v,fe,a[fim-16000*ctx_s:fim],ctx_s*25); base=ctx_s*25-33
        A=E[(idx+base).clamp(0,ctx_s*25-1)].to(DT); ctx=m.audio(A); x=torch.randn(128,f,h,w,generator=g).to(DT); k=mov.shape[1]
        for i in range(len(T)-1):
            x[:,:k]=mov; v=m(x,torch.tensor(T[i]*1000),ctx,ref,rope).float()
            if guia!=1 and i<gp: v0=m(x,torch.tensor(T[i]*1000),nulo,ref,rope).float(); v=v0+guia*(v-v0)
            x0=x.float()-v*T[i]; x=((1-T[i+1])*x0+T[i+1]*torch.randn(x0.shape,generator=g)).to(DT)
        x[:,:k]=mov; t1=time.time(); y=dec(x); t2=time.time()
        if forca>0: ym,ys=y.mean((3,4),keepdim=True),y.std((3,4),keepdim=True); y=(1-forca)*y+forca*((y-ym)*(rs/ys)+rm)
        y=y.clamp(-1,1); mov=enc(y[:,:,-9:]); q=((y[0,:,9:].permute(1,2,3,0)+1)*127.5).round().clamp(0,255).byte().numpy()[...,::-1]; saida.append(q)
        if ver: ver(q)
        print('  bloco %d/%d rede %.1fs decod %.1fs cod %.1fs'%(b+1,nb,t1-t0,t2-t1,time.time()-t2),flush=True)
    return np.concatenate(saida)[:n]
class Grava:  # video intermediario quase sem perda
    def __init__(s,p,w,h,fps=25,crf=8):
        import subprocess as sp; s.p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-c:v','libx264','-preset','veryfast','-crf',str(crf),'-pix_fmt','yuv444p',p],stdin=sp.PIPE)
    def __call__(s,q): s.p.stdin.write(np.ascontiguousarray(q).tobytes())
    def fecha(s): s.p.stdin.close(); return s.p.wait()
if __name__=='__main__':
    import librosa
    J=json.load(open(sys.argv[1])); o=sys.argv[2]; os.makedirs(o,exist_ok=True)
    if len(sys.argv)>3:  # i/n: divide os pedidos em n partes de duração parecida
        i,n=map(int,sys.argv[3].split('/')); B=[[0,[]] for _ in range(n)]
        for j in sorted(J,key=lambda j:-j.get('dur',0)): b=min(B,key=lambda z:z[0]); b[0]+=math.ceil(j.get('dur',0)/.96); b[1].append(j['n'])
        J=[j for j in J if j['n'] in B[i][1]]
    J=[j for j in J if not os.path.exists(f"{o}/{j['n']}.mp4")]
    if not J: print('FALA_OK nada'); sys.exit()
    M=carrega()
    for j in J:
        t=time.time(); im=cv2.imread(j['img']); w,h=j.get('wh',[704,1280]); im=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)
        a,_=librosa.load(j['wav'],sr=16000,mono=True,offset=j.get('ini',0),duration=j.get('dur')); a=a/max(1e-6,np.abs(a).max())*.7
        q=gera(M,im,a,j.get('seed',0),j.get('passos',4),j.get('forca',1.0),guia=j.get('guia',1.0),gp=j.get('gp',9)); g=Grava(f"{o}/{j['n']}.tmp.mp4",w,h); [g(x) for x in q]; assert g.fecha()==0; os.replace(f"{o}/{j['n']}.tmp.mp4",f"{o}/{j['n']}.mp4")
        print(j['n'],q.shape,'%.0fs (x%.0f)'%(time.time()-t,(time.time()-t)/(len(q)/25)),flush=True)
    print('FALA_OK',flush=True)
