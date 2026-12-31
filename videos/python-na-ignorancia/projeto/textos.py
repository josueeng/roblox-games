# Tira do publicar.md o título e a descrição de cada aula, em texto pronto para copiar. uso: textos.py pasta_saida [N ...]
import sys, os, re
AQ = os.path.dirname(os.path.abspath(__file__)); t = open(f'{AQ}/publicar.md').read(); S = [int(a) for a in sys.argv[2:]] or [1, 2, 3, 4, 5]
for b in re.split(r'\n(?=## )', t):
    m = re.match(r'## Aula (\d)', b)
    if not m or int(m[1]) not in S: continue
    T = re.search(r'Título: \*\*(.+?)\*\*', b)[1]; D = '\n'.join(l[2:] if l.startswith('> ') else '' for l in b.split('\n') if l.startswith('>')).strip(); open(f'{sys.argv[1]}/aula-{m[1]}-titulo-e-descricao.txt', 'w').write(f'{T}\n\n{D}\n'); print(m[1], T, len(D), 'letras')
