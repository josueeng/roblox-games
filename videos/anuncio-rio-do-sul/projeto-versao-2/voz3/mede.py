# mede naturalidade de locucoes: transcricao, MOS, estetica, melodia da fala, pausas e sotaque (fonemas). uso: mede.py [--fon] a.wav ...
import sys,os,re,json,unicodedata,warnings; warnings.filterwarnings('ignore'); import numpy as np,soundfile as sf,librosa,torch
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); torch.set_num_threads(int(os.environ.get('T','2'))); torch.set_grad_enabled(False)
a=[x for x in sys.argv[1:] if not x.startswith('--')]; fon='--fon' in sys.argv; REF=os.environ.get('REF','')
from faster_whisper import WhisperModel; import distillmos
W=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=int(os.environ.get('T','2'))); M=distillmos.ConvTransformerSQAModel(); M.eval()
from audiobox_aesthetics.infer import AesPredictor,AXES_NAME; from audiobox_aesthetics.model.aes import AesMultiOutput,Normalize
class Pr(AesPredictor):
    def setup_model(s): s.device=torch.device('cpu'); m=AesMultiOutput.from_pretrained(S+'/ouvido/aes'); m.eval(); s.model=m; s.target_transform={k:Normalize(mean=m.target_transform[k]['mean'],std=m.target_transform[k]['std']) for k in AXES_NAME}
P=Pr(checkpoint_pth=None)
if fon:
    from transformers import Wav2Vec2ForCTC; F=Wav2Vec2ForCTC.from_pretrained(S+'/ouvido/fon').eval(); V={v:k for k,v in json.load(open(S+'/ouvido/fon/vocab.json')).items()}
R=[]
for p in a:
    x,sr=sf.read(p); x=x.mean(1) if x.ndim>1 else x; y=librosa.resample(x.astype('f4'),orig_sr=sr,target_sr=16000)
    seg,_=W.transcribe(y,language='pt',beam_size=5,word_timestamps=True,condition_on_previous_text=False); seg=list(seg); tx=' '.join(s.text.strip() for s in seg); ws=[w for s in seg for w in s.words]; cf=np.mean([w.probability for w in ws]) if ws else 0
    mos=float(M(torch.tensor(y)[None])[0]); r=P.forward([dict(path=torch.tensor(x[None].astype('f4')),sample_rate=sr)])[0]
    f0,vo,_=librosa.pyin(y,fmin=60,fmax=450,sr=16000,frame_length=1024,hop_length=160); f=f0[~np.isnan(f0)]; st=12*np.log2(f/np.median(f)) if len(f) else np.zeros(1)
    e=librosa.feature.rms(y=y,frame_length=400,hop_length=160)[0]; db=20*np.log10(e+1e-9); lim=db.max()-38; s=db<lim; i=0; pa=[]
    while i<len(s):
        if s[i]:
            j=i
            while j<len(s) and s[j]: j+=1
            if (j-i)>=12 and i>5 and j<len(s)-5: pa.append(round((j-i)*.01,2))
            i=j
        else: i+=1
    syl=len(re.findall(r'[aeiouáéíóúâêôãõà]+',tx.lower())); d=len(y)/16000-sum(pa)
    q=dict(n=os.path.basename(p)[:-4],mos=round(mos,2),PQ=round(r['PQ'],2),CE=round(r['CE'],2),conf=round(float(cf),3),dur=round(len(y)/16000,1),f0=int(np.median(f)) if len(f) else 0,mel=round(float(np.std(st)),2),amp=round(float(np.percentile(st,95)-np.percentile(st,5)),1),sil_s=round(syl/max(d,.1),2),pausas=pa,tx=tx)
    if fon:
        z=(y-y.mean())/(y.std()+1e-7); ids=F(torch.tensor(z)[None]).logits[0].argmax(-1).tolist(); o=[];l=-1
        for t in ids:
            if t!=l and t>3: o.append(V[t])
            l=t
        q['fon']=' '.join(o)
    R.append(q); print(json.dumps(q,ensure_ascii=False),flush=True)
print('MEDIDO')
