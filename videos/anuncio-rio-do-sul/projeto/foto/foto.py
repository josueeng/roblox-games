# foto da confeiteira: tela retificada, sem as linhas da camera, com luz de foto pronta
import os
import cv2,numpy as np
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; H=np.load(S+'foto_H.npy'); K=600; o=np.load('sr.npy').astype('f4')[...,::-1]; b=cv2.resize(np.load('in.npy')[...,::-1],(o.shape[1],o.shape[0]),interpolation=cv2.INTER_CUBIC); o=.7*o+.3*b
A=np.array([[4,0,1.5],[0,4,1.5],[0,0,1.]])@H@np.diag([1/K,1/K,1.]); p=cv2.warpPerspective(o.astype('f4'),A,(3*K,4*K),flags=cv2.INTER_AREA|cv2.WARP_INVERSE_MAP).clip(0,1); 
def tira_linha(p,a,b,mei=8,jan=150):
    """remove o fio branco translucido da grade: mede o brilho extra ao longo do fio e desconta, sem borrar a foto"""
    a,b=np.array(a,'f4')*2,np.array(b,'f4')*2; ve=abs(b[1]-a[1])>abs(b[0]-a[0]); q=p if ve else p.transpose(1,0,2); (x0,y0),(x1,y1)=(a,b) if ve else (a[::-1],b[::-1]); n=int(abs(y1-y0)); yy=np.arange(n,dtype='f4')+min(y0,y1); xx=x0+(x1-x0)*(yy-y0)/(y1-y0); R=24
    k=np.arange(-R,R+1,dtype='f4'); X=(xx[:,None]+k[None]).astype('f4'); Y=np.repeat(yy[:,None],len(k),1); t=cv2.remap(q.copy(),X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    # centra o fio: procura o pico de brilho medio e refina a posicao aos poucos
    d=t.mean(2); d=d-cv2.GaussianBlur(d,(0,0),7); d=cv2.blur(d,(1,jan)); c=np.argmax(d[:,R-12:R+13],1)+R-12; c=cv2.GaussianBlur(cv2.medianBlur(c.astype('u1')[:,None],5).astype('f4'),(1,0),0,sigmaX=1,sigmaY=60) if False else cv2.blur(c.astype('f4')[:,None],(1,jan))
    X=X+(c-R); t=cv2.remap(q.copy(),X.astype('f4'),Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    e=t[:,R-mei-5:R-mei].mean(1,keepdims=True); f=t[:,R+mei+1:R+mei+6].mean(1,keepdims=True); w=np.clip((k+mei)/(2*mei),0,1)[None,:,None]; base=e*(1-w)+f*w; dif=(t-base)*(np.abs(k)<=mei)[None,:,None]; al=np.maximum(cv2.blur(dif.mean(2)/np.maximum(1-base.mean(2),.2),(1,jan)),0)
    cor=al[...,None]*(1-base)
    U,VV=np.meshgrid(np.arange(q.shape[1],dtype='f4'),np.arange(q.shape[0],dtype='f4')); sy=VV-yy[0]; cx=np.interp(VV[:,0],yy,xx+(c[:,0]-R))[:,None]; C=cv2.remap(cor.astype('f4'),(U-cx+R).astype('f4'),sy.astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
    if C.ndim==2: C=C[...,None]
    q=np.clip(q-C,0,1); return q if ve else q.transpose(1,0,2)
LG=(((290,4),(309,900)),((595,4),(616,1180)),((4,392),(896,400)),((150,787),(896,803)))
for r_ in ((8,150),(8,70),(6,40)):
    for a_,b_ in LG: p=np.ascontiguousarray(tira_linha(p,a_,b_,*r_))
u=(p*255).astype('u1'); m=np.zeros(u.shape[:2],'u1'); L=lambda a,b,e=11:cv2.line(m,tuple(int(2*v) for v in a),tuple(int(2*v) for v in b),255,e)
for x0,y0,sx,sy in ((328,640,1,1),(511,642,-1,1),(330,793,1,-1),(516,795,-1,-1)): L((x0,y0),(x0+sx*52,y0),20); L((x0,y0),(x0,y0+sy*50),20)
cv2.rectangle(m,(2*276,2*20),(2*612,2*84),255,-1); u=cv2.inpaint(u,m,9,cv2.INPAINT_NS); cv2.imwrite('limpa.png',u)
x=(u/255.).astype('f4')**2.2; x=x*np.array([1.02,.99,1.05],'f4')*3.3; x=x*(1+x*.12)/(1+x*.55); g=np.clip(x,0,1)**(1/2.2); g=g+.18*(g*g*(3-2*g)-g); l=(g@np.array([.0722,.7152,.2126],'f4'))[...,None]; g=np.clip(l+(g-l)*1.12,0,1)
cv2.imwrite('foto.png',(g*255+.5).astype('u1')); G=(g*255+.5).astype('u1'); R=lambda x0,y0,x1,y1:G[2*y0:2*y1,2*x0:2*x1]; cv2.imwrite('retrato.jpg',R(225,82,900,964),[1,95]); cv2.imwrite('capa.jpg',R(0,108,900,682),[1,95]); a=cv2.resize(R(225,82,900,964),(735,960)); b=cv2.resize(R(0,108,900,682),(960,612)); cv2.imwrite('foto_v.jpg',np.hstack([a,np.vstack([b,np.zeros((348,960,3),'u1')])]),[1,92])
