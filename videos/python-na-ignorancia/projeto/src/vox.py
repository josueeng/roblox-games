# VoxCPM2 (Apache 2.0) na CPU em bf16. uso: vox.py jobs.json saida/
import sys,os,json,time,warnings; warnings.filterwarnings('ignore'); import torch,numpy as np,soundfile as sf
torch.set_num_threads(int(os.environ.get('T','4'))); torch.set_grad_enabled(False)
import voxcpm.model.utils as U, voxcpm.model.voxcpm2 as M2
if os.environ.get('BF','1')=='1':
    f=lambda dev,dt:'bfloat16'
    U.pick_runtime_dtype=f; M2.pick_runtime_dtype=f
from voxcpm import VoxCPM
t=time.time(); m=VoxCPM.from_pretrained(os.environ.get('VOX','/tmp/claude-0/s/656662862081/scratchpad/voz3/vox'),load_denoiser=False,optimize=False,device='cpu'); sr=m.tts_model.sample_rate; print('carregou %.0fs sr %d'%(time.time()-t,sr),flush=True)
J=json.load(open(sys.argv[1])); o=sys.argv[2]; os.makedirs(o,exist_ok=True)
for j in J:
    p=f"{o}/{j['n']}.wav"
    if os.path.exists(p): continue
    torch.manual_seed(j.get('seed',0)); np.random.seed(j.get('seed',0)); t=time.time()
    k={a:j[a] for a in ('reference_wav_path','prompt_wav_path','prompt_text') if a in j}
    try: w=m.generate(text=j['t'],cfg_value=j.get('cfg',2.0),inference_timesteps=j.get('steps',10),**k)
    except Exception as e: print(j['n'],'ERRO',type(e).__name__,str(e)[:300],flush=True); continue
    sf.write(p,w,sr); d=len(w)/sr; print('%s %.1fs de audio em %.0fs (x%.1f)'%(j['n'],d,time.time()-t,(time.time()-t)/max(d,.1)),flush=True)
print("VOX_OK")
