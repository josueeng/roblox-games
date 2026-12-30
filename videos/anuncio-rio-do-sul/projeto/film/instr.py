"""Instrumentos e efeitos sintetizados (numpy + numba), 48 kHz."""
import numpy as np, math
from scipy.signal import butter,sosfilt,fftconvolve,sosfiltfilt
from numba import njit
SR=48000; TAU=2*np.pi; RNG=np.random.default_rng(11)
def tt(d): return np.arange(int(d*SR))/SR
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,min(hi,SR*.49)],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def noise(d): return RNG.normal(0,1,int(d*SR))
def fade(x,a=.002,b=.01):
    n=len(x); i=min(n,int(a*SR)); j=min(n,int(b*SR)); x=x.copy()
    if i: x[:i]*=np.linspace(0,1,i)
    if j: x[-j:]*=np.linspace(1,0,j)
    return x
def norm(x,p=1.): return x*(p/(np.abs(x).max()+1e-9))
def nota(n):
    b={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}[n[0]]; r=n[1:]; 
    if r[0]=='#': b+=1; r=r[1:]
    elif r[0]=='b': b-=1; r=r[1:]
    return 440*2**((b+12*(int(r)+1)-69)/12)
@njit(cache=True)
def _ks(ex,N,fr,g,b,n):
    y=np.zeros(n); buf=ex.copy(); i=0; z=0.0; ap=0.0; px=0.0; c=(1-fr)/(1+fr)
    for k in range(n):
        v=buf[i]; z=(1-b)*v+b*z; w=g*z; a=c*w+px-c*ap; px=w; ap=a; y[k]=v; buf[i]=a; i+=1
        if i>=N: i=0
    return y
def pizz(f,d=.6,v=1.,br=.45,dec=.35):
    P=SR/f; N=int(P-.5); fr=P-.5-N; fr=min(max(fr,.05),.95); ex=lp(RNG.normal(0,1,N),min(9000,1200+6*f)*(.5+br)); ex-=ex.mean(); ex=norm(ex); g=10**(-3/(f*dec*3.2)); y=_ks(ex,N,fr,min(g,.9992),.18+.35*(1-br),int(d*SR)); b=y+.5*bp(y,240,420)+.35*bp(y,620,900); return fade(norm(b)*v,.0005,.05)
def modal(f,ps,d,v=1.,atk=.0007): 
    t=tt(d); y=sum(a*np.sin(TAU*f*r*t+i)*np.exp(-t/dc) for i,(r,a,dc) in enumerate(ps) if f*r<SR*.45); return fade(y*v*np.minimum(1,t/atk),0,.02)
def marimba(f,v=1.,d=.7): k=(330/f)**.45; m=noise(.012)*np.exp(-tt(.012)/.003); y=modal(f,[(1,1,.32*k),(3.92,.28,.07*k),(9.6,.08,.025)],d); y[:len(m)]+=lp(m,2600)*.10; return y*v
def glock(f,v=1.,d=1.4): return modal(f,[(1,1,.55),(2.756,.35,.26),(5.404,.16,.12),(8.933,.07,.06)],d)*v
def kick(v=1.,f0=46,d=.34): t=tt(d); f=f0+(185-f0)*np.exp(-t/.022); y=np.sin(TAU*np.cumsum(f)/SR)*np.exp(-t/.13); y[:200]+=lp(noise(200/SR),5000)*np.linspace(.4,0,200); return fade(np.tanh(1.7*y)*.8*v,.0003,.04)
def clap(v=1.):
    y=np.zeros(int(.26*SR)); 
    for o,a in((0,.6),(.010,.75),(.021,.8),(.031,1.)): n=noise(.20)*np.exp(-tt(.20)/(.006 if o<.03 else .055)); i=int(o*SR); y[i:i+len(n)]+=a*n
    return fade(norm(bp(y,850,4200)+.25*hp(y,5000))*v*.8,.0003,.03)
def snap(v=1.): n=noise(.10); t=tt(.10); y=bp(n,1500,2900,3)*np.exp(-t/.011)+.6*bp(n,3200,6000)*np.exp(-t/.006)+.12*bp(n,900,3500)*np.exp(-t/.03); return fade(norm(y)*v,.0002,.02)
def hat(v=1.,dc=.030): d=max(.06,dc*5); t=tt(d); y=hp(noise(d),7200,3)*np.exp(-t/dc)+.12*hp(np.sign(np.sin(TAU*5230*t))+np.sign(np.sin(TAU*7410*t)),7000)*np.exp(-t/(dc*.6)); return fade(norm(y)*v*.6,.0003,.01)
def shaker(v=1.): t=tt(.09); return fade(norm(bp(noise(.09),4500,11000)*np.minimum(1,t/.014)*np.exp(-t/.022))*v*.5)
def crash(v=1.,d=1.9): t=tt(d); y=hp(noise(d),3200)*np.exp(-t/.50)+.5*bp(noise(d),5000,13000)*np.exp(-t/.8); return fade(norm(y)*v*.6,.001,.2)
def tom(f,v=1.,d=.4): t=tt(d); ph=np.cumsum(f*(1+.55*np.exp(-t/.03)))/SR; y=np.sin(TAU*ph)*np.exp(-t/.13)+.2*lp(noise(d),1800)*np.exp(-t/.02); return fade(np.tanh(1.3*y)*v,.0004,.05)
def baixo(f,d,v=1.,br=1.): 
    t=tt(d+.06); y=np.zeros_like(t)
    for h in range(1,15):
        if f*h>6000: break
        y+=np.sin(TAU*f*h*t+.3*h)/h**.9*np.exp(-t*(1.2+h*2.6/br))
    y+=.7*np.sin(TAU*f*t)*np.exp(-t/.9); e=np.where(t<d,1,np.exp(-(t-d)/.018)); return fade(np.tanh(1.25*y*e)*.62*v,.0015,.02)
def metais(fs,d,v=1.,br=2600):
    t=tt(d+.12); y=np.zeros_like(t)
    for f in fs:
        for dt in(-.0035,.0025): 
            f_=f*(1+dt); H=np.arange(1,int(min(9000,SR*.4)/f_)+1); env=1-np.exp(-t/.018)
            for h in H[:22]: y+=np.sin(TAU*f_*h*t+h*1.7)/h*np.exp(-(f_*h)/(br*(.35+.65*env*np.exp(-t/.35))+1))
    e=np.minimum(1,t/.012)*np.where(t<d,1,np.exp(-(t-d)/.035)); return fade(np.tanh(.7*y/len(fs)**.5)*e*v,.001,.03)
def pad(fs,d,v=1.,cor=1500,a=.12,r=.35):
    t=tt(d+r); L=np.zeros_like(t); R=np.zeros_like(t)
    for f in fs:
        for q,dt in enumerate((-.006,-.002,.0025,.0065)):
            f_=f*(1+dt); ph=RNG.uniform(0,TAU); s=np.zeros_like(t)
            for h in range(1,13):
                if f_*h>8000: break
                s+=np.sin(TAU*f_*h*t+ph*h)/h*math.exp(-f_*h/cor)
            p=.2+.2*q; L+=s*(1-p); R+=s*p
    e=np.minimum(1,t/a)*np.where(t<d,1,np.exp(-(t-d)/(r/4))); return np.stack([L,R],1)*e[:,None]*v/len(fs)
def assobio(ns,B,v=1.,vib=.0075):
    """ns: (inicio, duracao, freq) em tempos; linha continua com portamento"""
    D=max(a+b for a,b,_ in ns)*B+.12; t=tt(D); f=np.zeros_like(t); e=np.zeros_like(t); on=np.zeros_like(t)
    for k,(a,b,fr) in enumerate(ns):
        i=int(a*B*SR); j=int((a+b)*B*SR); f[i:]=fr; g=np.minimum(1,np.arange(j-i)/(.020*SR))*np.minimum(1,(np.arange(j-i)[::-1])/(.030*SR)); e[i:j]=np.maximum(e[i:j],g*(.86+.14*np.exp(-np.arange(j-i)/(.09*SR)))); on[i:j]=np.arange(j-i)/SR
    f[f==0]=ns[0][2]; k=np.exp(-1/(.011*SR)); 
    from scipy.signal import lfilter
    f=lfilter([1-k],[1,-k],f-f[0])+f[0]; e=lfilter([1-.996],[1,-.996],e); f*=1+vib*np.sin(TAU*5.7*t)*np.clip((on-.12)/.12,0,1)+.0012*lp(noise(D),6)*30; ph=np.cumsum(f)/SR; y=np.sin(TAU*ph)+.035*np.sin(2*TAU*ph)+.012*np.sin(3*TAU*ph); br=bp(noise(D),1200,7000)*.05; return fade((y+br)*e*v,.001,.03)
def cordas(fs,v=1.,d=.5): return sum(pizz(f,d,1,.55,.28)[:int(d*SR)] for f in fs)/len(fs)**.6*v
def seq(f,d,v=1.): t=tt(d+.03); y=np.zeros_like(t); [y.__iadd__(np.sin(TAU*f*h*t)/h*np.exp(-t*(6+h*5))) for h in(1,3,5,7) if f*h<12000]; return fade(y*v*.6,.001,.02)
# reverberacao estereo
def ir(d=1.3,lo=.9,seed=5,pre=.012):
    r=np.random.default_rng(seed); n=int(d*SR); t=np.arange(n)/SR; o=[]
    for c in range(2):
        x=r.normal(0,1,n); y=lp(x,2200)*np.exp(-t*6.9/d)+.6*hp(lp(x,7500),2200)*np.exp(-t*6.9/(d*.55)); y=hp(y,180); y[:int(pre*SR)]=0; o.append(y)
    o=np.stack(o,1); return o/np.sqrt((o**2).sum(0)).mean()*lo
class Pista:
    def __init__(s,dur): s.n=int((dur+.5)*SR); s.x=np.zeros((s.n,2)); s.rv=np.zeros((s.n,2))
    def p(s,t,y,g=1.,pan=0.,rev=.12):
        i=int(round(t*SR)); 
        if i<0: y=y[-i:]; i=0
        y=y[:max(0,s.n-i)]
        if len(y)==0: return
        if y.ndim==1: a=(pan+1)*np.pi/4; y=np.stack([y*np.cos(a),y*np.sin(a)],1)*1.2
        s.x[i:i+len(y)]+=y*g; s.rv[i:i+len(y)]+=y*g*rev
    def fim(s,I=None): I=ir() if I is None else I; w=np.stack([fftconvolve(s.rv[:,c],I[:,c])[:s.n] for c in(0,1)],1); return s.x+w
