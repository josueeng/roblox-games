"""Linha do tempo: 13 quadros por tempo (138,46 BPM a 30 fps)."""
FPS=30; Q=13; B=Q/FPS
_c=[('gancho',6),('equipe',5),('prisma',4),('pouso',4),('design',5),('texto',4),('fotos',5),('codigo',4),('zap',4),('noar',5),('montagem',5),('quanto',4),('preco',3),('so',2),('regiao',9),('final',11)]
CENA={}; b=0
for n,d in _c: CENA[n]=(b*B,(b+d)*B); b+=d
NB=b; NF=b*Q; DUR=NF/FPS; ORDEM=[n for n,_ in _c]
def T(n,tempo=0.): return CENA[n][0]+tempo*B
def cena(t):
    for n in ORDEM:
        if t<CENA[n][1]: return n,t-CENA[n][0]
    return ORDEM[-1],t-CENA[ORDEM[-1]][0]
# fala: (arquivo, quem, inicio, balao(s))
FALA=[('01_luz_ei','luz',T('gancho')+.10),('02_luz_equipe','luz',T('equipe')+.06),('03_bora','todos',T('pouso',1.75)),('04_design','design',T('design')+.22),('05_texto','texto',T('texto')+.02),
 ('06_fotos','fotos',T('fotos')+.35),('07_codigo','codigo',T('codigo')+.10),('08_zap','zap',T('zap')+.08),('09_publicar','publicar',T('noar')+.02),('10_design_quanto','design',T('quanto')+.06),('11_texto_300','texto',T('preco')+.03),
 ('12_so','todos',T('so')+.02),('13_luz_regiao','luz',T('regiao')+.08),('14a_luz','luz',T('final')+.30),('14b_luz','luz',T('final')+2.35)]
if __name__=='__main__':
    print('%.2f s, %d quadros'%(DUR,NF)); [print('%-9s %6.2f  %6.2f'%(n,*CENA[n])) for n in ORDEM]
