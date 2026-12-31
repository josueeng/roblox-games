# mesa viva: a faixa em que a mao coloca o bolinho vem da filmagem; o resto e a mesa limpa. saida 2x (x a partir de 1100)
import cv2,numpy as np,os,sys
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; D=S+'pedido/'; ga=np.load(D+'ganho.npy').astype('f4'); _p={}
def ss(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def base(k):
    if 'pl' not in _p:
        p=cv2.resize(cv2.imread(S+'mesa/placa.png'),(1640,2380),interpolation=cv2.INTER_AREA); _p['pl']=((p[...,::-1].astype('f4')/255)**2.2); x=np.arange(1640)[None]/2.; y=np.arange(2380)[:,None]/2.; yb=664+100*ss((x-440)/60); _p['w']=(ss((x-60)/60)*ss((y-190)/50)*ss((yb-y)/22)).astype('f4')[...,None]; b=_p['pl'][:2160]; _p['bx']=cv2.GaussianBlur(cv2.resize(b,(820,1080),interpolation=cv2.INTER_AREA),(0,0),40)
    i=(cv2.resize(cv2.imread(D+f'q/{k:04d}.png'),(1640,2160),interpolation=cv2.INTER_CUBIC)[...,::-1].astype('f4')/255)**2.2*ga[::-1]
    s=cv2.GaussianBlur(i,(0,0),1.6); i=np.clip(i+(i-s)*.55,0,1); o=_p['pl'].copy(); w=_p['w'][:2160]; o[:2160]=o[:2160]*(1-w)+i*w; return o
if __name__=='__main__':
    R=[]
    for k in (326,340,358,364,376): o=(base(k)[380:1480,330:1510]**(1/2.2)*255).astype('u1')[...,::-1]; R.append(cv2.resize(o,None,fx=.32,fy=.32,interpolation=cv2.INTER_AREA))
    cv2.imwrite('v.jpg',np.hstack(R),[1,92])
