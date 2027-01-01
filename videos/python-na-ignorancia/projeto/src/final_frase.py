# mede a entonação das últimas palavras de cada frase (sobe = soa como pergunta). uso: final_frase.py a.wav ...
import sys,json,librosa,numpy as np,os
for f in sys.argv[1:]:
    y,sr=librosa.load(f,sr=16000); w=json.load(open(f[:-4]+'.palavras.json')); p=librosa.yin(y,fmin=70,fmax=380,sr=sr,frame_length=1024,hop_length=160); r=librosa.feature.rms(y=y,frame_length=640,hop_length=160)[0][:len(p)]; p=p[:len(r)]; t=np.arange(len(p))/100; o=[]
    for x in w[-3:]:
        k=(t>=x[0])&(t<=x[1])&(r>r.max()*.10); q=p[k]
        o.append('%s %s'%(x[2],'>'.join('%.0f'%np.median(z) for z in np.array_split(q,4) if len(z))) if len(q)>3 else x[2]+' -')
    print(os.path.basename(f)[:-4].ljust(5),' | '.join(o))
