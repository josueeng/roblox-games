# Fotos dos sites de exemplo geradas localmente (FLUX.2 klein 4B, Apache 2.0). Carrega texto e imagem em etapas para caber na RAM
import sys,os,gc,time,json,torch,warnings; warnings.filterwarnings('ignore')
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from diffusers import Flux2KleinPipeline
M=S+'/img/klein'; out=S+'/img/out'; os.makedirs(out,exist_ok=True); torch.set_num_threads(4)
P=json.load(open(S+'/film/fotos.json')); keys=sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1]!='-' else list(P); seeds=[int(x) for x in (sys.argv[2] if len(sys.argv)>2 else '0').split(',')]
emb=S+'/img/emb.pt'; E=torch.load(emb) if os.path.exists(emb) else {}
need=[k for k in keys if k not in E or E[k][2]!=P[k]['p']]
if need:
    t=time.time(); p=Flux2KleinPipeline.from_pretrained(M,transformer=None,vae=None,torch_dtype=torch.bfloat16); 
    with torch.no_grad():
        for k in need: a=p.encode_prompt(prompt=P[k]['p'],device='cpu'); E[k]=(a[0],a[1],P[k]['p'])
    torch.save(E,emb); del p; gc.collect(); print('texto ok %.0fs'%(time.time()-t),flush=True)
t=time.time(); p=Flux2KleinPipeline.from_pretrained(M,text_encoder=None,tokenizer=None,torch_dtype=torch.bfloat16); print('modelo %.0fs'%(time.time()-t),flush=True)
for k in keys:
    for sd in seeds:
        t=time.time(); w,h=P[k].get('wh',[768,768])
        im=p(prompt_embeds=E[k][0],width=w,height=h,num_inference_steps=4,guidance_scale=1.0,generator=torch.Generator().manual_seed(sd)).images[0]
        im.save(f'{out}/{k}_{sd}.png'); print(k,sd,'%.0fs'%(time.time()-t),flush=True)
print('FOTOS_OK',flush=True)
