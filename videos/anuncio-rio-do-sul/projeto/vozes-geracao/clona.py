# Voz do narrador e dos personagens principais com timbre fixo (Qwen3-TTS Base, Apache 2.0). uso: clona.py SAIDA TOMADAS
import sys,time,torch,soundfile as sf,os,json,warnings; warnings.filterwarnings('ignore')
from qwen_tts import Qwen3TTSModel
D=os.path.dirname(os.path.abspath(__file__)); out=sys.argv[1]; tk=int(sys.argv[2]); s0=int(sys.argv[3]) if len(sys.argv)>3 else 0; J=json.load(open(D+'/clones.json')); os.makedirs(out,exist_ok=True); torch.set_num_threads(4)
so=sys.argv[4].split(',') if len(sys.argv)>4 else None
m=Qwen3TTSModel.from_pretrained(D+'/base',device_map='cpu',dtype=torch.bfloat16); P={}
for k,r in J['refs'].items(): P[k]=m.create_voice_clone_prompt(ref_audio=D+'/'+r[0],ref_text=r[1])[0]
L=[x for x in J['falas'] if so is None or x[0] in so]
for t in range(s0,s0+tk):
    for i in range(0,len(L),6):
        b=L[i:i+6]; torch.manual_seed(77*t+i); q=time.time(); w,sr=m.generate_voice_clone(text=[x[2] for x in b],language=['Portuguese']*len(b),voice_clone_prompt=[P[x[1]] for x in b],max_new_tokens=90,temperature=0.9,top_p=0.95)
        for x,y in zip(b,w): sf.write(f'{out}/{x[0]}_t{t}.wav',y,sr)
        print('t',t,[x[0] for x in b],'%.0fs'%(time.time()-q),flush=True)
print('CLONA_OK')
