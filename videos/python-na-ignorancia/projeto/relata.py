# Junta as medições dos vídeos prontos num relatório. uso: relata.py pasta_dos_videos saida.md
import sys, os, re, subprocess as sp
AQ = os.path.dirname(os.path.abspath(__file__)); E, S = sys.argv[1:3]; L = []; nomes = {1: 'MANDA', 2: 'GUARDA', 3: 'PERGUNTA', 4: 'DECIDE', 5: 'REPETE'}
for n in range(1, 6):
    f = f'{E}/aula-{n}.mp4'
    if not os.path.exists(f): continue
    r = sp.run([sys.executable, f'{AQ}/confere.py', str(n), f, '--ouve'], capture_output=True, text=True).stdout; print(r, flush=True); g = lambda k: (re.findall(rf'^(certo |FALHOU) {k} \| (.*)$', r, re.M) or [('', '')])[0]
    L.append((n, g('duração')[1], g('taxa')[1], g('volume')[1], g('quadros')[1], g('legenda x fala')[1], 'sim' if 'CONFERIDO' in r else 'NÃO'))
t = '| Aula | Duração | Taxa e tamanho | Volume | Quadros | Legenda contra a fala ouvida | Passou em tudo |\n|---|---|---|---|---|---|---|\n' + '\n'.join('| %d %s | %s | %s | %s | %s | %s | %s |' % (a[0], nomes[a[0]], *a[1:]) for a in L); open(S, 'w').write(t + '\n'); print(t)
