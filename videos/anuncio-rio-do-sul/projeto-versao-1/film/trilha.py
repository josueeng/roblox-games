"""Trilha original: um tema assobiado, e a cada agente que entra o arranjo ganha uma camada."""
from instr import *; from tempo import *
RH=np.random.default_rng(3)
hz=lambda n:nota(n)
BX={'C':('C2','G2'),'C/E':('E2','G2'),'Am':('A2','E2'),'F':('F2','C2'),'Dm':('D2','A2'),'G':('G2','D2'),'G7':('G2','D2'),'Em':('E2','B1'),'D7':('D2','A2'),'Gsus':('G2','D2')}
VC={'C':('E4','G4','C5'),'C/E':('G4','C5','E5'),'Am':('E4','A4','C5'),'F':('F4','A4','C5'),'Dm':('F4','A4','D5'),'G':('D4','G4','B4'),'G7':('F4','G4','B4'),'Em':('E4','G4','B4'),'D7':('F#4','A4','C5'),'Gsus':('D4','G4','C5')}
PD={'C':('C3','G3','E4','G4'),'C/E':('E3','G3','C4','G4'),'Am':('A2','E3','C4','G4'),'F':('F3','A3','C4','E4'),'Dm':('D3','A3','C4','F4'),'G':('G2','D3','B3','D4'),'G7':('G2','F3','B3','D4'),'Em':('E3','G3','B3','D4'),'D7':('D3','F#3','C4','A4'),'Gsus':('G2','D3','C4','D4')}
def B2(b,sw=.035): # tempo -> segundos, com leve balanco nas colcheias
    f=b-np.floor(b+1e-6); return (b+(sw if abs(f-.5)<.02 else (sw*.5 if abs(f-.25)<.02 or abs(f-.75)<.02 else 0)))*B
def H(v=.08): return 1+RH.uniform(-v,v)
class Banda:
    def __init__(s,dur): s.bat=Pista(dur); s.bax=Pista(dur); s.har=Pista(dur); s.mel=Pista(dur); s.ks=[]
    def t(s,b): return B2(b)+RH.uniform(-.0025,.0025)
    # bateria
    def bumbo(s,b,v=1.): s.bat.p(B2(b),kick(1.),.62*v,0,.02); s.ks.append(B2(b))
    def estalo(s,b,v=1.,palma=0.): 
        s.bat.p(s.t(b),snap(1.),.34*v*H(),-.12,.22)
        if palma: s.bat.p(s.t(b),clap(1.),.36*palma*v*H(),.10,.18)
    def chimbal(s,b,v=1.,ab=.03): s.bat.p(s.t(b),hat(1.,ab),.20*v*H(.15),.28,.05)
    def ganza(s,b,v=1.): s.bat.p(s.t(b),shaker(1.),.20*v*H(.15),-.34,.05)
    def virada(s,b,n=4,v=1.,f=(150,190,235,290)): [s.bat.p(s.t(b+i/n),tom(f[int(i*len(f)/n)],1.,.35),.42*v*(.7+.3*i/n),-.3+.6*i/max(1,n-1),.14) for i in range(n)]
    def rufo(s,b0,b1,v=1.,k=8):
        n=int((b1-b0)*k); [s.bat.p((b0+i/k)*B,fade(norm(bp(noise(.07),900,6500)*np.exp(-tt(.07)/.020)+.6*bp(noise(.07),180,420)*np.exp(-tt(.07)/.016)),.0004,.01),.34*v*(.18+.82*(i/n)**1.6)*(1 if i%2==0 else .82),.08,.16) for i in range(n)]
    # cama
    def baixo_(s,b,n,d=.42,v=1.): s.bax.p(s.t(b),baixo(hz(n),d*B,1.),.50*v*H(.05),0,.03)
    def pluc(s,b,c,v=1.,d=.32,k=3): s.har.p(s.t(b),cordas([hz(x) for x in VC[c][:k]],1.,d),.30*v*H(),-.30,.16)
    def mar(s,b,n,v=1.,pan=.32): s.har.p(s.t(b),marimba(hz(n),1.),.24*v*H(),pan,.16)
    def pz(s,b,n,v=1.,pan=-.15,d=.5): s.har.p(s.t(b),pizz(hz(n),d,1.),.34*v*H(),pan,.16)
    def cama(s,b0,b1,c,v=1.,cor=1500,a=.10): s.har.p(b0*B,pad([hz(x) for x in PD[c]],(b1-b0)*B-.03,1.,cor,a),.17*v,0,.22)
    def sopro(s,b,ns,d=.22,v=1.,br=2600): s.har.p(b*B,metais([hz(x) for x in ns],d,1.,br),.25*v,.12,.20)
    def gl(s,b,n,v=1.,pan=.2): s.mel.p(s.t(b),glock(hz(n),1.),.11*v*H(),pan,.30)
    def arp(s,b0,b1,c,v=1.,p=(0,1,2,1)):
        n=int(round((b1-b0)*4)); [s.har.p(s.t(b0+i/4),seq(hz(VC[c][p[i%len(p)]])*2,.085,1.),.095*v*(1 if i%4==0 else .72)*H(),.45*(-1)**i,.14) for i in range(n)]
    def tema(s,b,ns,v=1.,ass=1.,mar_=1.,gl_=1.): # (tempo,dur,nota)
        if ass: s.mel.p(b*B+.004,assobio([(a,d*.96,hz(n)) for a,d,n in ns],B),.26*v*ass,.0,.26)
        for a,d,n in ns:
            if gl_: s.gl(b+a,n,.8*v*gl_,.25)
            if mar_: s.mel.p(s.t(b+a),marimba(hz(n)/2,1.),.24*v*mar_*H(),-.18,.16)
    # compassos
    def base(s,b,n,c,v=1.,cam=1,prox=None):
        """n tempos de levada sobre o acorde c. cam = quantas camadas ja entraram (1 a 6)"""
        r,q=BX[c]
        for i in range(n):
            if i%2==0: s.bumbo(b+i,.95*v)
            else: s.estalo(b+i,v,palma=.8 if cam>=3 else .0)
            if cam>=5 and i%4==2: s.bumbo(b+i+.5,.55*v)
            s.baixo_(b+i,r if i%2==0 else q,.40,v)
            if i==n-1 and prox: # aproximacao cromatica para o proximo acorde
                s.baixo_(b+i+.5,prox,.30,.85*v)
            s.pluc(b+i+.5,c,v*(.75 if cam<2 else .95))
            if cam>=2: s.ganza(b+i,.6*v); s.ganza(b+i+.5,v)
            if cam>=4: s.chimbal(b+i+.5,v); s.ganza(b+i+.25,.5*v); s.ganza(b+i+.75,.6*v)
            if cam>=6: s.chimbal(b+i+.25,.5*v); s.chimbal(b+i+.75,.5*v)
TEMA=[(0,.5,'E6'),(.5,.5,'G6'),(1,.5,'C7'),(1.5,.5,'G6'),(2,1.,'A6'),(3,.5,'G6'),(3.5,.5,'E6'),(4,.5,'F6'),(4.5,.5,'A6'),(5,1.,'C7'),(6,.5,'B6'),(6.5,.5,'A6'),(7,1.,'G6')]
def compoe(m):
    """m: marcos em segundos vindos da animacao"""
    s=Banda(DUR+1.5); b0=lambda n,t=0:round(CENA[n][0]/B)+t; X=lambda k:m[k]/B
    # 1. gancho: ponta dos pes, espaco para a fala
    g=b0('gancho')
    for b,n,v in((1,'C3',.9),(2,'E3',.75),(3,'F3',.85),(4,'F#3',.8),(5,'G3',.95)): s.pz(g+b,n,v,-.1,.45); s.baixo_(g+b,n.replace('3','2'),.30,.62)
    for b,c in((1.5,'C'),(2.5,'C'),(3.5,'F'),(4.5,'D7')): s.pluc(g+b,c,.62)
    s.estalo(g+1,.55); s.estalo(g+3,.7); s.estalo(g+5,.8); s.ganza(g+5.5,.8); s.ganza(g+5.75,1.)
    s.gl(g+5.0,'D6',.7); s.gl(g+5.5,'G6',.9)
    # 2. equipe: relaxa... e a tensao sobe ate o prisma
    g=b0('equipe'); s.bumbo(g,.7); s.baixo_(g,'G2',.9,.8); s.cama(g,g+5,'Gsus',.75,1200,.25); s.pluc(g+.5,'Gsus',.6); s.estalo(g+1,.8); s.baixo_(g+2,'G2',.4,.7); s.pluc(g+1.5,'Gsus',.6); s.pluc(g+2.5,'G7',.65); s.estalo(g+3,.9); s.baixo_(g+3,'A2',.4,.7); s.baixo_(g+4,'B2',.4,.8)
    s.rufo(g+3,g+4.62,.85); s.pluc(g+3.5,'G7',.7); s.pluc(g+4,'G7',.8)
    # 3. prisma: explode em cor, entra o tema
    g=b0('prisma'); d=.05/B; s.bumbo(g+d,1.15); s.bat.p((g+d)*B,crash(1.),.34,.1,.2); s.sopro(g+d,('C4','E4','G4','C5'),.34,1.05,3200); s.cama(g+d,g+2,'C',.9,2200,.03); s.baixo_(g+d,'C2',.8,1.1); s.baixo_(g+1,'G2',.4,1.); s.pluc(g+.5,'C',1.); s.pluc(g+1.5,'C',1.); s.estalo(g+1,1.,.9); [s.ganza(g+i/2,.9) for i in range(1,4)]
    s.base(g+2,2,'Am',1.,5,'F2'); s.cama(g+2,g+4,'Am',.8,1900,.05); s.tema(g+d,[(a,dd,n) for a,dd,n in TEMA if a<6],1.05)
    # 4. pouso e "bora construir!"
    g=b0('pouso'); s.base(g,2,'F',1.,5); s.cama(g,g+2,'F',.7,1900,.05)
    p0=X('bora'); k=[p0,p0+.5,p0+1,p0+1.5,p0+2.]; g2=b0('design'); s.cama(g+2,g2-.15,'G',.75,1700,.04)
    s.bumbo(g+2,1.); s.baixo_(g+2,'G2',.4,1.); s.pluc(g+2.5,'G',.9); s.estalo(g+3,1.,1.); s.baixo_(g+3,'D2',.4,1.); s.pluc(g+3.5,'G7',.9); s.baixo_(g+3.5,'B2',.3,.9); s.virada(g+3.25,3,.75)
    # 5. obra: cada agente soma uma camada
    g=b0('design'); s.base(g,4,'C',.95,1); s.bumbo(g+4,.9); s.baixo_(g+4,'G2',.3,.95); s.baixo_(g+4.5,'G#2',.3,.95); s.estalo(g+4.5,.8); s.estalo(g+4.75,.95)
    g=b0('texto'); s.base(g,2,'Am',.95,2,'G2'); s.base(g+2,2,'F',.95,2,'E2'); [s.pz(g+a,n,.62,.25,.35) for a,n in((0,'E5'),(.5,'A5'),(1,'C6'),(1.5,'A5'),(2,'F5'),(2.5,'A5'),(3,'C6'),(3.5,'D6'))]
    g=b0('fotos'); f=X('foto'); s.bumbo(g,.95); s.baixo_(g,'D2',.4,.95); s.pluc(g+.5,'Dm',.8); s.ganza(g+.5,.8); s.gl(g+.25,'D6',.6); s.gl(g+.5,'F6',.7); s.gl(g+.75,'A6',.8) # para o ar enquanto a pizza voa
    s.bumbo(f,1.05); s.sopro(f,('F4','A4','D5'),.20,.55); g3=np.ceil(f+.2); s.base(g3,int(g+4-g3),'G' if g3>=g+2 else 'Dm',.95,3); s.estalo(g+4,1.,.9); s.baixo_(g+4,'G2',.3,.9); s.baixo_(g+4.5,'D#2',.3,.9); s.virada(g+4.25,3,.55); s.cama(g+2,g+5,'G',.45,1300,.1)
    g=b0('codigo'); s.base(g,2,'Em',.95,4,'G#2'); s.base(g+2,2,'Am',.95,4,'G2'); s.arp(g,g+2,'Em',.95); s.arp(g+2,g+4,'Am',1.05,(0,1,2,1)); s.cama(g,g+4,'Em',.0)
    g=b0('zap'); s.base(g,2,'F',1.,5,'F#2'); s.base(g+2,2,'G',1.,5); s.arp(g,g+2,'F',.7); s.arp(g+2,g+4,'G7',.85); [s.mar(g+a,n,.9) for a,n in((0,'F5'),(.5,'A5'),(1,'C6'),(1.5,'D6'),(2,'B5'),(2.5,'D6'),(3,'G6'),(3.5,'F6'))]; s.cama(g+2,g+4,'G',.55,1500,.1)
    # 6. no ar: rufa, segura e solta
    g=b0('noar'); p=X('press'); s.rufo(g,p-.22,1.1); s.cama(g,p-.25,'Gsus',.75,1300,.05); s.baixo_(g,'G2',min(.8,p-g-.2),.9); s.bumbo(p,1.2); s.bat.p(p*B,crash(1.),.40,-.1,.22); s.sopro(p,('C4','E4','G4','C5','E5'),.42,1.15,3600); s.baixo_(p,'C2',.7,1.15); s.cama(p,np.ceil(p),'C',1.,2400,.01)
    g1=int(np.ceil(p+.25)); fim=b0('quanto'); PR=[('C',2),('Am',2),('F',2),('G',2)]; b=g1
    while b<fim:
        for c,n in PR:
            n=min(n,fim-b); 
            if n<=0: break
            s.base(b,n,c,1.,6); s.cama(b,b+n,c,.75,2000,.03); s.arp(b,b+n,c,.65); b+=n
    s.tema(g1,[(a,min(dd,fim-g1-a-.06),n) for a,dd,n in TEMA if a<fim-g1-.1],1.12); [s.sopro(b0('montagem',i),[x for x in VC[['F','F','G','G','G7'][i]]],.12,.45,2600) for i in range(0)]
    # 7. por quanto? silencio, so os passos
    g=fim; [s.pz(g+a,n,v,0,.4) for a,n,v in((1.0,'E3',.55),(2.0,'D#3',.55),(3.0,'D3',.6))]; [s.bat.p(B2(g+a),marimba(f,1.,.12),.16,pn,.25) for a,f,pn in((1.5,1320,-.4),(2.5,1175,.4),(3.5,1320,-.4))]
    # 8. trezentos reais
    g=b0('preco'); d=.10/B; s.bumbo(g+d,1.25); s.bat.p((g+d)*B,crash(1.,2.2),.36,0,.25); s.sopro(g+d,('C3','G3','E4','G4','C5'),.50,1.05,2600); s.baixo_(g+d,'C2',1.2,1.2); s.cama(g+d,g+2.9,'C',.85,1500,.02); [s.gl(g+d+.12*i,n,.9-.05*i,-.4+.13*i) for i,n in enumerate(('C6','E6','G6','C7','E7','G7'))]
    s.estalo(g+2,1.); s.baixo_(g+2,'G2',.35,.8); s.baixo_(g+2.5,'B2',.35,.85)
    # 9. so?!
    g=b0('so'); s.bumbo(g+.05,1.05); s.sopro(g+.05,('D#4','F#4','A4','C5'),.30,.95,3400); s.baixo_(g+.05,'F#2',.6,1.); s.virada(g+1,4,.8); s.estalo(g+1.5,.8)
    # 10. mapa: largo e quente
    g=b0('regiao'); L=X('pousa'); r=X('regiao'); e=b0('final')
    s.cama(g,L,'F',.95,1300,.25); s.baixo_(g,'F2',1.2,.7); s.cama(L,r,'C/E',1.,1700,.03); s.baixo_(L,'E2',1.2,1.); s.bumbo(L,1.1)
    lim=[(r,'F'),(r+1.6,'G'),(r+3.0,'Am')]; seg_=[x for x in lim if x[0]<X('trezentos')-.4]; bordas=[x[0] for x in seg_]+[X('trezentos')]; [s.cama(bordas[i],bordas[i+1],seg_[i][1],1.,1900,.04) for i in range(len(seg_))]; [s.baixo_(bordas[i],BX[seg_[i][1]][0],.9,1.) for i in range(len(seg_))]
    s.cama(X('trezentos'),e-.1,'G',1.05,2100,.03); s.baixo_(X('trezentos'),'G2',.9,1.); 
    for b in range(int(np.ceil(L)),e): s.bumbo(b,.62) if (b-e)%2==0 else s.estalo(b,.75,.35); s.ganza(b+.5,.75); s.ganza(b,.45)
    for i in range(int((e-np.ceil(r))*2)): b=np.ceil(r)+i/2; c='F' if b<r+1.6 else ('G' if b<r+3. or b>=X('trezentos') else 'Am'); s.mar(b,VC[c][(0,1,2,1)[i%4]].replace('4','5') if i%2 else VC[c][(0,1,2,1)[i%4]],.55,.3*(-1)**i)
    s.rufo(e-1,e-.08,.55); s.baixo_(e-.5,'B2',.3,.9)
    # 11. assinatura
    g=e; s.bumbo(g,1.1); s.bat.p(g*B,crash(1.),.26,.1,.22); b=g
    for c,n,q in(('C',2,4),('Am',2,4),('F',2,4),('G',2,4),('F',2,6),('G',2,6)): s.base(b,n,c,.92 if q<5 else .98,q); s.cama(b,b+n,c,.75,1900,.03); b+=n
    s.tema(g,TEMA,.62,ass=.0,mar_=1.1,gl_=.55); s.tema(g+8,[(a-4,d,n) for a,d,n in TEMA if a>=4],1.05) # depois da ultima fala o assobio volta
    f=g+12; s.tema(f,[(0,.5,'G6'),(.5,.5,'B6'),(1.,1.35,'C7')],1.1); s.bumbo(f,1.); s.estalo(f+.5,.9,.6); s.baixo_(f,'G2',.4,1.); s.baixo_(f+.5,'B2',.4,1.); s.pluc(f,'G7',.9); s.pluc(f+.5,'G7',.9)
    s.bumbo(f+1,1.2); s.bat.p((f+1)*B,crash(1.,1.4),.24,0,.22); s.baixo_(f+1,'C2',1.1,1.15); s.sopro(f+1,('E4','G4','C5'),.30,.75); s.cama(f+1,f+2.1,'C',.9,2000,.02); s.pluc(f+1,'C',1.); [s.gl(f+1+.08*i,n,.8,.1*i) for i,n in enumerate(('C6','E6','G6','C7'))]
    # bombeio leve do bumbo sobre baixo e cama
    n=len(s.bax.x); dk=np.ones(n)
    for t in s.ks: i=int(t*SR); j=min(n,i+int(.35*SR)); dk[i:j]=np.minimum(dk[i:j],1-.42*np.exp(-np.arange(j-i)/(.075*SR)))
    I=ir(1.25,.9,5); bat=s.bat.fim(I); bax=s.bax.fim(I)*dk[:,None]; har=s.har.fim(I)*(.35+.65*dk)[:,None]; mel=s.mel.fim(ir(1.7,1.,9,.02)); return dict(bat=bat,bax=bax,har=har,mel=mel)
if __name__=='__main__':
    import time; from scipy.io import wavfile; q=time.time(); m=dict(bora=T('pouso',1.75),foto=T('fotos')+.58,press=T('noar')+.52,pousa=T('regiao')+.6,regiao=T('regiao')+1.4,trezentos=T('regiao')+3.); st=compoe(m)
    for k,v in st.items(): print(k,v.shape,'pico %.2f rms %.3f'%(np.abs(v).max(),np.sqrt((v**2).mean())))
    y=sum(st.values()); print('soma pico %.2f'%np.abs(y).max(),'%.1fs'%(time.time()-q)); wavfile.write('audio/trilha_teste.wav',SR,(y/np.abs(y).max()*.9).astype('f4'))
