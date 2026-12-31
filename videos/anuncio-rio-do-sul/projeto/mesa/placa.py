# placa final da mesa (regiao x 1100..1920 da filmagem, 4x): detalhe recuperado, objetos com texto em ingles retirados e borda de baixo estendida
import numpy as np,cv2
K=4; X0=1100
o=np.load('sr_out.npy').astype('f4'); b=cv2.resize(np.load('sr_in.npy'),(o.shape[1],o.shape[0]),interpolation=cv2.INTER_CUBIC); p=np.clip(.68*o+.32*b,0,1)[...,::-1].copy()   # BGR
lo=lambda x,s=60:cv2.GaussianBlur(x,(0,0),s)
def clona(p,x0,y0,x1,y1,dx,dy=0,pena=9,lados='edcb',dy0=0,fora=None):
    """cobre o retangulo (coordenadas da filmagem) com madeira vizinha; ganho suave tirado da moldura em volta"""
    a=[int(round(v*K)) for v in (x0-X0,y0,x1-X0,y1)]; H,W=p.shape[:2]; dx,dy=int(dx*K),int(dy*K); f=int(pena*K)
    s=p[a[1]+dy:a[3]+dy,a[0]+dx:a[2]+dx].copy(); d=p[a[1]:a[3],a[0]:a[2]]; h,w=d.shape[:2]
    Y,X=np.mgrid[0:h,0:w].astype('f4'); dist=np.full((h,w),1e9,'f4')
    for v,vale in ((X,a[0]>4),(w-1-X,a[2]<W-4),(Y,a[1]>4),(h-1-Y,a[3]<H-4)):
        if vale: dist=np.minimum(dist,v)
    m=np.clip(dist/f,0,1); m=m*m*(3-2*m)
    if fora is not None:      # nao cobre o objeto vizinho
        z=np.zeros((h,w),'f4'); cv2.fillPoly(z,[((np.array(fora,'f4')-[x0,y0])*K).astype('i4')],1.); m=m*(1-cv2.GaussianBlur(z,(0,0),5))
    m=m[...,None]
    # ganho: razao media em cada lado da moldura (onde nao ha objeto), interpolada pela distancia
    t=int(16*K); num=0.; den=0.
    for v,vale,sl in ((X,a[0]>4 and 'e' in lados,np.s_[:,:t]),(w-1-X,a[2]<W-4 and 'd' in lados,np.s_[int(dy0*K):,-t:]),(Y,a[1]>4 and 'c' in lados,np.s_[:t]),(h-1-Y,a[3]<H-4 and 'b' in lados,np.s_[-t:])):
        if vale: g=d[sl].mean((0,1))/s[sl].mean((0,1)); k=1/(v/h+.06)[...,None]; num=num+g*k; den=den+k
    ra=num/den
    p[a[1]:a[3],a[0]:a[2]]=d*(1-m)+np.clip(s*np.clip(ra,.6,1.5),0,1)*m
clona(p,1428,632,1556,762,119)               # coracao vermelho, no lugar do celular
clona(p,1100,0,1446,208,412,lados='bd',dy0=118,fora=[(1417,-20),(1417,18),(1449,94),(1520,94),(1520,-20)])               # cupcake e macaron com texto
clona(p,1300,1004,1452,1080,170)             # meia barra na borda de baixo
clona(p,1646,508,1680,538,-60)               # confeito solto
# borda de baixo: continua a madeira com linhas limpas
e=int(110*K); m=160; h=p.shape[0]; f=p[int(846*K):int(846*K)+e+m,int((1320-X0)*K):].copy(); L=int(220*K); z=np.concatenate([f[:,int(300*K):int(300*K)+L+200],f],1); c=np.linspace(0,1,200)[None,:,None]; j=z[:,:L+f.shape[1]].copy(); j[:,L:]=f; j[:,L:L+200]=z[:,L:L+200]*(1-c)+f[:,:200]*c; f=j[:,:p.shape[1]]
q=np.concatenate([p,np.zeros((e,)+p.shape[1:],'f4')]); w=np.linspace(0,1,m)[:,None,None]; w=w*w*(3-2*w); ga=lo(p[-m:],90).mean((0,1))/lo(f[:m],90).mean((0,1)); f=np.clip(f*ga,0,1)
q[h-m:h]=q[h-m:h]*(1-w)+f[:m]*w; q[h:]=f[m:m+e]
q=(np.clip(q,0,1)*255+.5).astype('u1'); cv2.imwrite('placa.png',q); cv2.imwrite('placa.jpg',cv2.resize(q,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),[1,92]); print(q.shape)
