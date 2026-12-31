# formatos compactos: 3D e luz em curva logaritmica (ocupam pouco e nao perdem os escuros)
import numpy as np
K=200.; M=np.log1p(K*8.)
def poe(x): return np.round(np.log1p(K*np.clip(x,0,8.))/M*255).astype('u1')
def tira(b): return np.expm1(b.astype('f4')/255*M)/K
def le(f):
    z=np.load(f); a=z['a']; y,x=z['yx']; o=np.zeros((*z['hw'],4),'f4')
    if a.dtype==np.uint8: c=np.empty(a.shape,'f4'); c[...,:3]=tira(a[...,:3]); c[...,3]=a[...,3]/255.; a=c
    o[y:y+a.shape[0],x:x+a.shape[1]]=a.astype('f4'); return o
def luz(f):
    if f.endswith('.npy'): return np.load(f).astype('f4')
    return (np.expm1(np.load(f)['a'].astype('f4')/4095*np.log1p(3000.))/50).astype('f4')
