# recupera o ataque das falas esticadas: processa com folga de silencio, alinha com a versao anterior por correlacao e grava voz2/ + voz2/deslocamento.json (s a adiantar)
import sys,types; m=types.ModuleType('faster_whisper'); m.WhisperModel=lambda *a,**k:None; sys.modules['faster_whisper']=m
from voz import *; from scipy.signal import fftconvolve
os.makedirs(H+'/voz2',exist_ok=True); D={}; LI=[(k,p,dur,st,db) for k,(q,p,dur,st,db) in E.items()]+[(f'{k}_{q}',p,dur,st,0) for k,(dur,L) in CORO.items() for q,p,st,at in L]+[('15_festa_'+q,p,None,st,db) for q,p,st,at,db in FESTA]
def bruto(p): # tomada com ate 45 ms reais antes do ataque
    x,sr=sf.read(TT+p+'.wav'); x=x if x.ndim==1 else x.mean(1); x=librosa.resample(x.astype('f8'),orig_sr=sr,target_sr=SR); x=np.pad(x,(int(.05*SR),0)); x=sosfiltfilt(butter(2,70,'high',fs=SR,output='sos'),x); e=np.sqrt(np.convolve(x**2,np.ones(480)/480,'same')); th=max(e.max()*10**(-36/20),1e-5); on=np.where(e>th)[0]; a=max(0,on[0]-int(.045*SR)); b=min(len(x),on[-1]+int(.05*SR)); y=x[a:b].copy(); n=int(.010*SR); y[:n]*=np.linspace(0,1,n)**2; m_=int(.04*SR); y[-m_:]*=np.linspace(1,0,m_)**1.5; return y,on[0]-a
for k,p,dur,st,db in LI:
    v=sf.read(H+f'/voz/{k}.wav')[0]; mexe=bool(dur) or bool(st)
    if not mexe: continue
    x0=apara(p); tp=len(x0)/SR/dur if dur else 1.; x,_=bruto(p); P_=int(.12*SR); xx=np.concatenate([np.zeros(P_),x,np.zeros(int(.03*SR))]); y=trata(xx,len(xx)/SR/tp if dur else None,st,db=db)
    env=lambda q:np.sqrt(np.convolve(q**2,np.hanning(481)/240,'same'))[::24]; n=len(v); A=env(np.pad(v,(0,2400))); B=env(np.pad(y,(0,n))); A0=A[:n//24]; best=(-9,0)
    for L_ in range(0,int(.32*SR)//24):
        b_=B[L_:L_+len(A0)]; r_=np.corrcoef(A0,b_)[0,1]; best=max(best,(r_,L_))
    lag=best[1]*24; g=np.sqrt((v**2).sum()/max((y[lag:lag+n]**2).sum(),1e-9)); y=y*g
    e=np.abs(y); i0=int(np.argmax(e>.0035)); a=max(0,min(i0-int(.002*SR),lag)); z=y[a:a+(lag-a)+len(v)].copy(); f=int(.004*SR); z[:f]*=np.linspace(0,1,f); f=int(.02*SR); z[-f:]*=np.linspace(1,0,f); D[k]=round((lag-a)/SR,4); r=best[0]; sf.write(H+f'/voz2/{k}.wav',z,SR,subtype='FLOAT'); print('%-20s ataque recuperado %.1f ms  semelhanca %.3f  borda %.4f -> %.4f'%(k,D[k]*1000,r,abs(v[:24]).max(),abs(z[:24]).max()))
json.dump(D,open(H+'/voz2/deslocamento.json','w'))
