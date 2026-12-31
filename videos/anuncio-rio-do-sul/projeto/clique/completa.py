# foto da confeiteira completa e limpa: tira a grade, os rotulos em ingles e o braco que cobre o canto
import cv2,numpy as np
E=2; o=np.load('tela_sr.npy',mmap_mode='r'); o=cv2.resize(np.asarray(o).astype('f4')[...,::-1],(1200*E,1740*E),interpolation=cv2.INTER_AREA); b=cv2.resize(np.load('tela_in.npy')[...,::-1],(1200*E,1740*E),interpolation=cv2.INTER_CUBIC); T=np.clip(.72*o+.28*b,0,1); np.save('tela2x.npy',T.astype('f2'))
p=T[330*E:1530*E,150*E:1050*E].copy()                 # foto 3:4, 1800x2400; coordenadas abaixo em unidades de 900x1200
def tira_linha(p,a,b,mei,jan):
    a,b=np.array(a,'f4')*E,np.array(b,'f4')*E; ve=abs(b[1]-a[1])>abs(b[0]-a[0]); q=np.ascontiguousarray(p if ve else p.transpose(1,0,2)); (x0,y0),(x1,y1)=(a,b) if ve else (a[::-1],b[::-1]); n=int(abs(y1-y0)); yy=np.arange(n,dtype='f4')+min(y0,y1); xx=x0+(x1-x0)*(yy-y0)/(y1-y0); R=24; k=np.arange(-R,R+1,dtype='f4'); X=(xx[:,None]+k[None]).astype('f4'); Y=np.repeat(yy[:,None],len(k),1)
    rm=lambda X:cv2.remap(q,X.astype('f4'),Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    d=rm(X).mean(2); d=cv2.blur(d-cv2.GaussianBlur(d,(0,0),7),(1,jan)); c=cv2.blur((np.argmax(d[:,R-9:R+10],1)+R-9).astype('f4')[:,None],(1,jan)); t=rm(X+(c-R))
    e=t[:,R-mei-5:R-mei].mean(1,keepdims=True); f=t[:,R+mei+1:R+mei+6].mean(1,keepdims=True); w=np.clip((k+mei)/(2*mei),0,1)[None,:,None]; base=e*(1-w)+f*w; al=np.maximum(cv2.blur(((t-base)*(np.abs(k)<=mei)[None,:,None]).mean(2)/np.maximum(1-base.mean(2),.2),(1,jan)),0); cor=(al[...,None]*(1-base)).astype('f4')
    U,V=np.meshgrid(np.arange(q.shape[1],dtype='f4'),np.arange(q.shape[0],dtype='f4')); cx=np.interp(V[:,0],yy,xx+(c[:,0]-R))[:,None]; C=cv2.remap(cor,(U-cx+R).astype('f4'),(V-yy[0]).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0); q=np.clip(q-C,0,1); return np.ascontiguousarray(q if ve else q.transpose(1,0,2))
G=(((289,3),(306,900)),((593,3),(617,1190)),((3,391),(902,398)),((60,780),(900,797)))
for r in ((8,150),(8,60),(6,36)):
    for a,c in G: p=tira_linha(p,a,c,*r)
H,W=p.shape[:2]; u8=lambda x:(np.clip(x,0,1)*255+.5).astype('u1'); m=np.zeros((H,W),'u1'); ln=lambda a,b,e=8:cv2.line(m,(int(a[0]*E),int(a[1]*E)),(int(b[0]*E),int(b[1]*E)),255,e*E); cc=lambda x,y,r:cv2.circle(m,(int(x*E),int(y*E)),int(r*E),255,-1)
for x,y,sx,sy in ((331,638,1,1),(511,640,-1,1),(331,816,1,-1),(515,816,-1,-1)): ln((x,y),(x+sx*52,y),17); ln((x,y),(x,y+sy*50),17)
cc(555,729,14)
for a in np.arange(0,360,45): x,y=np.cos(np.radians(a)),np.sin(np.radians(a)); ln((555+x*14,729+y*14),(555+x*30,729+y*30),6)
p=cv2.inpaint(u8(p),m,5*E,cv2.INPAINT_TELEA).astype('f4')/255
# rotulo "Move further away." sobre fundo liso
m[:]=0; cv2.rectangle(m,(276*E,20*E),(606*E,80*E),255,-1); sm=cv2.inpaint(cv2.resize(u8(p),(W//4,H//4),interpolation=cv2.INTER_AREA),cv2.resize(m,(W//4,H//4)),8,cv2.INPAINT_NS); sm=cv2.resize(sm,(W,H),interpolation=cv2.INTER_CUBIC).astype('f4')/255; a=cv2.GaussianBlur(m.astype('f4')/255,(0,0),3)[...,None]; p=p*(1-a)+(sm+np.random.default_rng(1).normal(0,.004,(H,W,1)).astype('f4'))*a
# frente da forminha: rotulo e cubo saem; o rosa e a mesa sao refeitos a partir do que esta em volta
def enche(p,mk,q=4,r=9,modo=cv2.INPAINT_NS):
    a=cv2.inpaint(cv2.resize(u8(p),(W//q,H//q),interpolation=cv2.INTER_AREA),cv2.resize(mk,(W//q,H//q),interpolation=cv2.INTER_NEAREST),r,modo); return cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC).astype('f4')/255
suave=lambda k,s:cv2.GaussianBlur(k.astype('f4')/255,(0,0),s)[...,None]
fr=np.array([[258,872],[300,985],[333,1068],[372,1092],[410,1106],[462,1111],[510,1105],[552,1087],[590,1040],[612,975],[632,885]],'f4')*E; wm=np.zeros((H,W),'u1'); cv2.fillPoly(wm,[fr.astype('i4')],255)
al=np.zeros((H,W),'u1'); cv2.rectangle(al,(312*E,966*E),(606*E,1038*E),255,-1); cv2.rectangle(al,(408*E,1046*E),(536*E,1160*E),255,-1)
for x in (575,682,783,880): cv2.circle(al,(x*E,1107*E),33*E,255,-1)
mesa=enche(p,cv2.max(cv2.dilate(wm,np.ones((25,25),'u1')),al)); fora=255-cv2.erode(wm,np.ones((21,21),'u1')); q=p.copy(); cor=np.median(p[1036*E:1046*E,350*E:560*E].reshape(-1,3),0); 
g=cv2.cvtColor(p,cv2.COLOR_BGR2GRAY); sat=(p.max(2)-p.min(2))/np.maximum(p.max(2),1e-3); kn=((cv2.erode(wm,np.ones((15,15),'u1'))>0)&(al==0)&(sat>.26)).astype('f4'); kn[:968*E]=0; kn=cv2.erode(kn,np.ones((7,7),'u1'))[...,None]
# rosa da forminha: so os trechos limpos, espalhados com peso por distancia
z=lambda x:cv2.resize(x,(W//8,H//8),interpolation=cv2.INTER_AREA); num=den=0
for sg,w in ((4,1.),(9,.12),(22,.01)): num=num+w*cv2.GaussianBlur(z(p*kn),(0,0),sg*E/2); den=den+w*cv2.GaussianBlur(z(kn),(0,0),sg*E/2)
rosa=cv2.resize(num/np.maximum(den[...,None],1e-6),(W,H),interpolation=cv2.INTER_CUBIC)
for x,y in ((385,975),(523,974),(322,1011),(590,1009),(449,1047),(512,1086)):
    d=np.zeros((H,W),'u1'); cv2.ellipse(d,(int(x*E),int(y*E)),(int(19*E),int(10.5*E)),-4,0,360,255,-1,cv2.LINE_AA); d=suave(d,1.6*E)*.80; rosa=rosa*(1-d)+np.array([.50,.47,.45],'f4')*d
k=suave(wm,1.6*E); novo=mesa*(1-k)+rosa*k; novo=novo+cv2.GaussianBlur(np.random.default_rng(2).normal(0,.012,(H,W)).astype('f4'),(0,0),1.6)[...,None]; a=suave(al,3.2*E); p=p*(1-a)+novo*a
# canto coberto pelo braco: espelho do lado direito (mesma mesa, mesma forminha vermelha)
es=p[:,::-1].copy(); P=np.array([[-40,470],[14,560],[60,700],[125,800],[185,905],[262,1040],[330,1240],[-60,1260]],'f4')*E; k=np.zeros((H,W),'u1'); cv2.fillPoly(k,[P.astype('i4')],255); k=cv2.GaussianBlur(k.astype('f4')/255,(0,0),13*E); k=np.clip(k*1.25,0,1)[...,None]
ref=p[1000*E:1150*E,268*E:300*E].mean((0,1)); mi=es[1000*E:1150*E,268*E:300*E].mean((0,1)); es=es*np.clip(ref/mi,.7,1.4); p=p*(1-k)+es*k
np.save('foto2x.npy',p.astype('f2')); cv2.imwrite('v3.jpg',(np.clip(p[540*E:1200*E,180*E:700*E],0,1)**.62*255).astype('u1'),[1,92]); cv2.imwrite('v2.jpg',(np.clip(cv2.resize(p,(900,1200),interpolation=cv2.INTER_AREA),0,1)**.62*255).astype('u1'),[1,92])
# versoes: "bruta" (como a tela mostra) e "tratada" (luz e cor de foto pronta)
def trata(x,ev=3.0):
    x=np.clip(x,0,1)**2.2*np.array([1.0,.985,1.05],'f4')*ev; x=x*(1+x*.12)/(1+x*.52); g=np.clip(x,0,1)**(1/2.2); g=g+.20*(g*g*(3-2*g)-g); l=(g@np.array([.0722,.7152,.2126],'f4'))[...,None]; return np.clip(l+(g-l)*1.13,0,1)
c=p[2*E:1184*E,3*E:893*E]; c=cv2.resize(c,(1170,1560),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(c,(0,0),1.); c=np.clip(c+(c-b)*.45,0,1); cv2.imwrite('bruta.png',u8(c)); cv2.imwrite('tratada.png',u8(trata(c))); cv2.imwrite('tratada_v.jpg',cv2.resize(u8(trata(c)),(780,1040),interpolation=cv2.INTER_AREA),[1,92])
