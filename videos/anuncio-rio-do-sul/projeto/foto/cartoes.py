# fotos dos produtos do site, tiradas da mesma mesa: bolo, cupcake, macaron, biscoito
import sys
import cv2,numpy as np,subprocess,os
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; m=np.clip(np.load(S+'mesa/media.npy'),0,1)**(1/2.2)     # 2x, BGR
def quadro(c,t): v=cv2.VideoCapture(S+'clipes/'+c); v.set(1,round(t*24)); return v.read()[1].astype('f4')/255
sw=quadro('sweet-treats-for-valentines-day-ezegq48fob.mp4',3.)
R=dict(bolo=(sw,(330,150,1150,970),1),cupcake=(sw,(1590,430,1920,760),1),macaron=(m,(1176,508,1410,742),2),biscoito=(m,(30,832,276,1078),2))
for k,(im,(x0,y0,x1,y1),e) in R.items():
    c=im[y0*e:y1*e,x0*e:x1*e]; w=min(c.shape[1],430); c=cv2.resize(c,(w,w),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(c,(0,0),1.); np.save(f'c_{k}.npy',np.clip(c+(c-b)*.5,0,1)[...,::-1].copy())
    subprocess.run([sys.executable,S+'mesa/sr.py',f'c_{k}.npy',f's_{k}.npy'],env={**os.environ,'T':'2','DN':'.7'},check=True,stdout=subprocess.DEVNULL)
    s=np.load(f's_{k}.npy').astype('f4')[...,::-1]; s=.7*cv2.resize(s,(720,720),interpolation=cv2.INTER_AREA)+.3*cv2.resize(np.load(f'c_{k}.npy')[...,::-1],(720,720),interpolation=cv2.INTER_CUBIC)
    x=np.clip(s,0,1)**2.2*np.array([.95,1.,1.05])*(1.75 if k in('macaron','biscoito') else 1.6); x=x*(1+x*.12)/(1+x*.42); g=np.clip(x,0,1)**(1/2.2); g=g+.16*(g*g*(3-2*g)-g); l=(g@np.array([.0722,.7152,.2126]))[...,None]; g=np.clip(l+(g-l)*1.14,0,1); cv2.imwrite(k+'.jpg',(g*255).astype('u1'),[1,94])
cv2.imwrite('cartoes_v.jpg',np.hstack([cv2.resize(cv2.imread(k+'.jpg'),(420,420)) for k in R]))
