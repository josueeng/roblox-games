# voz x trilha x efeitos em cada fala (LUFS com ponderacao K) + quanto o limitador trabalha
import numpy as np,json,sys; from scipy.io import wavfile; from scipy.signal import lfilter
SR=48000
def K(x):
    b1=[1.53512485958697,-2.69169618940638,1.19839281085285]; a1=[1,-1.69065929318241,.73248077421585]; b2=[1.,-2.,1.]; a2=[1,-1.99004745483398,.99007225036621]; return lfilter(b2,a2,lfilter(b1,a1,x,axis=0),axis=0)
L=lambda x:-.691+10*np.log10((x**2).mean(0).sum()+1e-12)
s={n:K(wavfile.read('audio/%s.wav'%n)[1].astype('f8')) for n in('voz','musica','efeitos','master')}
from tempo import *
print('%-18s %6s %6s %6s | voz-trilha voz-efeitos'%('fala','voz','trilha','efeit'))
for v in json.load(open('voz.json')):
    if 'pal' not in v: continue
    a,b=int(v['t0']*SR),int((v['t0']+v['dur'])*SR); r=[L(s[n][a:b]) for n in('voz','musica','efeitos')]; print('%-18s %6.1f %6.1f %6.1f | %5.1f %5.1f'%(v['k'],*r,r[0]-r[1],r[0]-r[2]))
print('\ncena      trilha efeitos  final'); [print('%-9s %6.1f %6.1f %6.1f'%(n,*[L(s[k][int(a*SR):int(b*SR)]) for k in('musica','efeitos','master')])) for n,(a,b) in CENA.items()]
r=wavfile.read('audio/bruto.wav')[1]; m=wavfile.read('audio/master.wav')[1]; print('\npico bruto %.2f | crista bruto %.1f dB, master %.1f dB'%(abs(r).max(),20*np.log10(abs(r).max()/np.sqrt((r**2).mean())),20*np.log10(abs(m).max()/np.sqrt((m**2).mean()))))
h=SR//20; q=[(abs(r[i:i+h]).max(),i/SR) for i in range(0,len(r)-h,h)]; print('maiores picos:',', '.join('%.2f@%.2f'%x for x in sorted(q,reverse=True)[:14]))
