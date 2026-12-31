# Grava as falas de uma aula, ouve, regrava as que saíram ruins (outra semente) e fica com a melhor. uso: garante_voz.py N [rodadas=2]
import sys, os, json, shutil, subprocess as sp
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ); from roteiro import AULAS; import voz
S = '/tmp/claude-0/s/656662862081/scratchpad'; GRAVA = [S + '/voz3/env/bin/python', S + '/prof/src/vox.py']
def grava(n, sem, so, D):
    f = f'{D}/pedido_{sem}.json'; os.makedirs(D, exist_ok=True); json.dump(voz.pedidos(n, sem, so), open(f, 'w'), ensure_ascii=False); r = sp.run(GRAVA + [f, D], capture_output=True, text=True); print('\n'.join(l for l in r.stdout.splitlines() if 's de audio' in l or 'ERRO' in l), flush=True); assert 'VOX_OK' in r.stdout, r.stderr[-1500:]
if __name__ == '__main__':
    n = int(sys.argv[1]); rod = int(sys.argv[2]) if len(sys.argv) > 2 else 2; D = f'{AQ}/voz/a{n}'; F = {f[0]: f for f in AULAS[n - 1]['falas']}
    for k in range(2, n):   # fala nova numa aula anterior já gravada: completa primeiro
        if os.path.exists(f'{AQ}/voz/a{k}/medidas.json') and any(not os.path.exists(f'{AQ}/voz/a{k}/{f[0]}.wav') for f in AULAS[k - 1]['falas']): sp.run([sys.executable, os.path.abspath(__file__), str(k), str(rod)], check=True)
    if any(not os.path.exists(f'{D}/{i}.wav') for i in F): grava(n, 1, [i for i in F if not os.path.exists(f'{D}/{i}.wav')], D)
    from ouve import Ouvido, linha
    O = Ouvido(); M = {i: [O.mede(f'{D}/{i}.wav', F[i])] for i in F}; [print(linha(r[0]), flush=True) for r in M.values()]
    for k in range(2, 2 + rod):
        ruim = [i for i, r in M.items() if not any(x['ok'] for x in r)]
        if not ruim: break
        print('regravar', ruim, 'semente', k, flush=True); grava(n, k, ruim, D)
        for i in ruim: M[i].append(O.mede(f'{D}/{i}_{k}.wav', F[i])); print(linha(M[i][-1]), flush=True)
    for i, r in M.items():
        b = max(r, key=lambda x: (x['ok'], x['nota']))
        if b['arq'] != i:
            for e in ('.wav', '.palavras.json'): shutil.move(f'{D}/{i}{e}', f'{D}/{i}_1{e}') if not os.path.exists(f'{D}/{i}_1{e}') else None; shutil.copy(f"{D}/{b['arq']}{e}", f'{D}/{i}{e}')
            print('ficou', i, '=', b['arq'], flush=True)
        r[:] = [b]
    json.dump({i: r[0] for i, r in M.items()}, open(f'{D}/medidas.json', 'w'), ensure_ascii=False, indent=1); print('VOZ_OK aula', n, 'fora do padrão:', [i for i, r in M.items() if not r[0]['ok']], 'soma %.1fs' % sum(r[0]['dur'] for r in M.values()))
