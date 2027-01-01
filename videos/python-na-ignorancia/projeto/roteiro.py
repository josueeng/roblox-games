# Python na Ignorância: roteiro das 5 aulas (Módulo 1). SP = Seu Paciência, J = Juninho.
# cada fala: (id, quem, texto falado, direção de voz). 'leg' troca o texto da legenda quando a escrita falada é diferente.
# palavras em inglês escritas do jeito que ele fala (só para a voz)
FALADO = {'`print`': 'print', '`input`': 'ínput', '`int`': 'int', '`if`': 'ífi', '`else`': 'élse', '`for`': 'fór', '`while`': 'uáile', 'Ctrl': 'Control'}
AULAS = [
 dict(n=1, verbo='MANDA', cmd='print', falas=[
  ('a', 'SP', 'Ei! Para esse dedo! Já andou mais que jumento em dia de feira, e não aprendeu nada!', 'gritando, dando bronca, rápido'),
  ('b', 'SP', 'Hoje tu vai programar. Nem que seja na ignorância.', 'firme, ameaçando'),
  ('c', 'J',  'Seu Paciência, o computador é inteligente?', 'curioso, inocente'),
  ('d', 'SP', 'É burro! Burro e obediente. Só faz o que mandam. Tu, nem isso.', 'seco, debochado'),
  ('e', 'SP', 'E a primeira ordem é `print`. É mandar ele mostrar uma coisa na tela.', 'explicando, impaciente'),
  ('f', 'SP', 'Escreve `print`, abre parêntese, abre aspas, bota o recado. Abriu, fechou! Ou tu nasceu em casa sem porta?', 'ditando rápido, impaciente'),
  ('g', 'J',  'E se eu esquecer as aspas?', 'curioso, inocente'),
  ('h', 'SP', 'Aí ele faz que nem eu. Não entende, e já reclama.', 'seco, debochado'),
  ('i', 'SP', 'Bota as aspas. Roda. Olha aí! Tu programou. Até eu me emocionei.', 'explicando, depois seco e sem emoção'),
  ('j', 'J',  'Então amanhã eu posso levar fiado?', 'animado, esperançoso'),
  ('k', 'SP', 'Amanhã, tu lê de novo.', 'seco, sem emoção'),
  ('l', 'SP', 'Dever de casa: manda ele mostrar o teu nome. Na próxima, eu ensino o computador a guardar as coisas. Porque de tu, eu já desisti.', 'mandão, depois cansado'),
 ]),
 dict(n=2, verbo='GUARDA', cmd='variável', falas=[
  ('a', 'SP', 'Isso aqui é açúcar, ou veneno de rato? Ninguém sabe! Não botaram nome na lata!', 'gritando, indignado'),
  ('b', 'SP', 'Variável é isso. Uma lata com nome, pra guardar coisa.', 'explicando, impaciente'),
  ('c', 'SP', 'Preço, igual, cinco. Esse igual não compara. Ele guarda.', 'ditando, firme'),
  ('m', 'SP', 'Nome de lata não tem espaço. E vai sem cedilha, que isso aqui não é poesia.', 'impaciente, debochado'),
  ('d', 'SP', 'Cliente, igual, Juninho. Texto vai com aspas. Número vai sem.', 'ditando, firme'),
  ('e', 'SP', 'Quantidade, três. E a conta é preço vezes quantidade. Ele faz a conta, tu só atrapalha.', 'ditando rápido, debochado'),
  ('f', 'SP', 'Juninho deve quinze.', 'satisfeito'),
  ('g', 'J',  'Mas eu só tomei dois guaranás!', 'indignado, voz fina'),
  ('h', 'SP', 'O terceiro é a taxa da reclamação.', 'seco, sem emoção'),
  ('i', 'SP', 'E se o preço subir, tu troca só na lata. Uma vez.', 'explicando'),
  ('j', 'J',  'Vinte e quatro?!', 'assustado, voz fina'),
  ('k', 'SP', 'Chama variável porque varia. E a tua dívida, só varia pra cima.', 'debochado, satisfeito'),
  ('l', 'SP', 'Dever de casa: bota a tua idade numa lata. Na próxima, o computador vai fazer pergunta. E ai de quem responder besteira!', 'mandão, ameaçando'),
 ]),
 dict(n=3, verbo='PERGUNTA', cmd='input', falas=[
  ('a', 'SP', 'Programa que só fala, e não escuta, não é programa. É meu cunhado!', 'gritando, indignado'),
  ('b', 'SP', 'Hoje ele vai perguntar. O comando é `input`.', 'firme'),
  ('c', 'SP', 'Ele pergunta, e espera. Calado. Aprende, Juninho.', 'explicando, debochado'),
  ('d', 'J',  'Espera quanto tempo?', 'curioso, inocente'),
  ('e', 'SP', 'Até tu responder. Paciência é com ele. Comigo, é só o nome.', 'seco, impaciente'),
  ('m', 'SP', 'E a tua resposta cai dentro da lata. A lata da aula dois. Tu faltou, foi?', 'impaciente, debochado'),
  ('f', 'SP', 'Agora ele pergunta quantos guaranás, e faz a conta. Responde aí.', 'mandão'),
  ('g', 'J',  'Dois.', 'tímido'),
  ('h', 'SP', 'Vinte e dois mil, duzentos e vinte e dois reais. Paga.', 'satisfeito, seco'),
  ('i', 'J',  'Por dois guaranás?!', 'assustado, voz fina'),
  ('j', 'SP', 'Tudo que entra no `input` é texto. E texto vezes cinco, ele só repete cinco vezes. Bota `int` na frente, que vira número.', 'explicando, impaciente'),
  ('k', 'SP', 'Dez reais. Eu gostei mais do primeiro.', 'decepcionado, seco'),
  ('l', 'SP', 'Dever de casa: pergunta a idade da tua sogra. Se tu voltar vivo, na próxima, o computador aprende a decidir.', 'mandão, debochado'),
 ]),
 dict(n=4, verbo='DECIDE', cmd='if / else', falas=[
  ('a', 'J',  'Seu Paciência, vende fiado?', 'tímido, pedindo'),
  ('b', 'SP', 'Se tem dinheiro, leva. Se não tem, rua! Pronto. Tu acabou de aprender `if` e `else`.', 'gritando, depois seco'),
  ('c', 'SP', '`if` quer dizer se. E `else` quer dizer senão.', 'explicando, firme'),
  ('d', 'SP', 'Se o dinheiro for maior ou igual à conta, pode levar. Senão, rua!', 'ditando rápido'),
  ('m', 'SP', 'Maior ou igual, viu? Se botar só maior, quem tem o dinheiro contado morre de sede.', 'explicando, debochado'),
  ('e', 'SP', 'E olha esse espaço aqui. Quem tá pra dentro, obedece ao `if`. Quem tá pra fora, não se mete.', 'explicando, impaciente'),
  ('f', 'J',  'E se eu tirar o espaço?', 'curioso, inocente'),
  ('g', 'SP', 'Ele te bota pra fora também!', 'gritando, bravo'),
  ('h', 'SP', 'Arruma isso e roda. Quanto tu tem?', 'mandão'),
  ('i', 'J',  'Só nove reais.', 'tímido, triste'),
  ('n', 'SP', 'Nove é maior ou igual a dez? Não é. Então, vai pro senão.', 'seco, sem emoção'),
  ('j', 'J',  'Mas falta só um real!', 'indignado, voz fina'),
  ('k', 'SP', 'Computador não tem pena de ninguém. É por isso que eu gosto dele.', 'satisfeito, seco'),
  ('l', 'SP', 'Dever de casa: faz ele decidir se tu merece sobremesa. Na próxima, eu ensino a repetir. Que é o que eu mais faço nessa vida.', 'mandão, depois cansado'),
 ]),
 dict(n=5, verbo='REPETE', cmd='for / while', falas=[
  ('a', 'SP', 'Eu já te disse isso mil vezes! A partir de hoje, quem vai dizer é o computador!', 'gritando, sem paciência'),
  ('b', 'SP', '`for` repete. Escreve uma vez, e ele faz cinco.', 'explicando, firme'),
  ('c', 'J',  'Ele começa do zero?', 'curioso, inocente'),
  ('d', 'SP', 'Do zero. Igual a tu.', 'seco, sem emoção'),
  ('m', 'SP', 'Zero, um, dois, três, quatro. Deu cinco. Pode contar nos dedos, que eu espero.', 'contando, debochado'),
  ('e', 'SP', 'E tem o `while`, que é enquanto. Enquanto tu dever, ele cobra.', 'explicando, satisfeito'),
  ('n', 'SP', 'Cada cinco que tu paga, a conta diminui. Zerou, ele cala a boca.', 'explicando, seco'),
  ('f', 'J',  'E se eu esquecer de diminuir a dívida?', 'curioso, inocente'),
  ('g', 'SP', 'Aí não acaba nunca. O nome é loop infinito. Na minha terra, é financiamento.', 'seco, debochado'),
  ('h', 'SP', 'Aperta Ctrl C, que ele para. A dívida, não.', 'mandão, seco'),
  ('i', 'SP', 'Em cinco aulas, tu já manda, guarda, pergunta, decide, e repete. Tô quase orgulhoso. Quase.', 'firme, contido'),
  ('j', 'J',  'E o dever de casa?', 'animado'),
  ('k', 'SP', 'Manda essa aula pra um amigo. Se tu ainda tiver um.', 'mandão, debochado'),
  ('l', 'SP', 'E se quiser mais, pede nos comentários. Com educação, que eu sou sensível.', 'seco, sem emoção'),
 ]),
]
def falado(t):
    for a, b in FALADO.items(): t = t.replace(a, b)
    return t[0].upper() + t[1:]
if __name__ == '__main__':
    for a in AULAS:
        w = sum(len(f[2].split()) for f in a['falas']); s = sum(len(f[2].split()) for f in a['falas'] if f[1] == 'SP')
        print(a['n'], a['verbo'], 'palavras', w, 'dele', s, 'estimado %.0f s' % (w / 3.0 + .25 * len(a['falas']) + 5))
