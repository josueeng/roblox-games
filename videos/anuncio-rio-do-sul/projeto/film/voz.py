"""Falas finais: apara, ajusta ritmo, trata, mede cada palavra e gera a curva das bocas (voz.json)."""
import sys,os,json,subprocess as sp,numpy as np,soundfile as sf,librosa,re
from scipy.signal import butter,sosfiltfilt
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from tempo import *
TT=H+'/../tts/'; SR=48000; INI={k:t for k,_,t in FALA}
# chave: (tomada, duracao alvo ou None, semitons, ganho extra dB)
E={'01_luz_ei':('luz','t3/01_luz_ei_t2',2.36,0,0),'02_luz_equipe':('luz','t3/02_luz_equipe_t0',None,0,0),'04_design':('design','t3/04_design_t4',None,0,0),'05_texto':('texto','t1/05_texto_t1',1.74,-.6,0),'06_fotos':('fotos','t3/06_fotos_t2',1.86,1.4,0),
 '07_codigo':('codigo','t1/07_codigo_t0',None,0,0),'08_zap':('zap','t2/08_zap_t10',None,0,0),'09_publicar':('publicar','t2/09_publicar_t13',None,0,.5),'10_design_quanto':('design','t1/10_design_quanto_t3',None,0,0),'11_texto_300':('texto','t1/11_texto_300_t2',None,-.6,.5),
 '13_luz_regiao':('luz','t3/13_luz_regiao_t2',None,0,0),'14a_luz':('luz','t3/14a_luz_t4',None,0,0),'14b_luz':('luz','t3/14b_luz_t4',None,0,.5)}
CORO={'03_bora':(1.10,[('design','t1/03_bora_design_t2',0,0),('codigo','t1/03_bora_codigo_t3',0,.012),('publicar','t1/03_bora_publicar_t2',0,.004),('texto','t1/03_bora_texto_t0',-.6,.018),('zap','t2/03_bora2_zap_t14',0,.010),('fotos','t1/03_bora_zap_t1',3.2,.020)]),
 '12_so':(.60,[('publicar','t1/12_so_publicar_t2',0,0),('design','t1/12_so_design_t2',0,.012),('codigo','t1/12_so_codigo_t2',0,.022),('zap','t1/12_so_zap_t0',0,.008),('texto','t1/12_so_texto_t3',-.6,.030),('fotos','t1/12_so_fotos_t3',1.4,.016)])}
FESTA=[('codigo','t4/15_eba_codigo_t40',0,.62,-5),('design','t4/15_eba_design_t40',0,.70,-5.5),('fotos','t4/15_eba_fotos_t40',1.4,.56,-4),('texto','t4/15_eba_texto_t41',-.6,1.30,-2.5)]
def apara(p):
    x,sr=sf.read(TT+p+'.wav'); x=x if x.ndim==1 else x.mean(1); x=librosa.resample(x.astype('f8'),orig_sr=sr,target_sr=SR); x=sosfiltfilt(butter(2,70,'high',fs=SR,output='sos'),x); e=np.sqrt(np.convolve(x**2,np.ones(480)/480,'same')); th=max(e.max()*10**(-36/20),1e-5); on=np.where(e>th)[0]; a=max(0,on[0]-int(.012*SR)); b=min(len(x),on[-1]+int(.05*SR)); x=x[a:b].copy(); n=int(.006*SR); x[:n]*=np.linspace(0,1,n); m=int(.04*SR); x[-m:]*=np.linspace(1,0,m)**1.5; return x
def ff(x,af):
    sf.write('/dev/shm/_a.wav',x,SR,subtype='FLOAT'); r=sp.run(['ffmpeg','-y','-v','error','-i','/dev/shm/_a.wav','-af',af,'-ar',str(SR),'-ac','1','-c:a','pcm_f32le','/dev/shm/_b.wav'],capture_output=True,text=True); assert r.returncode==0,r.stderr; return sf.read('/dev/shm/_b.wav')[0]
def lufs(x):
    y=np.concatenate([x]*max(1,int(np.ceil(1.2*SR/len(x))))); sf.write('/dev/shm/_c.wav',y,SR,subtype='FLOAT'); r=sp.run(['ffmpeg','-hide_banner','-nostats','-i','/dev/shm/_c.wav','-filter_complex','ebur128','-f','null','-'],capture_output=True,text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1])
def trata(x,dur,st,alvo=-16.,db=0):
    tp=len(x)/SR/dur if dur else 1.; f=[]
    if abs(tp-1)>.004 or st: f.append('rubberband=tempo=%.4f:pitch=%.5f:formant=%s:pitchq=quality:transients=smooth'%(tp,2**(st/12),'preserved' if st<0 else 'shifted'))
    f+=['equalizer=f=230:t=q:w=1.0:g=-2','equalizer=f=3400:t=q:w=.9:g=2.2','treble=g=2.5:f=8500','deesser=i=.35:m=.5:f=.5','acompressor=threshold=-22dB:ratio=3.2:attack=5:release=80:knee=5','acompressor=threshold=-12dB:ratio=6:attack=1:release=50']
    y=ff(x,','.join(f)); y=y*10**((alvo+db-lufs(y))/20); return np.tanh(y*1.05)/1.05 if abs(y).max()>.9 else y
def curvas(x):
    b=sosfiltfilt(butter(2,[220,4200],'band',fs=SR,output='sos'),x); h=SR//60; n=len(x)//h+3; w=int(.028*SR); q=np.pad(b,(w,w+3*h)); e=np.array([np.sqrt((q[i*h+w-w//2:i*h+w+w//2]**2).mean()) for i in range(n)]); lo=sosfiltfilt(butter(2,[250,850],'band',fs=SR,output='sos'),x); hi=sosfiltfilt(butter(2,[950,3200],'band',fs=SR,output='sos'),x)
    g=lambda s:np.array([np.sqrt((np.pad(s,(w,w+3*h))[i*h+w-w:i*h+w+w]**2).mean())+1e-6 for i in range(n)]); r=np.log2(g(lo)/g(hi)); r=np.clip((r-.4)/2.4,0,1)
    e=np.clip(e/np.percentile(e,93),0,1.15)**.72; e=np.where(e<.10,0,e); e=np.concatenate([e[1:],[0]]); e=np.clip(.72*e+.28*np.convolve(np.pad(e,1,mode='edge'),[.25,.5,.25],'valid'),0,1); r=np.convolve(np.pad(r,1,mode='edge'),[.25,.5,.25],'valid'); return [round(float(v),3) for v in e],[round(float(v),3) for v in r]
from faster_whisper import WhisperModel; W=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=4)
def palavras(x,txt):
    y=librosa.resample(np.pad(x,(int(.2*SR),int(.3*SR))),orig_sr=SR,target_sr=16000).astype('f4'); s,_=W.transcribe(y,language='pt',beam_size=5,word_timestamps=True,condition_on_previous_text=False,initial_prompt=txt); w=[p for g in s for p in g.words]; return [(p.word.strip(),round(max(0,p.start-.2),3),round(min(len(x)/SR,p.end-.2),3)) for p in w]
if __name__=='__main__':
    sys.path.insert(0,TT); from falas import FALAS; J=[]; ok=1
    for k,(q,p,dur,st,db) in E.items():
        x=trata(apara(p),dur,st,db=db); sf.write(f'{H}/voz/{k}.wav',x,SR,subtype='FLOAT'); txt=FALAS[k][1]; n=len([w for w in re.sub(r'[^\w\s]',' ',txt).split()]); w=palavras(x,txt); e,r=curvas(x); 
        if len(w)!=n: ok=0; print('!!',k,'esperava',n,'achou',len(w))
        J.append(dict(k=k,q=q,t0=round(INI[k],4),dur=round(len(x)/SR,3),env=e,rnd=r,pal=[[a,b] for _,a,b in w])); print('%-17s %.2fs  %5.2f->%5.2f '%(k,len(x)/SR,INI[k],INI[k]+len(x)/SR),' '.join('%s@%.2f'%(a,b) for a,b,_ in w),flush=True)
    for k,(dur,L) in CORO.items():
        for i,(q,p,st,at) in enumerate(L):
            x=trata(apara(p),dur,st); n=f'{k}_{q}'; sf.write(f'{H}/voz/{n}.wav',x,SR,subtype='FLOAT'); e,r=curvas(x); d=dict(k=k if i==0 else n,q=q,t0=round(INI[k]+at,4),dur=round(len(x)/SR,3),env=e,rnd=r,arq=n)
            if i==0: w=palavras(x,'Bora construir!' if k=='03_bora' else 'Só?!'); d['pal']=[[a,b] for _,a,b in w]; print(k,w)
            J.append(d)
    tp=next(v for v in J if v['k']=='09_publicar'); ar=tp['t0']+tp['pal'][1][0]
    for q,p,st,at,db in FESTA: x=trata(apara(p),None,st,db=db); n='15_festa_'+q; sf.write(f'{H}/voz/{n}.wav',x,SR,subtype='FLOAT'); e,r=curvas(x); J.append(dict(k=n,q=q,t0=round(ar+at,4),dur=round(len(x)/SR,3),env=e,rnd=r,arq=n)); print(n,'%.2f->%.2f'%(ar+at,ar+at+len(x)/SR))
    json.dump(J,open(H+'/voz.json','w')); print('VOZ_OK' if ok else 'VOZ_COM_AVISO',len(J))
