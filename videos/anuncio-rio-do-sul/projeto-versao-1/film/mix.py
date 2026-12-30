"""Mixagem: vozes + trilha + efeitos nos marcos da animacao. Gera audio/master.wav (-14 LUFS)."""
import sys,time,subprocess as sp,re,os
from film import M,pt,T,VZ,B as BT,FPS,DUR,CENA,fimfala
from efeitos import *; import trilha
from scipy.io import wavfile; from scipy.ndimage import maximum_filter1d
q0=time.time(); N=int(round(DUR*SR)); PENTA=[523.25,587.33,659.26,783.99,880.,1046.5,1174.7,1318.5,1568.,1760.,2093.,2349.3,2637.]
X=Pista(DUR+1.); P=X.p; NOTA={'design':PENTA[0],'texto':PENTA[1],'fotos':PENTA[2],'zap':PENTA[3],'codigo':PENTA[4],'publicar':PENTA[5],'luz':PENTA[6]}
def bal(t,q,g=.16,pan=0): P(t,pop(NOTA[q]*.75,1.,1.9),g,pan,.1) # balao de fala abrindo, no tom de cada agente
# 1 gancho
P(.006,toc(1.),.95,.18,.20); P(.250,toc(.95,1.04),.90,.18,.20); a=pt('01_luz_ei',4)
P(a-.18,vush(.48,(260,1500,420),.45,1.2),.42,0,.1); bal(a-.05,'luz'); P(a+.02,neon(.17,1.,lambda t:1. if int(t*42)%2==0 else .1),.34,.15,.08); P(a+.15,marimba(196,1.,.3),.20,.15,.2); P(a+.27,marimba(155.6,1.,.4),.20,.15,.2)
# 2 equipe
b=T('equipe'); w=pt('02_luz_equipe',1); P(b+.0,vush(.5,(220,900,300),.4,1.1),.20,0,.1); bal(b,'luz',.12); P(w-.10,vush(.62,(250,1300,700),.55,1.3,1.,(-.3,.45)),.26,0,.12); P(w+.22,vidro(1318,1.),.16,.35,.35); bal(w-.05,'luz',.12)
j=CENA['equipe'][1]-.40; P(j-.20,vup(1.,700,240,.18),.24,-.3,.1); P(j-.62,subida(1.06),.30,0,.15); P(j,sobe(.41,300,2100),.40,-.35,.25); P(j+.02,brilhos(.36,9,1.),.22,-.2,.3)
# 3 prisma
b=T('prisma'); P(b+.05,bum(1.),.74,0,.12); P(b+.05,vidro(1046.5,1.,2.2),.42,-.05,.4); P(b+.05,vush(.55,(1800,3200,600),.08,1.0,1.,(-.5,.6)),.30,0,.15)
for i in range(6): P(b+.16+.055*i,pop(PENTA[i],1.,2.0,.12),.52,-.5+.2*i,.18); P(b+.17+.055*i,glock(PENTA[i]*2,1.,.6),.10,-.5+.2*i,.3)
P(b+.34,tremula(.62,15,(500,1300,600)),.24,0,.12); P(b+1.42,desce(.40,1250,360),.26,0,.15); P(b+1.40,vush(.42,(1500,700,260),.4,1.2),.30,0,.1)
# 4 pouso
b=T('pouso')
for i in range(6): x=b+.05+.052*i; P(x,baque(96+9*i,1.),.42,-.6+.24*i,.10); P(x+.004,pop(PENTA[i]*.5,1.,1.5,.08),.22,-.6+.24*i,.1); P(x+.30,plac(1.,.92+.05*i),.24,-.6+.24*i,.16)
P(b+.27,cascata(13,.36),.26,0,.2); P(b+.62,baque(120,1.),.30,.3,.12); P(b+.40,corrente(.32,1.,8),.22,.1,.2); P(b+.60,plac(1.,.7),.30,.1,.2); P(b+.61,vup(1.,420,1300,.12),.18,0,.12)
z=pt('03_bora',0); P(z+.0,vush(.40,(300,1300,500),.45,1.3),.22,0,.08); [P(z+.47+.018*(i%3)+.004*i,baque(84+7*i,1.),.24,-.6+.24*i,.1) for i in range(6)]; P(T('design')-.24,vush(.26,(400,1600,2400),.6,1.4),.18,0,.1)
# 5a design
b=T('design'); P(b-.11,vush(.38,(350,2100,500),.42,1.4,1.,(.5,-.4)),.34); 
f8=lambda f,d:fade(np.sign(np.sin(TAU*f*tt(d)))*.5,.002,.004); [P(b+.10+.085*i,f8(fr,.07),.085,.75-.05*i,.05) for i,fr in enumerate((523,659,784,1046,988,740))]
P(b+.32,boing(118,1.),.44,.7,.08); P(b+.62,boing(150,1.),.44,.5,.08); bal(pt('04_design',0)-.05,'design'); k=M('chute'); P(k-.10,vush(.14,(500,2200,1500),.8,1.4,1.,(-.2,.4)),.30)
P(k,baque(74,1.,.30,.8),.80,.35,.12); P(k,clap(1.),.34,.35,.15); P(k+.03,desce(.52,1900,520),.26,.6,.25); P(k+.62,cascata(10,.30,.8)[::1],.13,.95,.6); P(k+.17,vush(.27,(500,1500,600),.5,1.8),.22,0,.08)
k=M('pinta'); P(k,rolinho(.44),.60,.05,.08); P(k+.43,splat(.9),.26,.05,.1)
# 5b texto
b=T('texto'); P(b-.11,vush(.36,(260,1300,380),.45,1.2,1.,(-.4,.4)),.30); bal(b-.02,'texto'); e=M('escreve'); P(e,rabisco(.62),.55,.12,.05); P(e+.70,rabisco(.35),.55,.0,.05); P(e+1.05,toc(1.,1.5),.34,.05,.1); P(e+1.10,tremula(.52,13,(700,1700,900)),.30,-.2,.1); P(e+1.12,glock(2093,1.,.9),.13,-.3,.35)
# 5c fotos
b=T('fotos'); P(b-.10,vush(.26,(600,2600,900),.5,1.6,1.,(.4,-.3)),.20); P(b+.085,obturador(1.),.85,.35,.15); P(b+.12,tremula(.47,24,(500,1900,600),1.,(.5,-.25)),.52); bal(pt('06_fotos',0)-.05,'fotos'); f=M('foto'); P(f,splat(1.),.72,-.2,.1); P(f,baque(100,1.),.34,-.2,.1); P(f+.05,fritura(1.35),.42,-.2,.06); P(f+.02,vidro(1568,1.,1.2),.08,-.2,.3)
# 5d codigo
b=T('codigo'); P(b-.11,vush(.34,(900,2400,350),.35,1.5,1.,(.5,-.5)),.28); bal(b+.04,'codigo'); c=M('cards'); t=b-.16
while t<c-.13: P(t,tecla(R_.uniform(.65,1.)),.42,-.3+R_.uniform(-.1,.1),.05); t+=.052+R_.uniform(0,.022)
pis=pt('07_codigo',2); P(pis-.09,fade(lp(noise(.11),700)*np.sin(np.pi*np.linspace(0,1,int(.11*SR)))*.5,.01,.02),.60); P(pis+.04,vup(1.,260,900,.11),.24); P(c,snap(1.),.62,-.15,.2); P(c+.01,brilhos(.30,7,1.),.18,.2,.3)
for i in range(3): P(c+.03+.065*i,pop(PENTA[3+i],1.,1.8,.10),.42,-.1+.25*i,.12); P(c+.07+.065*i,plac(1.,1.15+.1*i),.14,-.1+.25*i,.1)
# 5e zap
b=T('zap'); P(b-.13,vush(.34,(300,1500,600),.42,1.1,1.,(-.5,.5)),.15); bal(b+.0,'zap',.10); k=M('cta'); P(k-.28,vup(1.,350,1100,.16),.22,.3,.08); P(k-.02,baque(70,1.,.34,.6),.70,.0,.12); P(k-.02,plac(1.,.62),.44,.0,.15); P(k,vush(.22,(1400,700,300),.05,1.,1.,(-.3,.3)),.22); P(M('toast')+.03,aviso(1.),.80,.0,.12)
# 6 no ar
b=T('noar'); k=M('press'); d=k-b; P(b-.02,vush(.34,(300,1100,500),.4,1.2),.20); bal(b+.0,'publicar',.12); P(b+.05,subida(d-.12),.34,0,.12); P(b+d*.76,desce(d*.24,1500,300),.26,0,.05)
P(k,bum(1.),.95,0,.1); P(k,plac(1.,.5),.55,0,.12); P(k,baque(62,1.,.34,.6),.6,0,.1); P(k+.03,rolha(1.,.8),.55,-.5,.2); P(k+.07,rolha(1.,1.),.50,.5,.2); P(k+.13,rolha(1.,1.2),.40,0,.2); P(k+.02,vush(.75,(2600,1500,400),.10,.9,1.,(-.2,.2)),.40); P(k+.06,cascata(16,.62),.24,.3,.35); P(k+.16,corneta(.55),.42,-.55,.15); P(k+.30,corneta(.40)*.9,.26,.6,.15)
P(k+.14,corrente(.36,1.,9),.20,0,.2); P(k+.30,plac(1.,.55),.24,0,.2); P(k+.33,neon(1.1,1.,lambda t:(1. if int((t+.33)*32)%2 else .25) if t<.20 else max(0.,1-(t-.2)/.9)),.30,0,.1); [P(k+.56+.05*i,baque(90+8*i,1.),.16,-.5+.2*i,.1) for i in range(5)]
# 7 montagem: cada negocio com seu som
for i,(s,g) in enumerate(((sino,.55),(chave,.42),(tesoura,.55),(passaro,.50),(pato,.42))): x=T('montagem',i); P(x-.03,vush(.26,(420+90*i,1700+260*i,600+90*i),.40,1.6,1.,(-.6,.6) if i%2 else (.6,-.6)),.30); P(x+.10,s(1.),g,.25*(-1)**i,.15); P(x+.02,pop(PENTA[2+i],1.,1.7),.24,.1,.12)
# 8 quanto
b=T('quanto'); P(b-.03,risco(.60,1.),.80,0,.08); P(b+.29,baque(88,1.),.34,0,.1); P(b+.11,vup(1.,480,1500,.17),.22,.1,.15); bal(b+.02,'design',.14)
# 9 preco
b=T('preco'); P(b-.03,chiado(.24,980,700),.30,-.4,.1); P(b+.04,vush(.18,(900,3000,1200),.7,1.,1.,(.5,0)),.34); P(b+.12,bum(1.,1.3),.95,0,.15); P(b+.13,caixa(1.),.62,.05,.22); P(b+.12,vidro(2093,1.,1.6),.16,.2,.4)
# 10 so
b=T('so'); P(b-.17,suspiro(1.,.20),.50,0,.15); P(b-.02,vush(.22,(500,1900,700),.5,1.2),.26); [P(b+.03+.02*i,rolha(1.,.75+.11*i),.26,-.6+.24*i,.15) for i in range(6)]; [P(b+.64+.017*i,plac(1.,.9+.06*i),.15,-.6+.24*i,.15) for i in range(6)]
# 11 regiao
b=T('regiao'); tr=pt('13_luz_regiao',2)+.02; tg=pt('13_luz_regiao',5); P(b-.06,vush(1.1,(180,700,240),.25,.9),.30); P(tr-.60,desce(.60,2600,620),.30,.35,.3); P(tr-.55,brilhos(.5,12,1.,False),.16,.3,.3); P(tr,bum(.9,1.2),.62,0,.2); P(tr,vidro(880,1.,2.),.24,0,.4); P(tr+.02,vush(.7,(700,1500,300),.2,.9,1.,(0,0)),.18)
for i in range(1,28): x=tg-.06+.030*i; k=min(12,int(i*.46)); P(x,pop(PENTA[k]*.75,1.,1.6,.07),.23,.7*math.sin(i*2.4),.14); P(x,glock(PENTA[k],1.,.35),.055,.7*math.sin(i*2.4),.3)
[P(tg+.18+.09*i,tecla(1.),.13,.4*(-1)**i,.1) for i in range(6)]; P(pt('13_luz_regiao',7)-.01,pop(600,1.,1.8),.26,0,.12); x=pt('13_luz_regiao',9); P(x,baque(78,1.),.44,0,.12); P(x+.01,brilhos(.55,12,1.),.26,.1,.3); P(x,pop(440,1.,2.1,.12),.40,0,.12)
# 12 final
b=T('final'); P(b-.34,vush(.42,(400,4200,2600),.84,.9,1.,(0,0),.4,.5),.40); P(b,bum(.7,1.),.50,0,.2); P(b+.02,vidro(1568,1.,2.2),.20,.1,.45); P(b+.05,pop(PENTA[6]*.5,1.,1.6),.24,0,.1)
for i in range(6): P(b+.10+.06*i,pop(PENTA[i]*.5,1.,1.6,.09),.26,-.6+.24*i,.12); P(b+.10+.06*i,baque(110+8*i,1.,.16),.12,-.6+.24*i,.08)
P(b+.40,brilhos(.95,14,1.,False),.10,0,.4); P(b+1.88,vup(1.,300,900,.10),.16); P(b+1.99,pop(392,1.,2.1,.12),.42,0,.12); P(b+1.99,baque(82,1.),.30,0,.1); P(b+2.10,pop(660,1.,1.7),.18,0,.1); P(b+2.33,plac(1.,.70),.42,0,.12); P(b+2.33,pop(330,1.,2.3,.12),.42,0,.12); [P(b+2.76+.05*i,baque(100+7*i,1.),.10,-.6+.24*i,.08) for i in range(6)]; P(b+3.05,brilhos(.55,13,1.),.15,-.1,.35); [P(b+4.24+.04*i,baque(100+7*i,1.),.08,-.6+.24*i,.08) for i in range(6)]; P(b+4.80,brilhos(.55,13,1.),.13,.1,.35); [P(b+13*BT+.37+.03*i,baque(100+7*i,1.),.09,-.6+.24*i,.08) for i in range(6)]
sfx=X.fim(ir(.9,.9,8,.008))[:N]
# --- vozes
PAN={'03_bora':-.55,'12_so':.35}; ppan={'design':-.5,'texto':-.28,'fotos':-.1,'zap':.12,'codigo':.3,'publicar':.5}; V_=Pista(DUR+1.); C_=Pista(DUR+1.); GRUPO=('03_bora','12_so','15_festa')
import json; J=json.load(open('voz.json'))
D2=json.load(open('voz2/deslocamento.json')) if os.path.exists('voz2/deslocamento.json') else {} # falas com o ataque recuperado (ataque.py)
for v in J:
    g=next((x for x in GRUPO if v['k'].startswith(x)),None); arq=v.get('arq',v['k']); sr,y=wavfile.read(('voz2/%s.wav' if arq in D2 else 'voz/%s.wav')%arq); y=y.astype('f8')/(32768 if y.dtype==np.int16 else 1); ini=v['t0']-D2.get(arq,0.); y=y[max(0,int(-ini*SR)):]; ini=max(0.,ini)
    if g is None: V_.p(ini,y,.71,{'05_texto':-.10,'06_fotos':.12,'07_codigo':-.10,'08_zap':.12}.get(v['k'],0),.045)
    else: C_.p(ini,y,{'03_bora':.40,'12_so':.46,'15_festa':.50}[g],ppan[v['q']],.14)
sala=ir(.45,.9,21,.006); voz=V_.fim(sala)[:N]+C_.fim(ir(.7,.9,22,.010))[:N]
# --- trilha
m=dict(bora=pt('03_bora',0),foto=M('foto'),press=M('press'),pousa=tr,regiao=tg-.03,trezentos=pt('13_luz_regiao',9)); st=trilha.compoe(m); mus=.80*st['bat'][:N]+.86*st['bax'][:N]+1.0*st['har'][:N]+.92*st['mel'][:N]
# disco riscado: a trilha freia de verdade em "por quanto?"
i0=int((T('quanto')-.03)*SR); L=int(.20*SR); x=np.linspace(0,1,L); pos=i0+np.cumsum((1-x)**1.5); a0=pos.astype(int); f_=(pos-a0)[:,None]; fr=mus[a0]*(1-f_)+mus[a0+1]*f_; i1=int((T('quanto')+BT*.95)*SR); c=mus.copy(); c[i0:i0+L]=fr*np.linspace(1,.6,L)[:,None]; c[i0+L:i1]=0; k=int(.02*SR); c[i0+L:i0+L+k]=fr[-1]*np.linspace(.6,0,k)[:,None]; mus=c
# piscada: tudo abafa por um instante
kb=pt('07_codigo',2)+.02; n=np.arange(N)/SR; ab=np.clip(np.minimum((n-kb+.10)/.08,(kb+.13-n)/.09),0,1)[:,None]; bafo=np.stack([lp(mus[:,c],480) for c in(0,1)],1); mus=mus*(1-ab)+bafo*ab*1.1
# abaixa a trilha quando alguem fala (antecipa 60 ms), e abre espaco nos medios
mono=np.abs(voz).max(1); r=maximum_filter1d(mono,int(.05*SR)); r=np.clip(r/.10,0,1); ant=int(.06*SR); r=np.concatenate([r[ant:],np.zeros(ant)])
@njit(cache=True)
def segue(x,a,b):
    y=np.zeros(len(x)); s=0.0
    for i in range(len(x)): c=a if x[i]>s else b; s=c*s+(1-c)*x[i]; y[i]=s
    return y
d=segue(r,np.exp(-1/(.030*SR)),np.exp(-1/(.20*SR)))[:,None]; med=np.stack([bp(mus[:,c],900,4300,1) for c in(0,1)],1); G=float(os.environ.get('MUS','0')); 
nivel=np.ones(N); 
for n_,g_ in (('prisma',-2.2),('pouso',-.8),('montagem',-.3),('final',.6)): a_,b_=(int(v*SR) for v in CENA[n_]); nivel[a_:b_]*=10**(g_/20)
nivel=segue(nivel,np.exp(-1/(.02*SR)),np.exp(-1/(.02*SR)))[:,None]; nivel[:2000]=1
teto=lambda x,c:np.tanh(x/c)*c
mus2=teto((mus-.45*d*med)*nivel,1.1)*10**((G-10.4*d)/20); sfx2=teto(sfx,1.0)*10**((float(os.environ.get('FX','0'))-4.6*d)/20)
# afina fala por fala: trilha ao menos 13 dB abaixo da voz, efeitos ao menos 8 dB (medido com ponderacao K)
from scipy.signal import lfilter
def K_(x): return lfilter([1.,-2.,1.],[1,-1.99004745483398,.99007225036621],lfilter([1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585],x,axis=0),axis=0)
def afina_falas(alvo_m=13.4,alvo_e=8.2):
    global mus2,sfx2
    L_=lambda x:-.691+10*np.log10((x**2).mean(0).sum()+1e-12); kv=K_(voz); ls=[v for v in json.load(open('voz.json')) if 'pal' in v]; gm=np.zeros(N); ge=np.zeros(N)
    for it in range(3):
        km=K_(mus2*.62*10**(-gm[:,None]/20)); ke=K_(sfx2*.60*10**(-ge[:,None]/20)); dm=np.zeros(N); de=np.zeros(N)
        for v in ls:
            a,b=int(v['t0']*SR),min(N,int((v['t0']+v['dur'])*SR)); V_=L_(kv[a:b]); x,y=alvo_m-(V_-L_(km[a:b])),alvo_e-(V_-L_(ke[a:b])); a2=max(0,a-int(.05*SR)); 
            if x>0: dm[a2:b]=np.maximum(dm[a2:b],min(x*1.08,7))
            if y>0: de[a2:b]=np.maximum(de[a2:b],min(y*1.08,6))
        gm+=dm; ge+=de
    s_=lambda g:segue(g,np.exp(-1/(.025*SR)),np.exp(-1/(.12*SR)))[:,None]; print('corte extra max: trilha %.1f dB, efeitos %.1f dB'%(gm.max(),ge.max())); mus2=mus2*10**(-s_(gm)/20); sfx2=sfx2*10**(-s_(ge)/20)
afina_falas()
if __name__=='__main__':
    os.makedirs('audio',exist_ok=True)
    def grava(p,x): wavfile.write(p,SR,x.astype('f4'))
    def mede(p): r=sp.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-filter_complex','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; g=lambda k:float(re.findall(k,r)[-1]); return dict(I=g(r'I:\s+(-?[\d.]+) LUFS'),LRA=g(r'LRA:\s+(-?[\d.]+) LU'),TP=g(r'Peak:\s+(-?[\d.]+) dBFS'))
    seca=sum(v[:N] for v in st.values()); grava('audio/trilha_so.wav',seca/abs(seca).max()*.8); mix=voz+mus2*.62+sfx2*.60; mix=np.stack([hp(mix[:,c],28) for c in(0,1)],1); nf=int(.05*SR); mix[-nf:]*=np.linspace(1,0,nf)[:,None]
    for n_,y in(('voz',voz),('musica',mus2*.62),('efeitos',sfx2*.60)): grava('audio/%s.wav'%n_,y); print(n_,mede('audio/%s.wav'%n_))
    grava('audio/bruto.wav',mix); g=-14-mede('audio/bruto.wav')['I']
    for it in range(4):
        f='volume=%.2fdB,acompressor=threshold=-14dB:ratio=1.8:attack=18:release=160:knee=6:makeup=1,aresample=192000,alimiter=limit=0.83:attack=1.5:release=45:level=disabled:asc=1,aresample=48000'%g; sp.run(['ffmpeg','-y','-v','error','-i','audio/bruto.wav','-af',f,'-c:a','pcm_f32le','audio/master.wav'],check=True); r=mede('audio/master.wav'); print('ganho %.2f'%g,r)
        if abs(r['I']+14)<.12: break
        g+=(-14-r['I'])*1.05
    print('%.1fs'%(time.time()-q0))
