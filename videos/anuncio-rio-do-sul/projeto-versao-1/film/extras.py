# texturas feitas em Python: arco-iris do prisma na parede clara (modo multiplicar) e fundo do site sem o rascunho do titulo
import numpy as np,cv2,os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
W,H=1500,560; r=np.random.default_rng(6)
v=np.linspace(0,1,H)[:,None]*np.ones((1,W)); u=np.linspace(0,1,W)[None]*np.ones((H,1))
borda=.035*np.sin(u*7.3+1)+.02*np.sin(u*17.1); w=v+borda*(1-u*.4)
x=np.clip((w-.16)/.68,0,1)
pts=[0,.14,.30,.44,.58,.76,.90,1.]; C=np.array([[1,.20,.22],[1,.45,.12],[1,.83,.18],[.40,.86,.36],[.20,.80,.84],[.26,.48,1.],[.52,.32,1.],[.72,.36,.98]])
c=np.stack([np.interp(x,pts,C[:,i]) for i in range(3)],-1)
ss=lambda a:np.clip(a,0,1)**2*(3-2*np.clip(a,0,1))
m=ss((w-.05)/.17)*ss((.95-w)/.17)*ss(u/.34)*ss((1-u)/.26)
f=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype('f4'),(0,0),sigmaX=90,sigmaY=5); f=f/f.std(); f2=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype('f4'),(0,0),sigmaX=160,sigmaY=22); f2/=f2.std()
m=m*np.clip(.62+.13*f+.12*f2,.25,1.); o=1-(1-c)*m[...,None]*.80
cv2.imwrite('tex/arco.png',cv2.GaussianBlur((np.clip(o,0,1)*255).astype('u1'),(0,0),1.6)[...,::-1])
im=cv2.imread('tex/p_bg.png',cv2.IMREAD_UNCHANGED); s=im.shape[1]/390; o=im.copy(); o[int(63*s):int(251*s),:]=im[300,6]; cv2.imwrite('tex/p_bg2.png',o); print('extras ok')
