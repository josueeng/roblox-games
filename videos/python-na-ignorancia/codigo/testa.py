# roda cada programa das aulas e confere se a saida e exatamente a que aparece no video. uso: python3 testa.py
import subprocess as sp, sys, os
D = os.path.dirname(os.path.abspath(__file__))
def roda(arq, entra='', t=10):
    r = sp.run([sys.executable, '-X', 'utf8', os.path.join(D, arq)], input=entra, capture_output=True, text=True, encoding='utf8', timeout=t)
    return r.stdout, r.stderr
def confere(nome, saiu, deve):
    print('certo ' if deve in saiu else 'ERRADO', nome, '|', saiu.strip().replace('\n', ' / ')[-150:])
    return deve in saiu
ok = [
    confere('aula 1', roda('aula1.py')[0], 'Fiado só amanhã\n'),
    confere('aula 1, sem aspas', roda('aula1_erro.py')[1], 'SyntaxError: invalid syntax'),
    confere('aula 2', roda('aula2.py')[0], 'Juninho deve 15\n'),
    confere('aula 2, preço 8', roda('aula2_muda.py')[0], 'Juninho deve 24\n'),
    confere('aula 3, sem int', roda('aula3_errado.py', 'Juninho\n2\n')[0], 'Juninho deve 22222\n'),
    confere('aula 3', roda('aula3.py', 'Juninho\n2\n')[0], 'Juninho deve 10\n'),
    confere('aula 4, tem 9', roda('aula4.py', 'Juninho\n2\n9\n')[0], 'Rua!\n'),
    confere('aula 4, tem 10', roda('aula4.py', 'Juninho\n2\n10\n')[0], 'Pode levar\n'),
    confere('aula 4, sem espaço', roda('aula4_erro.py', 'Juninho\n2\n9\n')[1], "IndentationError: expected an indented block after 'if' statement on line 7"),
    confere('aula 5, for', roda('aula5_for.py')[0], ''.join(f'{i} Não vendo fiado\n' for i in range(5))),
    confere('aula 5, while', roda('aula5.py', 'Juninho\n2\n')[0], 'Paga, Juninho\nPaga, Juninho\nMilagre. Pagou.\n'),
]
try: roda('aula5_infinito.py', 'Juninho\n2\n', 1); ok.append(confere('aula 5, sem diminuir', 'parou', 'nunca para'))
except sp.TimeoutExpired as e: ok.append(confere('aula 5, sem diminuir', 'não parou sozinho: ' + (e.stdout or b'').decode('utf8', 'ignore')[-45:], 'Paga, Juninho'))
print('TUDO CERTO' if all(ok) else 'TEM ERRO'); sys.exit(not all(ok))
