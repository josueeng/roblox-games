"""Efeitos sonoros sintetizados: cada gesto da animacao tem o seu."""
from instr import *
R_=np.random.default_rng(23)
@njit(cache=True)
def svf(x,fc,q,modo):
    n=len(x); y=np.zeros(n); a=0.0; b=0.0
    for i in range(n):
        g=np.tan(np.pi*min(fc[i],21000.)/48000.); k=1.0/q; h=1/(1+g*(g+k)); v3=x[i]-b; v1=h*(a+g*v3); v2=b+g*v1; a=2*v1-a; b=2*v2-b
        y[i]=v1*k if modo==1 else (v2 if modo==0 else x[i]-k*v1-v2)
    return y
def curva(d,*p):
    """curva log por pontos (posicao 0..1, valor)"""
    n=int(d*SR); x=np.linspace(0,1,n); return np.exp(np.interp(x,[a for a,_ in p],np.log([b for _,b in p])))
def lin(d,*p): n=int(d*SR); return np.interp(np.linspace(0,1,n),[a for a,_ in p],[b for _,b in p])
def est(y,p0=0.,p1=None):
    p1=p0 if p1 is None else p1; a=(np.linspace(p0,p1,len(y))+1)*np.pi/4; return np.stack([y*np.cos(a),y*np.sin(a)],1)*1.2
def soma(*l):
    n=max(len(y)+int(t*SR) for t,y in l); o=np.zeros(n)
    for t,y in l: i=int(t*SR); o[i:i+len(y)]+=y
    return o
# --- ar e movimento
def vush(d=.4,f=(300,1800,500),pico=.55,q=1.3,v=1.,p=(-.6,.6),corpo=.5,brilho=.0):
    n=noise(d); y=svf(n,curva(d,(0,f[0]),(pico,f[1]),(1,f[2])),q,1)+corpo*svf(noise(d),curva(d,(0,f[0]*.4),(pico,f[1]*.33),(1,f[2]*.4)),1.6,1)
    if brilho: y+=brilho*hp(noise(d),6000)*lin(d,(0,0),(pico,1),(1,0))**2*.5
    x=np.linspace(0,1,len(y)); e=np.where(x<pico,(x/pico)**2.2,((1-x)/(1-pico))**1.7); return est(norm(y*e)*v*.7,*p)
def tremula(d=.45,hz=22,f=(500,1500,700),v=1.,p=(-.3,.5)): # objeto girando no ar
    y=svf(noise(d),curva(d,(0,f[0]),(.5,f[1]),(1,f[2])),1.6,1); t=tt(d); g=(.5+.5*np.sin(TAU*hz*t+1.))**2.5; return est(norm(y*g*np.sin(np.pi*np.linspace(0,1,len(t)))**.8)*v*.6,*p)
def sobe(d=.42,f0=260,f1=1700,v=1.): # apito de foguete limpo
    f=curva(d,(0,f0),(.35,f0*1.35),(1,f1)); ph=np.cumsum(f*(1+.008*np.sin(TAU*13*tt(d))))/SR; y=np.sin(TAU*ph)+.25*np.sin(2*TAU*ph); return fade(y*lin(d,(0,0),(.2,.55),(.9,1),(1,0))*v*.5,.004,.02)
def desce(d=.36,f0=1500,f1=420,v=1.): f=curva(d,(0,f0),(1,f1)); ph=np.cumsum(f)/SR; return fade(np.sin(TAU*ph)*lin(d,(0,.2),(.3,.8),(1,.9))*v*.4,.01,.012)
def subida(d=1.,v=1.):
    t=tt(d); x=t/d; y=svf(noise(d),curva(d,(0,500),(1,7500)),1.1,1)*x**2.4; f=curva(d,(0,110),(1,440)); ph=np.cumsum(f)/SR; s=(np.sin(TAU*ph)+.4*np.sin(2*TAU*ph)+.3*np.sin(TAU*1.5*ph))*x**2; tr=.6+.4*np.sin(TAU*np.cumsum(lin(d,(0,5),(1,20)))/SR); return fade((norm(y)*.6+norm(s)*.4*tr)*v,.02,.012)
# --- batidas
def toc(v=1.,f=1.): # nos dos dedos no vidro
    y=modal(1,[(410*f,.9,.020),(980*f,.8,.026),(1720*f,.55,.022),(2950*f,.45,.030),(4620*f,.30,.020)],.22); y+=np.pad(lp(noise(.010),3500)*np.linspace(1,0,480),(0,len(y)-480))*.8; b=np.sin(TAU*150*tt(.22))*np.exp(-tt(.22)/.025); return norm(y+.6*b)*v*.9
def baque(f=78,v=1.,d=.30,t_=.35): t=tt(d); fr=f*(1+1.1*np.exp(-t/.018)); y=np.sin(TAU*np.cumsum(fr)/SR)*np.exp(-t/.075)+t_*lp(noise(d),900)*np.exp(-t/.022); return fade(np.tanh(1.4*y)*.75*v,.0004,.04)
def bum(v=1.,d=1.1): t=tt(d); f=34+62*np.exp(-t/.10); y=np.sin(TAU*np.cumsum(f)/SR)*np.exp(-t/.36)+.30*lp(noise(d),260)*np.exp(-t/.16)+.22*bp(noise(d),300,2400)*np.exp(-t/.035); return fade(np.tanh(1.6*y)*.8*v,.0005,.15)
def plac(v=1.,f=1.): return norm(modal(1,[(760*f,1,.030),(1290*f,.7,.026),(2140*f,.5,.018),(3420*f,.35,.012)],.16)+np.pad(bp(noise(.02),1500,6000)*np.exp(-tt(.02)/.004),(0,int(.16*SR)-960))*.5)*v*.7
def metal(f=900,v=1.,d=.5,k=1.): return norm(modal(f,[(1,1,.16*k),(1.47,.7,.13*k),(2.09,.6,.10*k),(2.56,.45,.08*k),(3.14,.4,.06*k),(4.3,.3,.045*k),(5.9,.2,.03*k)],d))*v*.6
def pop(f=520,v=1.,k=2.3,d=.10): t=tt(d); fr=f*(1+(k-1)*(1-np.exp(-t/.020))); y=np.sin(TAU*np.cumsum(fr)/SR)*np.exp(-t/.026); return fade(y*v*.85,.0008,.02)
def rolha(v=1.,f=1.): t=tt(.12); y=np.sin(TAU*np.cumsum(620*f*(1+.9*np.exp(-t/.006)))/SR)*np.exp(-t/.018)+.7*bp(noise(.12),500*f,2600*f)*np.exp(-t/.010); return fade(norm(y)*v*.8,.0004,.02)
def boing(f=130,v=1.,d=.42):
    t=tt(d); fr=f*(1+.30*np.exp(-t/.05)); ph=np.cumsum(fr)/SR; s=2*(ph%1)-1; m=np.cumsum(9+10*np.exp(-t/.12)); lfo=.5+.5*np.sin(TAU*m/SR); y=svf(s,420*(4.2**lfo),4.5,1)*np.exp(-t/.13); return fade(norm(y)*v*.7,.001,.05)
def splat(v=1.):
    t=tt(.30); y=lp(noise(.30),1500)*np.exp(-t/.028)+.8*np.sin(TAU*np.cumsum(170*(1+.8*np.exp(-t/.012)))/SR)*np.exp(-t/.05); 
    for i in range(9): o=.02+R_.uniform(0,.13); p=pop(R_.uniform(300,900),R_.uniform(.15,.4),1.8,.05); j=int(o*SR); y[j:j+len(p)]+=p
    return fade(norm(y)*v*.85,.0005,.05)
def fritura(d=1.,v=1.):
    n=int(d*SR); x=np.zeros(n); k=R_.integers(0,n,int(520*d)); x[k]=R_.exponential(1,len(k)); y=bp(x,2600,9500)+.10*bp(noise(d),3500,9000); e=lin(d,(0,1),(.25,.55),(1,0)); return fade(norm(y*e)*v*.35,.002,.08)
def obturador(v=1.):
    c=lambda f0,f1,dc:bp(noise(.05),f0,f1)*np.exp(-tt(.05)/dc); y=soma((0,c(1500,5200,.005)),(.004,np.sin(TAU*240*tt(.05))*np.exp(-tt(.05)/.010)*.7),(.052,c(2000,6500,.006)*.9),(.060,np.sin(TAU*330*tt(.05))*np.exp(-tt(.05)/.008)*.5)); f=curva(.38,(0,5200),(1,9400)); w=np.sin(TAU*np.cumsum(f)/SR)*lin(.38,(0,.9),(1,0))**2*.05; return norm(soma((0,y),(.02,w)))*v*.8
def tecla(v=1.): f=R_.uniform(.88,1.14); y=bp(noise(.045),1700*f,5600*f)*np.exp(-tt(.045)/.0035)+.55*np.sin(TAU*230*f*tt(.045))*np.exp(-tt(.045)/.009); return fade(norm(y)*v*.55,.0003,.01)
def rabisco(d=.62,v=1.,hz=9.):
    t=tt(d); g=np.abs(np.sin(np.pi*hz*t))**.7; c=1900+900*np.sign(np.sin(np.pi*hz*t)); y=svf(noise(d),c,1.4,1)*g*(.75+.25*lp(noise(d),40)*8).clip(.2,1.5); return fade(norm(y)*v*.42,.005,.02)
def rolinho(d=.42,v=1.): t=tt(d); y=svf(noise(d),curva(d,(0,420),(1,1500)),1.5,1)*(.7+.3*np.sin(TAU*21*t))+.25*hp(noise(d),4500)*(np.sin(TAU*33*t)>.4); return fade(norm(y*lin(d,(0,.4),(.2,1),(.9,.9),(1,0)))*v*.55,.01,.03)
def chiado(d=.16,f0=1050,f1=760,v=1.): t=tt(d); f=curva(d,(0,f0),(1,f1))*(1+.03*np.sin(TAU*64*t)); ph=np.cumsum(f)/SR; y=np.tanh(2.2*np.sin(TAU*ph))+.25*bp(noise(d),1500,5000); return fade(norm(y)*lin(d,(0,.3),(.4,1),(1,0))*v*.35,.004,.02)
def vup(v=1.,f0=500,f1=1900,d=.10): f=curva(d,(0,f0),(1,f1)); y=np.sin(TAU*np.cumsum(f)/SR)+.3*bp(noise(d),1200,5000); return fade(y*np.sin(np.pi*np.linspace(0,1,len(f)))*v*.5,.002,.01)
def caixa(v=1.): # caixa registradora
    m=soma((0,bp(noise(.03),900,4200)*np.exp(-tt(.03)/.006)),(.055,bp(noise(.03),1400,6000)*np.exp(-tt(.03)/.005)*.8),(.060,baque(150,.6,.12))); s=soma((.075,glock(2093,.55,1.2)),(.075,glock(2637,.45,1.2)),(.150,glock(3136,.30,1.0))); c=[( .16+.035*i+R_.uniform(0,.02),metal(R_.uniform(3200,5200),R_.uniform(.10,.22),.25,.6)) for i in range(7)]; return norm(soma((0,m*.7),(0,s*.6),*c))*v*.8
def aviso(v=1.): t=tt(.5); n=lambda f,a:(np.sin(TAU*f*t)+.22*np.sin(2*TAU*f*t)+.10*np.sin(3*TAU*f*t))*np.exp(-t/a)*np.minimum(1,t/.003); return fade(soma((0,n(988,.07)*.8),(.085,n(1319,.08)*.9),(.170,n(1976,.17)))*v*.42,.001,.05)
def neon(d=.5,v=1.,pisca=None):
    t=tt(d); y=np.tanh(1.6*(np.sin(TAU*120*t)+.7*np.sin(TAU*240*t+.4)+.5*np.sin(TAU*360*t)+.35*np.sin(TAU*720*t)))*.35+.18*bp(noise(d),2500,7000)*(np.sin(TAU*120*t)>.2); g=np.ones_like(t) if pisca is None else np.array([pisca(a) for a in t[::96]]).repeat(96)[:len(t)]; return fade(y*g*v*.5,.002,.05)
def vidro(f=1180,v=1.,d=1.9): return norm(modal(f,[(1,1,.85),(2.32,.7,.55),(4.25,.45,.30),(6.63,.28,.16),(9.38,.15,.09)],d)+.5*modal(f*1.006,[(1,1,.8),(2.32,.5,.5)],d))*v*.6
ESC=[1046.5,1174.7,1318.5,1568.,1760.,2093.,2349.3,2637.,3136.,3520.]
def brilhos(d=.9,n=16,v=1.,sobe_=True):
    L=[]; 
    for i in range(n): a=(i/n)**.9*d; k=int((i/n)*len(ESC)) if sobe_ else R_.integers(0,len(ESC)); L.append((a+R_.uniform(0,.012),glock(ESC[min(k+R_.integers(0,2),9)],R_.uniform(.25,.7),.6)))
    return norm(soma(*L))*v*.5
def suspiro(v=1.,d=.26): # puxada de ar do grupo
    n=noise(d); y=bp(n,600,950)*1.+bp(n,1050,1500)*.8+bp(n,2300,3300)*.6+.3*hp(n,5000); return fade(norm(y*lin(d,(0,.05),(.75,1),(1,0))**1.4)*v*.45,.01,.02)
def risco(d=.34,v=1.): # agulha riscando o disco
    p=np.interp(np.linspace(0,1,int(d*SR)),[0,.16,.34,.52,.72,1.],[0,.055,-.030,.085,.030,.030]); vel=np.gradient(p)*SR; src=lp(noise(.5),5200)+.6*np.sin(TAU*420*tt(.5)); y=np.interp((p+.2)*SR,np.arange(len(src)),src)*np.minimum(1,np.abs(vel)/.35); return fade(norm(hp(y,220))*v*.8,.002,.03)
def corneta(d=.55,v=1.): # lingua de sogra
    t=tt(d); f=390*(1+.10*np.minimum(1,t/.08))*(1+.012*np.sin(TAU*31*t)); ph=np.cumsum(f)/SR; s=2*(ph%1)-1; y=svf(s,np.full(len(t),1450.),3.2,1)+.5*svf(s,np.full(len(t),2700.),4,1); return fade(norm(y)*lin(d,(0,0),(.12,1),(.8,.8),(1,0))*v*.35,.01,.05)
# --- um som para cada negocio
def sino(v=1.): return norm(soma((0,glock(2093,.9,.9)),(.09,glock(1661,.8,1.))))*v*.5
def chave(v=1.): return norm(soma(*[(i*.030,metal(R_.uniform(1500,1700),.8,.10,.35)) for i in range(7)],(0,lp(np.sign(np.sin(TAU*np.cumsum(curva(.22,(0,150),(1,330)))/SR)),2400)*.35)))*v*.55
def tesoura(v=1.): s=lambda f:soma((0,bp(noise(.05),3800*f,9500)*lin(.05,(0,.2),(.8,1),(1,0))),(.045,metal(3300*f,.8,.12,.4))); return norm(soma((0,s(1.)),(.115,s(1.12))))*v*.55
def passaro(v=1.): p=lambda a,b,d:np.sin(TAU*np.cumsum(curva(d,(0,a),(.4,b),(1,a*.9)))/SR)*np.sin(np.pi*np.linspace(0,1,int(d*SR)))**1.2; return soma((0,p(3300,4700,.06)),(.085,p(3500,5200,.05)),(.165,p(3000,5400,.10)))*v*.35
def pato(v=1.): p=lambda a,b,d:norm(np.tanh(1.8*np.sin(TAU*np.cumsum(curva(d,(0,a),(.35,b),(1,a*.8)))/SR))+.25*bp(noise(d),2000,6000))*np.sin(np.pi*np.linspace(0,1,int(d*SR)))**.6; return soma((0,p(1250,2250,.11)),(.15,p(1100,1950,.13)))*v*.38
def corrente(d=.4,v=1.,n=9): return norm(soma(*[(R_.uniform(0,d),metal(R_.uniform(2200,3900),R_.uniform(.3,1.),.16,.5)) for _ in range(n)]))*v*.4
def cascata(n=12,d=.35,v=1.): return norm(soma(*[(d*i/n+R_.uniform(0,.008),metal(700*2**(i/n*1.2)*R_.uniform(.97,1.03),R_.uniform(.5,1),.20,.5)) for i in range(n)]))*v*.45
# --- segunda versao dos sons que o reconhecedor nao confirmou
def risco(d=.62,v=1.,var=0): # agulha riscando o disco: a velocidade vai, volta e freia
    n=int(d*SR); x=np.linspace(0,1,n); k=[0,.10,.22,.34,.48,.60,.74,1.]; w=[0,3.4,0,-3.0,0,2.6,.5,0] if var==0 else [0,5.,.3,-4.4,-.2,3.8,.8,0]
    from scipy.interpolate import PchipInterpolator; vel=PchipInterpolator(k,w)(x); pos=np.cumsum(vel)/SR; pos-=pos.min(); m=int((pos.max()+.05)*SR); t=np.arange(m)/SR; r=np.random.default_rng(4)
    saw=sum(np.sin(TAU*f*h*t+h)/h for f in(196,247,294) for h in range(1,16)); src=.55*norm(saw)+.75*norm(lp(hp(r.normal(0,1,m),300),7000)); y=np.interp(pos*SR,np.arange(m),src)*np.minimum(1,np.abs(vel)/1.2)**.8; est_=hp(r.normal(0,1,n),2500)*(r.random(n)>.9985); return fade(norm(bp(y,260,9000)+.0*est_)*v*.85,.001,.03)
def _sinoM(f,v=1.,d=1.1): return modal(f,[(1,1,.42),(1.34,.8,.36),(1.93,.75,.30),(2.61,.6,.24),(3.17,.5,.18),(4.02,.4,.13),(4.93,.3,.09)],d)*v
def caixa(v=1.,var=0): # gaveta, sino de metal e moedas
    gav=soma((0,bp(noise(.05),700,5200)*np.exp(-tt(.05)/.009)),(.030,metal(620,.5,.12,.35)),(.055,bp(noise(.06),1200,7500)*np.exp(-tt(.06)/.010)*.9),(.060,baque(130,.5,.14)))
    sn=soma((.085,norm(_sinoM(2350)+.8*_sinoM(2390))*.55)); c=[]
    for i in range(16): a=.17+.40*(i/16)**1.2+R_.uniform(0,.02); f=R_.uniform(4200,7800); c.append((a,modal(f,[(1,1,.030),(1.27,.8,.026),(1.61,.7,.020),(2.1,.4,.012)],.12)*R_.uniform(.10,.34)*(1-.5*i/16)))
    return norm(soma((0,norm(gav)*.75),(0,sn),*c))*v*.8
def fritura(d=1.,v=1.,var=0):
    n=int(d*SR); r=R_; x=np.zeros(n); k=r.integers(0,n,int((3800 if var==0 else 9000)*d)); x[k]+=r.exponential(1,len(k))*r.choice([-1,1],len(k)); y=norm(bp(x,1800,11000))+.30*norm(bp(noise(d),3000,12000)); g=1+.35*lp(noise(d),14)*20; y*=g.clip(.5,1.6); k=r.integers(0,n-1500,int(26*d)); 
    for j in k: b=bp(noise(.03),900,7000)*np.exp(-tt(.03)/.004)*r.uniform(.6,2.2); y[j:j+len(b)]+=b
    return fade(norm(y*lin(d,(0,1),(.2,.7),(1,0)))*v*.42,.002,.08)
def rabisco(d=.62,v=1.,hz=7.5,var=0):
    t=tt(d); g=np.abs(np.sin(np.pi*hz*t))**.45; gr=(.55+.45*np.abs(lp(noise(d),160)*11)).clip(.3,1.7); y=(bp(noise(d),2300,8200)+.5*bp(noise(d),900,2300)+.25*bp(noise(d),180,420))*g*gr; z=np.zeros_like(y)
    for i in range(int(d*hz)): j=int((i+.02)/hz*SR); b=lp(noise(.012),2600)*np.exp(-tt(.012)/.003); z[j:j+len(b)]+=b[:len(z)-j]*1.2
    return fade(norm(y+z*.6)*v*.45,.004,.02)
def tesoura(v=1.,var=0):
    def s(f): d=.085; y=bp(noise(d),3500*f,11000)*lin(d,(0,.05),(.75,.8),(.86,1),(.88,.2),(1,0)); return soma((0,y),(.072,modal(4100*f,[(1,1,.018),(1.38,.8,.014),(1.9,.6,.010)],.08)*.8),(.072,bp(noise(.02),2500,9000)*np.exp(-tt(.02)/.003)*1.1))
    return norm(soma((0,s(1.)),(.145,s(1.08))))*v*.55
def chave(v=1.,var=0): # parafusadeira de impacto
    y=[]; 
    for i in range(9): y.append((i*.027,bp(noise(.03),700,6500)*np.exp(-tt(.03)/.005)*R_.uniform(.8,1.1))); y.append((i*.027,modal(980,[(1,.5,.012),(2.3,.35,.010),(3.7,.3,.008)],.05)))
    d=.30; f=curva(d,(0,120),(.3,340),(1,300)); ph=np.cumsum(f)/SR; mot=lp(2*(ph%1)-1,3200)*.35+.22*bp(noise(d),1500,8000); return norm(soma(*y,(0,mot*lin(d,(0,.3),(.2,1),(.8,.9),(1,0)))))*v*.55
if __name__=='__main__':
    import inspect,sys
    ok=0
    for n,f in list(globals().items()):
        if inspect.isfunction(f) and f.__module__=='__main__' and n not in('curva','lin','est','soma'):
            y=f(); a=np.abs(y).max(); s=np.abs(np.fft.rfft(y if y.ndim==1 else y.sum(1))); c=(s*np.arange(len(s))).sum()/s.sum()*SR/2/len(s); ok+=1; print('%-10s %.2fs pico %.2f centro %5d Hz %s'%(n,len(y)/SR,a,c,'NAN' if np.isnan(y).any() else ''))
    print(ok,'efeitos')
