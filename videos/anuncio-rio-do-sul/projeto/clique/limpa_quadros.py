# apaga os textos em ingles da tela, quadro a quadro, com a foto limpa ajustada a luz de cada quadro
import cv2,numpy as np,os
cv2.setNumThreads(4); F=np.load('quadros.npy'); H=np.load('H2.npy'); A=69; K=300; W_,H_=1200,1740; D=np.diag([1/K,1/K,1.])@np.array([[1,0,-150],[0,1,-330],[0,0,1.]]); os.makedirs('q',exist_ok=True)
P=np.zeros((H_,W_,3),'f4'); f=cv2.resize(np.load('foto2x.npy').astype('f4'),(900,1200),interpolation=cv2.INTER_AREA); P[330:1530,150:1050]=f
B=[(416,336,768,424),(462,1294,756,1366)]; B3=(438,1536,872,1606)
for k in range(70,113):
    G=H[k-A]@D; i=F[k-A].astype('f4')/255; R=cv2.warpPerspective(i,G,(W_,H_),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP); N=R.copy()
    J=(slice(480,900),slice(600,1040)); gk=[np.polyfit(P[J][...,c].ravel(),R[J][...,c].ravel(),1)[0] for c in range(3)]
    for x0,y0,x1,y1 in B:
        m=np.zeros((H_,W_),'u1'); m[y0-16:y1+16,x0-16:x1+16]=1; m[y0-2:y1+2,x0-2:x1+2]=0; m=m>0; q=np.zeros((H_,W_,3),'f4')
        for c in range(3): a=min(max(gk[c],0),1.3); r=R[...,c]-a*P[...,c]; lo=cv2.inpaint((np.clip(cv2.resize(r[y0-24:y1+24,x0-24:x1+24],None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)+.25,0,1)*255).astype('u1'),cv2.resize(((np.abs(np.arange(y1-y0+48)-(y1-y0+48)/2)<(y1-y0)/2+3)[:,None]&(np.abs(np.arange(x1-x0+48)-(x1-x0+48)/2)<(x1-x0)/2+3)[None]).astype('u1')*255,None,fx=.25,fy=.25,interpolation=cv2.INTER_NEAREST),5,cv2.INPAINT_NS); q[y0-24:y1+24,x0-24:x1+24,c]=a*P[y0-24:y1+24,x0-24:x1+24,c]+cv2.resize(lo,(x1-x0+48,y1-y0+48),interpolation=cv2.INTER_CUBIC).astype('f4')/255-.25
        w=np.zeros((H_,W_),'f4'); w[y0:y1,x0:x1]=1; w=cv2.GaussianBlur(w,(0,0),3)[...,None]; N=N*(1-w)+q*w
    x0,y0,x1,y1=B3; s=N[y0-20:y1+20,x0-20:x1+20]; u=(np.clip(s,0,1)*255).astype('u1'); g=u.max(2).astype('f4'); mk=(g-cv2.medianBlur(u.max(2),41)>9).astype('u1')*255; mk[:14]=0; mk[-10:]=0; mk=cv2.dilate(mk,np.ones((7,7),'u1')); s2=cv2.inpaint(u,mk,5,cv2.INPAINT_TELEA).astype('f4')/255; w=cv2.GaussianBlur(mk.astype('f4')/255,(0,0),1.2)[...,None]; N[y0-20:y1+20,x0-20:x1+20]=s*(1-w)+s2*w
    d=cv2.warpPerspective(N-R,G,(1920,1080),flags=cv2.INTER_LINEAR); o=np.clip(i+d,0,1); cv2.imwrite(f'q/{k:04d}.jpg',(o*255+.5).astype('u1'),[1,97])
ts=[73,85,97,100,103,106,107,108]; R=[]
for k in ts:
    j=cv2.imread(f'q/{k:04d}.jpg')[:,650:1257]; j=cv2.resize(j,(420,747),interpolation=cv2.INTER_AREA); R.append((np.clip((j/255.)**.72,0,1)*255).astype('u1'))
cv2.imwrite('q_v.jpg',np.vstack([np.hstack(R[:4]),np.hstack(R[4:])]),[1,88])
