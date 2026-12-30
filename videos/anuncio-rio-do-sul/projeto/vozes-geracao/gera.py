import sys,time,torch,soundfile as sf,os,warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,os.path.dirname(__file__)); from falas import *
from qwen_tts import Qwen3TTSModel
out=sys.argv[1]; takes=int(sys.argv[2]); keys=sys.argv[3].split(',') if len(sys.argv)>3 and sys.argv[3]!='-' else list(FALAS); seed0=int(sys.argv[4]) if len(sys.argv)>4 else 0
os.makedirs(out,exist_ok=True); torch.set_num_threads(int(os.environ.get('NT','4')))
t=time.time(); m=Qwen3TTSModel.from_pretrained(os.path.dirname(__file__)+'/vd',device_map='cpu',dtype=torch.bfloat16); print('load',round(time.time()-t,1),flush=True)
jobs=[]
for k in keys:
    v,tx,ins=FALAS[k]
    vs=[v] if v else (['fotos','zap'] if k.endswith('2') else ['luz','design','fotos','codigo','zap','publicar','texto'])
    for vv in vs: jobs.append((k+('' if v else '_'+vv),tx,VOZ[vv]+' '+ins))
B=int(os.environ.get('B','8'))
for tk in range(seed0,seed0+takes):
    for i in range(0,len(jobs),B):
        b=jobs[i:i+B]; torch.manual_seed(1000*tk+i); t=time.time()
        w,sr=m.generate_voice_design(text=[x[1] for x in b],instruct=[x[2] for x in b],language=['Portuguese']*len(b),max_new_tokens=110,temperature=0.9,top_p=0.95)
        d=sum(len(x) for x in w)/sr
        for (n,_,_),x in zip(b,w): sf.write(f'{out}/{n}_t{tk}.wav',x,sr)
        print('take',tk,'lote',i,[n for n,_,_ in b],'audio %.1fs em %.1fs'%(d,time.time()-t),flush=True)
print('GERA_OK',flush=True)
