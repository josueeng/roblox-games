# Grava outras tomadas de uma fala e mostra medidas e entonação do final, para escolher no olho. uso: outra_voz.py N fala semente...   |   outra_voz.py N fala --fica=SEMENTE
import sys, os, json, shutil, subprocess as sp
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ); from roteiro import AULAS; from garante_voz import grava
n, i = int(sys.argv[1]), sys.argv[2]; D = f'{AQ}/voz/a{n}'; F = {f[0]: f for f in AULAS[n - 1]['falas']}[i]
if sys.argv[3].startswith('--fica='):
    k = sys.argv[3][7:]
    for e in ('.wav', '.palavras.json'):
        if not os.path.exists(f'{D}/{i}_1{e}'): shutil.copy(f'{D}/{i}{e}', f'{D}/{i}_1{e}')
        shutil.copy(f'{D}/{i}_{k}{e}', f'{D}/{i}{e}')
    from ouve import Ouvido, linha
    m = json.load(open(f'{D}/medidas.json')); m[i] = Ouvido().mede(f'{D}/{i}.wav', F); json.dump(m, open(f'{D}/medidas.json', 'w'), ensure_ascii=False, indent=1); print('ficou', i, '=', f'{i}_{k}', linha(m[i]))
else:
    S = [int(a) for a in sys.argv[3:]]; [grava(n, k, [i], D) for k in S if not os.path.exists(f'{D}/{i}_{k}.wav')]
    from ouve import Ouvido, linha
    O = Ouvido(); [print(linha(O.mede(f'{D}/{a}.wav', F)), flush=True) for a in [i] + [f'{i}_{k}' for k in S]]
    sp.run([sys.executable, '/tmp/claude-0/s/656662862081/scratchpad/prof/src/final_frase.py'] + [f'{D}/{a}.wav' for a in [i] + [f'{i}_{k}' for k in S]])
