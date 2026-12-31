# fotos do site tiradas dos proprios clipes: escolhe o quadro mais nitido perto do tempo pedido e revela claro e limpo
import cv2,numpy as np,os
C=os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/clipes/'; O=os.path.dirname(os.path.abspath(__file__))+'/f/'; os.makedirs(O,exist_ok=True)
def pega(s,t,d=.5):
    c=cv2.VideoCapture(C+s+'.mp4'); f=c.get(5); a=int((t-d)*f); c.set(1,max(a,0)); b=None
    for _ in range(int(2*d*f)):
        ok,i=c.read()
        if not ok: break
        n=cv2.Laplacian(cv2.cvtColor(i,6),cv2.CV_32F).var()
        if b is None or n>b[0]: b=(n,i)
    return b[1]
def revela(i,ev=.35,sat=1.12,wb=(1,1,1),gama=.86):
    x=(i[...,::-1].astype('f4')/255)**2.2*2**ev*np.array(wb,'f4'); x=x*(1+x*.12)/(1+x*.28); x=np.clip(x,0,1)**(gama/2.2); g=x@np.array([.2126,.7152,.0722],'f4'); x=g[...,None]+(x-g[...,None])*sat; x=np.clip(x,0,1); b=cv2.GaussianBlur(x,(0,0),1.6); return np.clip(x+(x-b)*.35,0,1)
L={'hero':('putting-frosting-on-cupcakes-pi0pedcram',13.8,.8,1.10,(1.04,1,.98)),'bolo':('decorating-a-cake-ru8ds0zbis',13.9,.95,1.05,(1.05,1,.97)),'cup':('decorating-cupcakes-with-frosting-xpniryhjeo',9.1,.7,1.08,(1.05,1,.96)),'bisc':('festive-desserts-for-valentines-day-nzfrb2ksfd',8.6,.8,1.05,(1.05,1,.97)),'conf':('decorating-cupcakes-with-sprinkles-9qntiw8kom',12.5,.8,1.05,(1.05,1,.97)),'mesa':('valentines-day-cakes-on-a-table-d4qybzbz49',21.4,.35,1.0,(1,1,1))}
r=[]
for k,(s,t,ev,sa,wb) in L.items():
    x=revela(pega(s,t),ev,sa,wb); y=(x[...,::-1]*255).astype('u1'); cv2.imwrite(O+k+'.jpg',y,[1,95]); r.append(cv2.resize(y,(700,394),interpolation=cv2.INTER_AREA))
cv2.imwrite(O+'../fotos.jpg',np.vstack([np.hstack(r[i:i+3]) for i in(0,3)]),[1,90])
