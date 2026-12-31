# mapa da luz na mesa (prisma 2D fisico), com area maior no rumo do celular e sem o reflexo fraco da face de entrada
import os
import sys,types,numpy as np
_f=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/cena/luz2d.py'; _s=open(_f).read(); assert ',.055,0,ext=fora' in _s
luz2d=types.ModuleType('luz2d_mesa'); exec(compile(_s.replace(',.055,0,ext=fora',',.012,0,ext=fora').split("if __name__=='__main__':")[0],_f,'exec'),luz2d.__dict__)
luz2d.EXT=(-22.,12.,-17.,29.)
def mapa(desl,px=40,disp=1.2): return luz2d.mapa(desl,px=px,disp=disp).astype('f4')     # linha 0 = y maximo
S0=-4.6
def desl(t,T):                                       # a fresta de sol desliza pela mesa e encontra o prisma
    x=min(max((t-T['luz'])/(T['prisma']+.10-T['luz']),0.),1.); return S0*(1-x*x*(3-2*x))
def coords(px,h,w):                                  # pixel do mapa -> mesa (cm)
    import geo as g; A=g.m2t()@np.array([[1/px,0,luz2d.EXT[0]+.5/px],[0,-1/px,luz2d.EXT[3]-.5/px],[0,0,1.]]); X,Y=np.meshgrid(np.arange(w),np.arange(h)); return A[0,0]*X+A[0,1]*Y+A[0,2],A[1,0]*X+A[1,1]*Y+A[1,2]
_bl={}
def bloqueio(h,w):                                   # sombra do celular: a luz colorida termina na borda de cima dele
    if (h,w) not in _bl:
        import geo as g; px=w/34.; X,Y=coords(px,h,w); a=g.EIX; s=-((X-g.CE[0])*np.cos(a)+(Y-g.CE[1])*np.sin(a)); v=-(X-g.CE[0])*np.sin(a)+(Y-g.CE[1])*np.cos(a)      # s cresce do prisma para o pe do celular
        r=g.FR; av=np.abs(v); topo=-g.FL/2+np.where(av>g.FW/2-r,r-np.sqrt(np.maximum(r*r-(av-(g.FW/2-r))**2,0)),0.); d=np.minimum(s-topo,(g.FW/2-av)); m=1-np.clip(d/.10+.5,0,1); lado=(av>=g.FW/2-.05)&(s>-g.FL/2); m=np.where(lado,m*np.exp(-np.maximum(s+g.FL/2,0)/1.1)*np.clip(1-(s+g.FL/2)/5,0,1),m); _bl[h,w]=m.astype('f4')[...,None]
    return _bl[h,w]
def le(f):
    import exr; m=exr.luz(f); return m*bloqueio(*m.shape[:2])
