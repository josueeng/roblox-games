# Direção de cada aula: pausas, planos de câmera, lousa, letreiros e sons, sempre presos às palavras faladas.
import os, numpy as np
from quadro import folheto, letreiro, COR
from lousa import Lousa
# respiro depois de cada fala (segundos); 'ini' = antes da primeira, 'fim' = depois da última
PAUSA = {
 1: dict(ini=.10, a=.18, b=.30, c=.22, d=.22, e=.12, f=.20, g=2.22, h=.25, i=.55, j=.42, k=.55, fim=.75),
 2: dict(ini=.10, a=.35, b=.15, c=.15, m=.20, d=.15, e=.75, f=.22, g=.30, h=.45, i=.95, j=.25, k=.45, fim=.75),
 3: dict(ini=.10, a=.35, b=.20, c=.20, d=.20, e=.20, m=.28, f=.35, g=1.25, h=.35, i=.25, j=1.25, k=.45, fim=.75),
 4: dict(ini=.10, a=.18, b=.45, c=.20, d=.20, m=.22, e=.25, f=2.32, g=.30, h=.25, i=.28, n=1.05, j=.30, k=.45, fim=.75),
 5: dict(ini=.10, a=.30, b=.75, c=.22, d=.15, m=.35, e=.15, n=.45, f=.35, g=.60, h=.40, i=.45, j=.30, k=.28, fim=.75),
}
ACELERA = {}
ZURRO = {0: ('1550', 2.95, 1.50), 1: ('1549', 1.62, 1.35)}   # gravação, começo e duração (aula par / ímpar)
class T:   # tempo das palavras
    def __init__(s, L): s.F = {f['id']: f for f in L['falas']}; s.fim = L['fim']
    def pos(s, i, k): return s.F[i]['pal'][k]['a']   # começo da palavra número k da fala
    def __call__(s, i, w=None, n=1, fim=False):
        f = s.F[i]
        if w is None: return f['t1'] if fim else f['t0']
        k = [p for p in f['pal'] if w.lower() in p['w'].lower()]; assert len(k) >= n, (i, w, [p['w'] for p in f['pal']]); return k[n - 1]['b' if fim else 'a']
def qd(L_, **k): return dict(t0=L_.t0, t1=L_.t1, im=L_.em, treme=L_.treme, **k)
def fo(a, v, c, t0, t1, **k):
    im = np.asarray(folheto(a, v, c)); return dict(t0=t0, t1=t1, im=lambda t: im, **k)
def dirige(n, L): return globals()[f'aula{n}'](T(L))
AULA, PERTO, MEIO, AULAJ = (540, 1090), (540, 840), (540, 900), (540, 1150)   # onde o rosto fica na tela: com lousa, de perto, solto
def pl(t0, placa, z, alvo=MEIO, **k): return dict(t0=max(0, t0), placa=placa, z=z, alvo=alvo, nome='%s_%04d' % (placa, round(max(0, t0) * 25)), **k)
MUDA = os.path.dirname(os.path.abspath(__file__)) + '/fala/r_sp_testa_muda.mp4'
def muda(t0, z=(1.06, 1.16), alvo=(540, 1130)): return pl(t0, 'sp_testa', z, alvo, sem_fala=True, clipe=MUDA)   # mão na testa, calado: a batida final
def let(s, a, b, x, y, tam=150, **k):
    e = {c: k.pop(c) for c in ('cor', 'borda', 'larg', 'n') if c in k}; return dict(im=np.asarray(letreiro(s, tam, **e)), a=a, b=b, x=x, y=y, **k)
AGUA, BRANCO = (120, 232, 214), (255, 250, 240)
AMA, VERM, AZUL, VERDE = (255, 211, 74), (255, 92, 70), (120, 206, 250), (166, 232, 140)
def aula1(T):
    q = Lousa(maxc=24, h=440).entra(T('e') + .15)
    q.digita(T('e', 'print') - .05, 0, 'print', vel=16); q.digita(T('f', 'parêntese'), 0, '('); q.digita(T('f', 'aspas') + .05, 0, '"')
    q.digita(T('f', 'bota'), 0, 'Fiado só amanhã', ate=T('f', 'Abriu') - .08); q.digita(T('f', 'Abriu') + .1, 0, '"'); q.digita(T('f', 'fechou') + .1, 0, ')')
    e = T('g', fim=True); q.tira(e + .02, 0, 22, 1); q.tira(e + .17, 0, 6, 1); er = e + .50
    q.erro(er, T('i', 'Bota') + .35, {0: (6, 14)}).tela(er, [('SyntaxError: invalid syntax', 'erro')], 'erro')
    x = q.insere(T('i', 'Bota') + .10, 0, 6, '"'); q.insere(T('i', 'aspas') + .10, 0, 22, '"'); r = T('i', 'Roda', fim=True) + .06; q.tela(T('i', 'Bota') + .3, None); q.tela(r, [('Fiado só amanhã', 'saida')], 'ding'); q.sai(T('j') - .20)
    d = Lousa(maxc=24, h=440).entra(T('l') + .10); d.digita(T('l', 'manda'), 0, 'print("teu nome")', ate=T('l', 'nome') + .2); d.tela(T('l', 'nome', fim=True) + .05, [('teu nome', 'saida')], 'ding'); d.sai(T('l', 'próxima') - .32)
    pn = [pl(0, 'sp_hook', (1.02, 1.08), (540, 1070), soco=[(T('a', 'esse'), 1.10)]),
          pl(T('a', 'Já'), 'sp_base', (1.62, 1.70), PERTO, soco=[(T('a', 'não'), 1.14)]),
          pl(T('b') - .08, 'sp_base', (1.12, 1.18), AULA),
          pl(T('c') - .10, 'jn1', (1.18, 1.26)),
          pl(T('d') - .06, 'sp_lado', (1.40, 1.46), PERTO, soco=[(T('d', 'Burro', 2), 1.10), (T('d', 'nem'), 1.12)]),
          pl(T('e') - .04, 'sp_base', (1.12, 1.24), AULA, soco=[(T('f', 'Ou') - .02, 1.16)]),
          pl(T('g') - .10, 'jn1', (1.30, 1.36), AULA),
          pl(er + .30, 'jumento', (1.0, 1.07), (540, 1205), sem_fala=True, tranco=er + .34),
          pl(T('h') - .10, 'sp_lado', (1.16, 1.22), AULA),
          pl(T('i') - .10, 'sp_dedo', (1.10, 1.18), AULA),
          pl(T('i', 'Até') - .06, 'sp_base', (1.78, 1.90), (540, 1120)),
          pl(T('j') - .14, 'jn1', (1.22, 1.30)),
          pl(T('k') - .06, 'sp_riso', (1.36, 1.48), PERTO),
          pl(T('l') - .10, 'sp_base', (1.12, 1.18), AULA),
          pl(T('l', 'próxima') - .10, 'sp_dedo', (1.10, 1.16), AULA),
          pl(T('l', 'Porque') - .05, 'sp_lado', (1.12, 1.20), (540, 1140)), muda(T('l', 'desisti', fim=True) + .06)]
    return dict(planos=pn, quadros=[fo(1, 'MANDA', 'print', T('b') + .02, T('c') - .30), qd(q), qd(d), fo(2, 'GUARDA', 'variável', T('l', 'próxima') + .12, None)],
        letras=[let('EI!', -.5, T('a', 'Para') - .03, 540, 400, 330, ang=-4, larg=15), let('PARA', T('a', 'Para') - .03, T('a', 'Já') - .06, 540, 330, 190, ang=3), let('ESSE DEDO!', T('a', 'esse') - .03, T('a', 'Já') - .06, 540, 505, 190, ang=3)],
        clarao=[(er, er + .45, (40, 30, 200), .45)], sem_legenda=lambda t: t < T('a', 'Já') - .06,
        sons=q.sons + d.sons + [(T('a') + 0., 'soco', -4), (T('b') + .12, 'pendura'), (T('l', 'próxima') + .22, 'pendura'), (er + .30, 'jumento')],
        musica=[(T('a', 'Já') - .02, er - .02), (T('h') - .05, T('i', 'Até') - .12), (T('j') - .12, T('k') - .10), (T('l') - .10, T('l', 'Porque') - .08)], estouro=[T('l', 'desisti', fim=True) + .05])
def aula2(T):
    q = Lousa(maxc=29).entra(T('c') - .28)
    q.digita(T('c', 'Preço') + .02, 0, 'preco'); q.digita(T('c', 'igual'), 0, ' = '); q.digita(T('c', 'cinco'), 0, '5'); q.realca(T('c', 'Esse'), T('c', 'guarda', fim=True) + .1, 0)
    s1, s3 = T('m', 'espaço') - .30, T('m', 'cedilha') - .20; s2 = max(s1 + .75, T('m', 'vai') - .05); q.insere(s1, 0, 3, ' '); q.erro(s1 + .06, s2, {0: (0, 6)}); q.tira(s2, 0, 3, 1); q.tira(s3, 0, 3, 1); q.insere(s3 + .04, 0, 3, 'ç'); s4 = max(s3 + .8, T('m', 'poesia') - .10); q.tira(s4, 0, 3, 1); q.insere(s4 + .07, 0, 3, 'c'); q.realca(T('m') + .02, T('m', fim=True) + .05, 0)
    q.digita(T('d', 'Cliente') + .02, 1, 'cliente'); q.digita(T('d', 'igual'), 1, ' = '); q.digita(T('d', 'Juninho'), 1, '"Juninho"', vel=22); q.realca(T('d', 'Texto'), T('d', 'Número') - .05, 1); q.realca(T('d', 'Número'), T('d', 'sem', fim=True) + .05, 0)
    q.digita(T('e', 'Quantidade') + .02, 2, 'quantidade = ', vel=24); q.digita(T('e', 'três'), 2, '3'); q.digita(T('e', 'conta') + .02, 3, 'conta = ', vel=24); q.digita(T('e', 'preço'), 3, 'preco', vel=22); q.digita(T('e', 'vezes'), 3, ' * '); q.digita(T('e', 'quantidade', 2), 3, 'quantidade', vel=22)
    e = T('e', 'conta', 2, fim=True); q.digita(e + .10, 4, 'print(cliente, "deve", conta)', ate=T('e', fim=True) + .35); r = T('f') - .12; q.tela(r, [('Juninho deve 15', 'saida')], 'caixa')
    s = T('i', 'troca'); q.realca(T('i', 'preço') - .05, T('j'), 0); q.tira(s, 0, 8, 1); q.digita(s + .22, 0, '8'); r2 = T('i', fim=True) + .42; q.tela(s + .1, None); q.tela(r2, [('Juninho deve 24', 'erro')], 'caixa'); q.sai(T('l') - .30)
    d = Lousa(maxc=22, h=440).entra(T('l') + .05); d.digita(T('l', 'bota'), 0, 'idade = 19', ate=T('l', 'lata') + .1); d.sai(T('l', 'próxima') - .32)
    ou, ng = T('a', 'ou') - .03, T('a', 'Ninguém') - .06; ab = [let('ISSO AQUI É', -.5, ou, 540, 318, 130, ang=-3), let('AÇÚCAR?', T('a', 'açúcar') - .04, ou, 540, 482, 200, ang=-3, cor=BRANCO), let('OU VENENO', ou, ng, 540, 318, 140, ang=3), let('DE RATO?!', T('a', 'rato') - .12, ng, 540, 486, 205, ang=3, cor=VERM)]
    pn = [pl(0, 'sp_lata', (1.07, 1.15), (604, 930), soco=[(T('a', 'veneno') - .02, 1.10), (T('a', 'Não') - .02, 1.12)]),
          pl(T('b') - .08, 'sp_base', (1.12, 1.16), AULA),
          pl(T('b', 'Uma') - .06, 'lata', (1.06, 1.14), (540, 960), sem_fala=True, efeito='lata1'),
          pl(T('c') - .08, 'sp_base', (1.12, 1.20), AULA, soco=[(T('c', 'Esse') - .02, 1.12)]),
          pl(T('m') - .06, 'sp_lado', (1.16, 1.24), AULA, soco=[(T('m', 'poesia') - .04, 1.10)]),
          pl(T('d') - .06, 'sp_dedo', (1.08, 1.16), AULA),
          pl(T('e') - .05, 'sp_base', (1.14, 1.24), AULA, soco=[(T('e', 'tu') - .02, 1.14)]),
          pl(T('f') - .10, 'sp_riso', (1.14, 1.20), AULA),
          pl(T('g') - .10, 'jn_susto', (1.07, 1.13), AULAJ),
          pl(T('h') - .06, 'sp_cad', (1.16, 1.24), AULA),
          pl(T('i') - .08, 'sp_base', (1.14, 1.20), AULA),
          pl(T('i', 'troca') - .05, 'lata', (1.10, 1.15), (540, 1152), sem_fala=True, efeito='lata2'),
          pl(T('i', fim=True) + .20, 'sp_riso', (1.12, 1.16), AULA),
          pl(T('j') - .12, 'jn_susto', (1.20, 1.27), AULAJ),
          pl(T('k') - .06, 'sp_lado', (1.20, 1.28), AULA, soco=[(T('k', 'dívida') - .02, 1.10)]),
          pl(T('l') - .08, 'sp_base', (1.12, 1.18), AULA),
          pl(T('l', 'próxima') - .10, 'sp_dedo', (1.10, 1.16), AULA),
          pl(T.pos('l', 16) - .08, 'sp_hook', (1.00, 1.08), (540, 1090))]
    return dict(planos=pn, quadros=[fo(2, 'GUARDA', 'variável', T('b') + .02, T('b', 'Uma') - .20), qd(q), qd(d), fo(3, 'PERGUNTA', 'input', T('l', 'próxima') + .12, None)],
        letras=ab, sem_legenda=lambda t: t < ng, sons=q.sons + d.sons + [(x['a'], 'pop') for x in ab if x['a'] > 0] + [(T('a') - .02, 'lata', -3), (T('b') + .12, 'pendura'), (T('b', 'guardar') + .05, 'lata', -4), (T('b', 'guardar') - .62, 'papel', -2), (T('i', 'troca') + .42, 'papel'), (T('i', 'troca') + .72, 'papel', -2), (T('i', 'troca') + 1.30, 'lata', -4), (T('l', 'próxima') + .22, 'pendura')],
        musica=[(T('a') + .02, T('f') - .16), (T('g') - .10, T('h') - .08), (T('i') - .06, T('i', fim=True) + .38), (T('k') - .05, T.pos('l', 16) - .10)], estouro=[T('l', fim=True) + .05],
        lata=dict(nome=T('b', 'nome') - .25, valor=T('b', 'guardar') - .1, troca=T('i', 'troca') + .10))
def aula3(T):
    q = Lousa(maxc=33, tam=40, h=600, linhas=['preco = 5']).entra(T('c') - .28)
    q.digita(T('c', 'pergunta') - .1, 1, 'nome = input("Quem é? ")', ate=T('c', 'espera') + .1); q.tela(T('c', 'espera') + .15, [[('Quem é? ', 'txt')]], 'tecla')
    resp = lambda t0, base, s, antes=(): [q.tela(t0 + k * .07, [*antes, [(base, 'txt'), (s[:k + 1], 'aviso')]], 'tecla') for k in range(len(s))]
    resp(T('e', 'responder') + .1, 'Quem é? ', 'Juninho'); A = [[('Quem é? ', 'txt'), ('Juninho', 'aviso')]]
    q.realca(T('m') - .02, T('m', fim=True) + .05, 1)
    q.digita(T('f', 'pergunta') - .1, 2, 'quantos = input("Quantos? ")', ate=T('f', 'guaranás') + .25); q.digita(T('f', 'faz') + .05, 3, 'conta = quantos * preco', ate=T('f', 'conta') + .35); q.digita(T('f', 'conta') + .40, 4, 'print(nome, "deve", conta)', ate=T('f', fim=True) - .02)
    q.tela(T('f', fim=True) + .08, [*A, [('Quantos? ', 'txt')]]); resp(T('g') + .12, 'Quantos? ', '2', A); B = [*A, [('Quantos? ', 'txt'), ('2', 'aviso')]]
    r = T('g', fim=True) + .55; q.tela(r, [*B, ('Juninho deve 22222', 'erro')], 'caixa')
    q.realca(T('j', 'input') - .1, T('j', 'Bota') - .05, 2); q.insere(T('j', 'Bota') + .25, 2, 10, 'int(', vel=11); q.insere(T('j', 'frente') + .1, 2, 32, ')'); q.realca(T('j', 'Bota'), T('k') - .2, 2)
    q.tela(T('j', 'Bota'), None); q.tela(T('j', fim=True) + .35, [*B]); q.tela(T('j', fim=True) + .75, [*B, ('Juninho deve 10', 'saida')], 'ding'); q.sai(T('l') - .30)
    d = Lousa(maxc=32, h=440).entra(T('l') + .05); d.digita(T('l', 'pergunta'), 0, 'idade = input("Sogra, idade? ")', ate=T('l', 'sogra') + .5); d.sai(T('l', 'próxima') - .32)
    v = T('j', 'cinco', 2) - .75; dois = [let('2', v + k * .17, T('j', 'Bota') - .06, 250 + 145 * k, 905, 230, cor=VERM, ang=(-6, 4, -3, 6, -4)[k]) for k in range(5)]
    f1, f2, f3 = T.pos('a', 4) - .06, T.pos('a', 10) - .05, T('b') - .08; ab = [let('PROGRAMA QUE', -.5, f1, 540, 318, 122, ang=-3), let('SÓ FALA...', T('a', 'só') - .04, f1, 540, 478, 200, ang=-3), let('É MEU', f2, f3, 540, 318, 150, ang=3), let('CUNHADO!', T('a', 'cunhado') - .04, f3, 540, 486, 215, ang=3, cor=VERM)]
    pn = [pl(0, 'sp_hook', (1.02, 1.10), (540, 1040), soco=[(T('a', 'não', 1) - .02, 1.08), (T('a', 'cunhado') - .04, 1.12)]),
          pl(T('b') - .08, 'sp_base', (1.12, 1.18), AULA),
          pl(T('c') - .06, 'sp_dedo', (1.08, 1.14), AULA),
          pl(T('c', 'Calado') - .06, 'sp_lado', (1.20, 1.28), AULA),
          pl(T('d') - .10, 'jn1', (1.11, 1.16), AULAJ),
          pl(T('e') - .06, 'sp_base', (1.16, 1.24), AULA, soco=[(T('e', 'Comigo') - .02, 1.14)]),
          pl(T('m') - .08, 'lata', (1.10, 1.15), (540, 1152), sem_fala=True, efeito='lata3'),
          pl(T.pos('m', 8) - .06, 'sp_lado', (1.18, 1.24), AULA, soco=[(T.pos('m', 13) - .04, 1.12)]),
          pl(T('f') - .06, 'sp_dedo', (1.10, 1.18), AULA),
          pl(T('g') - .12, 'jn1', (1.14, 1.20), AULAJ),
          pl(r - .05, 'sp_cad', (1.14, 1.20), AULA, soco=[(T('h', 'Paga') - .02, 1.18)]),
          pl(T('i') - .10, 'jn_susto', (1.18, 1.25), AULAJ),
          pl(T('j') - .06, 'sp_base', (1.12, 1.22), AULA),
          pl(T('j', 'Bota') - .05, 'sp_dedo', (1.10, 1.16), AULA),
          pl(T('k') - .08, 'sp_lado', (1.14, 1.20), AULA),
          pl(T('k', 'Eu') - .06, 'sp_riso', (1.22, 1.30), AULA),
          pl(T('l') - .08, 'sp_base', (1.12, 1.18), AULA),
          pl(T('l', 'próxima') - .10, 'sp_dedo', (1.10, 1.18), AULA)]
    return dict(planos=pn, quadros=[fo(3, 'PERGUNTA', 'input', T('b') + .02, T('c') - .34), qd(q), qd(d), fo(4, 'DECIDE', 'if / else', T('l', 'próxima') + .12, None)],
        lata=dict(txt='nome', novo='Juninho', nome=-9, troca=T('m', 'dentro') - 1.02), letras=ab + dois, sem_legenda=lambda t: t < f1 or f2 - .01 <= t < f3, clarao=[(r, r + .35, (40, 30, 200), .32)], sons=q.sons + d.sons + [(T('a') - .02, 'soco', -4), (T('b') + .12, 'pendura'), (T('l', 'próxima') + .22, 'pendura')] + [(x['a'], 'pop') for x in ab if x['a'] > 0] + [(v + k * .17, 'pop') for k in range(5)] + [(T('m', 'dentro') - .46, 'papel', -2), (T('m', 'dentro') + .18, 'lata', -4)],
        musica=[(T('a') + .02, T('c', 'Calado') - .12), (T('e') - .05, r - .04), (T('j') - .06, T('j', fim=True) + .70), (T('l') - .08, T('l', fim=True) + .05)], estouro=[T('l', fim=True) + .10])
def aula4(T):
    L0 = ['if dinheiro >= conta:', '    print("Pode levar")', 'else:', '    print("Rua!")']
    q = Lousa(ini=7, maxc=24).entra(T('d') - .30)
    q.digita(T('d', 'Se') + .02, 0, 'if'); q.digita(T('d', 'dinheiro'), 0, ' dinheiro', vel=24); q.digita(T('d', 'maior'), 0, ' >= ', vel=12); q.digita(T('d', 'conta'), 0, 'conta:', vel=22)
    q.digita(T('d', 'pode') + .02, 1, '    print("Pode levar")', ate=T('d', 'levar', fim=True) + .1); q.digita(T('d', 'Senão') + .02, 2, 'else:', vel=18); q.digita(T('d', 'rua') - .02, 3, '    print("Rua!")', ate=T('d', fim=True) + .18)
    q.realca(T('m') - .02, T('m', fim=True) + .15, 0); q.tira(T('m', 'só') - .02, 0, 13, 1); q.insere(T('m', fim=True) - .05, 0, 13, '=')
    q.recuo(T('e', 'espaço') - .1, T('e', fim=True) + .1, 1, 3); q.realca(T('e', 'dentro') - .1, T('e', 'fora') - .5, 1); q.esmaece(T('e', 'fora') - .2, T('e', fim=True) + .1, 1, 3)
    e = T('f', fim=True); q.tira(e + .03, 1, 0, 4, vel=22); er = e + .52; q.erro(er, T('h', 'Arruma') + .3, {1: (0, 5)}).tela(er, [('IndentationError', 'erro')], 'erro')
    q.insere(T('h', 'Arruma') + .15, 1, 0, '    ', vel=14); q.tela(T('h', 'Arruma') + .3, None); q.tela(T('h', 'Quanto') - .05, [[('Quanto tu tem? ', 'txt')]], 'tecla'); q.tela(T('i', 'nove') + .1, [[('Quanto tu tem? ', 'txt'), ('9', 'aviso')]], 'tecla')
    r = T('n', fim=True) + .32; q.realca(T('n') - .05, T('n', 'Então') - .08, 0); q.realca(T('n', 'Então') - .04, r, 2); q.realca(r + .05, T('k') - .2, 3); q.tela(r, [[('Quanto tu tem? ', 'txt'), ('9', 'aviso')], ('Rua!', 'erro')], 'porta'); q.sai(T('l') - .30)
    d = Lousa(maxc=26, h=440).entra(T('l') + .05); d.digita(T('l', 'faz'), 0, 'if nota >= 7:', ate=T('l', 'decidir')); d.digita(T('l', 'tu'), 1, '    print("Tem doce")', ate=T('l', 'sobremesa', fim=True) + .15); d.sai(T('l', 'próxima') - .32)
    pn = [pl(0, 'jn1', (1.24, 1.32), (540, 930)),
          pl(T('b') - .08, 'sp_lado', (1.42, 1.50), PERTO, soco=[(T('b', 'leva') - .02, 1.05)]),
          pl(T('b', 'rua') - .10, 'sp_hook', (1.12, 1.20), (540, 1000), tranco=T('b', 'rua')),
          pl(T('b', 'Pronto') - .06, 'sp_base', (1.14, 1.20), AULA),
          pl(T('c') - .06, 'sp_base', (1.40, 1.46), AULA, soco=[(T('c', 'Else') - .04, 1.08)]),
          pl(T('d') - .06, 'sp_dedo', (1.10, 1.18), AULA),
          pl(T('m') - .06, 'sp_lado', (1.18, 1.26), AULA, soco=[(T('m', 'morre') - .04, 1.10)]),
          pl(T('e') - .06, 'sp_base', (1.12, 1.22), AULA, soco=[(T('e', 'Quem', 2) - .02, 1.12)]),
          pl(T('f') - .10, 'jn1', (1.14, 1.20), AULAJ),
          pl(er + .28, 'jumento', (1.0, 1.07), (540, 1205), sem_fala=True, tranco=er + .32),
          pl(T('g') - .08, 'sp_hook', (1.00, 1.08), (540, 1090)),
          pl(T('h') - .06, 'sp_base', (1.14, 1.20), AULA),
          pl(T('i') - .12, 'jn_triste', (1.11, 1.16), AULAJ),
          pl(T('n') - .08, 'sp_cad', (1.14, 1.22), AULA, soco=[(T('n', 'Não') - .04, 1.08)]),
          pl(r + .02, 'sp_riso', (1.14, 1.18), AULA),
          pl(T('j') - .10, 'jn_susto', (1.14, 1.21), AULAJ),
          pl(T('k') - .06, 'sp_lado', (1.20, 1.30), AULA, soco=[(T('k', 'gosto') - .04, 1.10)]),
          pl(T('l') - .08, 'sp_base', (1.12, 1.18), AULA),
          pl(T('l', 'próxima') - .10, 'sp_dedo', (1.10, 1.14), AULA),
          pl(T('l', 'Que') - .06, 'sp_lado', (1.12, 1.20), (540, 1140)), muda(T('l', fim=True) + .06)]
    a1, a2, a3 = T('b') - .08, T('b', 'rua') - .04, T('b', 'Pronto') - .06; ab = [let('SEU PACIÊNCIA,', -.5, a1, 540, 318, 118, ang=-2, cor=AGUA), let('VENDE FIADO?', T('a', 'vende') - .04, a1, 540, 474, 168, ang=-2, cor=AGUA), let('RUA!', a2, a3, 540, 400, 360, ang=-5, larg=16, cor=VERM)]
    lt = [let('if', T('c', 'If') - .03, T('d') - .12, 330, 300, 160, n='monox', cor=VERM), let('= SE', T('c', 'se') - .03, T('d') - .12, 690, 300, 160), let('else', T('c', 'Else') - .03, T('d') - .12, 290, 490, 145, n='monox', cor=VERM), let('= SENÃO', T('c', 'senão') - .03, T('d') - .12, 740, 490, 145)]
    return dict(planos=pn, quadros=[fo(4, 'DECIDE', 'if / else', T('b', 'Pronto') + .02, T('c') - .34), qd(q), qd(d), fo(5, 'REPETE', 'for / while', T('l', 'próxima') + .12, None)],
        letras=ab + lt, sem_legenda=lambda t: t < a1 or a2 - .03 <= t < a3, clarao=[(er, er + .45, (40, 30, 200), .45), (r, r + .3, (40, 30, 200), .28)], sons=q.sons + d.sons + [(T('b', 'rua') - .02, 'soco', -3), (T('b', 'Pronto') + .12, 'pendura'), (er + .28, 'jumento'), (T('l', 'próxima') + .22, 'pendura')] + [(x['a'], 'pop') for x in [ab[1]] + lt],
        musica=[(T('b') - .05, er - .02), (T('h') - .06, r - .04), (T('k') - .06, T('k', 'gosto') - .2), (T('l') - .08, T('l', 'Que') - .10)], estouro=[T('l', fim=True) + .05])
def aula5(T):
    q = Lousa(maxc=33).entra(T('b') - .28)
    q.digita(T('b', 'For') + .02, 0, 'for vez in range(5):', ate=T('b', 'Escreve') + .1); q.digita(T('b', 'vez') - .1, 1, '    print(vez, "Não vendo fiado")', ate=T('b', fim=True) + .02)
    r = T('b', fim=True) + .15; [q.tela(r + k * .13, [[(str(j), 'num'), (' Não vendo fiado', 'saida')] for j in range(k + 1)], 'pop') for k in range(5)]; q.realca(T('c'), T('d', fim=True) + .1, 0)
    cta = lambda n: [[(str(j), 'aviso' if j == n or n == 9 else 'num'), (' Não vendo fiado', 'aviso' if j == n or n == 9 else 'saida')] for j in range(5)]; [q.tela(T.pos('m', k) - .03, cta(k), 'pop') for k in range(5)]; q.tela(T.pos('m', 5) - .03, cta(9), 'ding'); q.tela(T.pos('m', 7) - .03, cta(7))
    q.sai(T('e') - .20)
    w = Lousa(ini=7, maxc=24, tam=44, h=600).entra(T('e') + .02); w.digita(T('e', 'while') - .05, 0, 'while conta > 0:', ate=T('e', 'Enquanto') - .05); w.digita(T('e', 'Enquanto') + .02, 1, '    print("Paga,", nome)', ate=T('e', fim=True) + .02); w.digita(T('n') + .04, 2, '    conta = conta - 5', ate=T('n', 'diminui', fim=True))
    w.realca(T('n') - .02, T('n', fim=True) + .1, 2); r2 = T('n', 'diminui', fim=True) + .06; w.tela(r2, [('Paga, Juninho', 'saida')], 'caixa'); w.tela(max(r2 + .2, T('n', 'Zerou') - .04), [('Paga, Juninho', 'saida')] * 2, 'caixa')
    f = T('f', 'diminuir') - .1; w.realca(f, f + .5, 2); w.esmaece(f + .1, f + .6, 2); w.poe(f + .6, ['while conta > 0:', '    print("Paga,", nome)']); g0 = T('g') - .05; cc = T('h', 'ele') + .05
    n = int((cc - g0) / .07); w.tela(f + .6, [('Paga, Juninho', 'saida')]); [w.tela(g0 + k * .07, [('Paga, Juninho', 'erro' if (k + j) % 2 else 'saida') for j in range(4)], 'conta' if k % 3 == 0 else None) for k in range(n)]; w.tela(cc, [('^C', 'aviso'), ('KeyboardInterrupt', 'txt')], 'corta'); w.sai(T('i') - .25)
    XY = [(300, 900), (800, 1010), (250, 1130), (850, 1240), (230, 1350), (840, 880), (330, 1020), (780, 1130), (200, 1250), (860, 1360), (420, 860), (700, 1300), (320, 1440), (800, 1480), (260, 1580), (780, 1620)]
    enx = [let('PAGA, JUNINHO!', g0 + .15 + k * .27, cc - .02 + (k % 4) * .01, XY[k][0], XY[k][1], 96 + 8 * (k % 4), cor=(AMA, VERM)[k % 2], ang=(-7, 5, -3, 8, -5, 4, -8, 6)[k % 8], atras=True) for k in range(16) if g0 + .15 + k * .27 < cc - .15]
    a1 = T('a', 'partir') - .22; ab = [let('EU JÁ TE DISSE', -.5, a1, 540, 318, 122, ang=-3), let('MIL VEZES!', T('a', 'mil') - .04, a1, 540, 480, 205, ang=-3, cor=VERM)]
    pn = [pl(0, 'sp_hook', (1.00, 1.08), (540, 1050), soco=[(T('a', 'mil') - .03, 1.14)]),
          pl(T('a', 'partir') - .22, 'sp_base', (1.12, 1.20), AULA),
          pl(T('b') - .06, 'sp_dedo', (1.08, 1.16), AULA),
          pl(T('c') - .12, 'jn1', (1.14, 1.20), AULAJ),
          pl(T('d') - .06, 'sp_lado', (1.22, 1.32), AULA),
          pl(T('m') - .06, 'sp_dedo', (1.12, 1.20), AULA, soco=[(T.pos('m', 7) - .04, 1.10)]),
          pl(T('e') - .08, 'sp_base', (1.12, 1.22), AULA),
          pl(T('n') - .06, 'sp_cad', (1.14, 1.22), AULA, soco=[(T('n', 'Zerou') - .04, 1.10)]),
          pl(T('f') - .10, 'jn1', (1.09, 1.16), AULAJ),
          pl(T('g') - .06, 'sp_riso', (1.14, 1.30), AULA, soco=[(T('g', 'financiamento') - .05, 1.12)]),
          pl(T('h') - .06, 'sp_dedo', (1.10, 1.16), AULA, soco=[(T('h', 'dívida') - .15, 1.12)]),
          pl(T('i') - .06, 'sp_base', (1.12, 1.24), AULA),
          pl(T('i', 'quase') - .10, 'sp_lado', (1.20, 1.26), AULA, soco=[(T('i', 'Quase', 2) - .03, 1.16)]),
          pl(T('j') - .10, 'jn1', (1.14, 1.20), AULAJ),
          pl(T('k') - .06, 'sp_hook', (1.02, 1.07), (540, 1110), soco=[(T.pos('k', 6) - .04, 1.10)]),
          pl(T('l') - .10, 'sp_base', (1.14, 1.20), (540, 1120)),
          pl(T.pos('l', 7) - .06, 'sp_lado', (1.14, 1.20), (540, 1140), soco=[(T('l', 'sensível') - .05, 1.08)]), muda(T('l', fim=True) + .06)]
    vb = [('MANDA', 'manda'), ('GUARDA', 'guarda'), ('PERGUNTA', 'pergunta'), ('DECIDE', 'decide'), ('REPETE', 'repete')]
    return dict(planos=pn, quadros=[fo(5, 'REPETE', 'for / while', T('a', 'partir') - .10, T('b') - .34), qd(q), qd(w)], minis=[(T('i', p) - .05, k + 1, v) for k, (v, p) in enumerate(vb)],
        letras=ab + enx, sem_legenda=lambda t: t < a1, clarao=[(cc, cc + .3, (240, 240, 240), .5)], sons=q.sons + w.sons + [(T('a') - .02, 'soco', -3), (T('a', 'partir'), 'pendura')] + [(x['a'], 'pop') for x in [ab[1]] + enx] + [(T('i', p) - .03, 'pendura') for v, p in vb],
        musica=[(T('a', 'partir') - .12, T('c') - .12), (T('m') - .05, T.pos('m', 7) - .10), (T('e') - .06, T('g') - .10), (T('h', 'ele') + .08, T('h', 'dívida') - .22), (T('i') - .06, T('i', 'quase') - .12), (T('k') - .06, T.pos('k', 6) - .10), (T('l') - .08, T.pos('l', 7) - .10)], estouro=[T('l', fim=True) + .05])
