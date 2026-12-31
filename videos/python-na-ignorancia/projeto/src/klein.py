# Imagens com FLUX.2 klein 4B (Apache 2.0) na CPU. uso: klein.py jobs.json saida/   job: {n,p,wh,seed,ref:[...]}
import sys,os,gc,time,json,torch,warnings; warnings.filterwarnings('ignore')
from PIL import Image
from diffusers import Flux2KleinPipeline
S='/tmp/claude-0/s/656662862081/scratchpad'; M=S+'/img/klein'; J=json.load(open(sys.argv[1])); o=sys.argv[2]; os.makedirs(o,exist_ok=True); torch.set_num_threads(int(os.environ.get('T','4')))
J=[j for j in J if not os.path.exists(f"{o}/{j['n']}.png")]
if not J: print('KLEIN_OK nada'); sys.exit()
emb=S+'/prof/img/emb.pt'; E=torch.load(emb) if os.path.exists(emb) else {}
need=sorted({j['p'] for j in J if j['p'] not in E})
if need:
    t=time.time(); p=Flux2KleinPipeline.from_pretrained(M,transformer=None,vae=None,torch_dtype=torch.bfloat16)
    with torch.no_grad():
        for k in need: E[k]=p.encode_prompt(prompt=k,device='cpu')[0]
    torch.save(E,emb); del p; gc.collect(); print('texto %.0fs'%(time.time()-t),flush=True)
p=Flux2KleinPipeline.from_pretrained(M,text_encoder=None,tokenizer=None,torch_dtype=torch.bfloat16); p.set_progress_bar_config(disable=True)
for j in J:
    t=time.time(); w,h=j.get('wh',[720,1280]); k={}
    if j.get('ref'): k['image']=[Image.open(r).convert('RGB') for r in j['ref']]
    im=p(prompt_embeds=E[j['p']],width=w,height=h,num_inference_steps=j.get('steps',4),guidance_scale=1.0,generator=torch.Generator().manual_seed(j.get('seed',0)),**k).images[0]
    im.save(f"{o}/{j['n']}.png"); print(j['n'],im.size,'%.0fs'%(time.time()-t),flush=True)
print('KLEIN_OK',flush=True)
