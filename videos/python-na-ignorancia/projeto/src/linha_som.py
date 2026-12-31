# desenha voz, música (o que sobra do mix) e efeitos na mesma régua. uso: linha_som.py N mix.wav saida.jpg   (rodar dentro de serie/)
import sys,json,numpy as np,cv2,soundfile as sf; sys.path.insert(0,'.'); import direcao
n=int(sys.argv[1]); y,sr=sf.read(sys.argv[2],dtype='float32',always_2d=True); y=y.mean(1); L=json.load(open(f'voz/a{n}/linha.json')); D=direcao.dirige(n,L); W=1900; T=len(y)/sr; X=lambda t:int(30+t/T*(W-60)); im=np.full((430,W,3),24,'u1')
def onda(z,y0,h,cor):
    m=len(z)//(W-60); e=np.abs(z[:m*(W-60)]).reshape(W-60,m).max(1); e=e/max(e.max(),1e-6)
    for i,a in enumerate(e): cv2.line(im,(30+i,int(y0-a*h)),(30+i,int(y0+a*h)),cor,1)
v=sum(sf.read(f'voz/a{n}/voz_{q}.wav',dtype='float32')[0][:len(y)] if True else 0 for q in ('SP',)); sv=v; onda(y,70,60,(200,200,200)); onda(v,190,45,(60,200,250))
j=sf.read(f'voz/a{n}/voz_J.wav',dtype='float32')[0][:len(y)]; onda(j,190,45,(220,200,60))
for a,b in D['musica']: cv2.rectangle(im,(X(a),250),(X(b),285),(120,170,60),-1)
cv2.putText(im,'mix',(4,20),0,.5,(255,)*3,1); cv2.putText(im,'voz: amarelo SP / azul J',(4,140),0,.5,(255,)*3,1); cv2.putText(im,'musica',(4,247),0,.5,(255,)*3,1)
k=0
for s in sorted(D['sons']):
    if s[1]=='tecla': cv2.line(im,(X(s[0]),296),(X(s[0]),306),(150,150,150),1); continue
    x=X(s[0]); cv2.line(im,(x,306),(x,322+22*(k%4)),(90,120,255),1); cv2.putText(im,f'{s[1]} {s[0]:.1f}',(x+3,328+22*(k%4)),0,.45,(140,170,255),1); k+=1
for t in range(0,int(T)+1,5): cv2.putText(im,str(t),(X(t)-6,424),0,.45,(180,)*3,1); cv2.line(im,(X(t),404),(X(t),410),(180,)*3,1)
cv2.imwrite(sys.argv[3],im,[1,90])
