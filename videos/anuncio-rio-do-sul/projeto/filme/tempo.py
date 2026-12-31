# locucao em tomada unica (nenhuma emenda entre frases, so uma respiracao um pouco maior antes de "Pronto") e marcos do video
# uso: tempo.py  -> voz.wav (48 kHz) e tempo.json
import os
import json,numpy as np,soundfile as sf,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/mesa')
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; x,SR=sf.read(S+'voz/b1.wav'); W=json.load(open(S+'voz/b1.palavras.json'))
INI,ENT=.77,.32                    # inicio real da fala na gravacao e no video
RESP=[(13.40,.25)]                 # respiracoes alongadas: (instante na gravacao, segundos a mais), sempre no meio de um silencio
v=lambda t:t-INI+ENT+sum(d for a,d in RESP if t>a)
FIM=28.0
o=np.zeros(int((FIM+.5)*SR)); p=0
cortes=[INI-.05]+[a for a,_ in RESP]+[25.98]
for a,b in zip(cortes,cortes[1:]):
    y=x[int(a*SR):int(b*SR)].copy(); f=int(.012*SR); y[:f]*=np.linspace(0,1,f); y[-f:]*=np.linspace(1,0,f); k=int(round(v(a+1e-6 if a!=cortes[0] else a)*SR)); o[k:k+len(y)]+=y
sf.write('voz.wav',o[:int(FIM*SR)],SR,subtype='FLOAT')
# palavras no tempo do video; depois de pausa vale o inicio medido no som
real={'Quem':.77,'Por':3.79,'Enquanto':7.45,'Pronto,':13.71,'Tudo':18.31,'Chame':23.68}
P=[]
for a,b,w,_ in W:
    if w in real and a<real[w]: a=real[w]
    P.append([round(v(a),3),w])
q=lambda s,k=0:[t for t,w in P if w.lower().strip('.,!?')==s][k]
T=dict(fim=FIM,foto=1.5,mesa=3.0,luz=3.10,prisma=q('vários')-.02,merg=5.2,faz=6.75,design=q('enquanto')-.05,texto=round(v(9.22)-.08,3),fotos=round(v(10.76)-.08,3),codigo=round(v(12.27)-.08,3),pronto=round(v(13.71),3),mao=13.5,sorriso=15.0,pedido=17.5,preco=19.0,marca=round(v(22.34)-.12,3),chame=round(v(23.68)-.08,3))
T['clique']=2.625; T['publica']=round(v(12.98),3); T['toque']=14.5; T['msg']=round(v(16.29)-.05,3); T['cidade']=round(v(20.55)-.05,3); T['valor']=round(q('300')-.06,3)
T.update(cai=17.60,pousa=18.00,foco=18.46,fala1a=.27,fala1b=round(q('merece')-.06,3),fala2a=round(q('vários')-.05,3),fala2b=round(q('constroem')-.06,3),fala2c=5.02,fala3a=13.80,fala3b=round(q('gosta')-.06,3),fala3c=round(q('pelo')-.22,3),fala4a=18.36,fala4b=18.50)
T['pal']=P
json.dump(T,open('tempo.json','w'),indent=1,ensure_ascii=False)
print({k:round(x,2) for k,x in T.items() if k!='pal'}); print(' '.join('%.2f:%s'%(t,w) for t,w in P))
