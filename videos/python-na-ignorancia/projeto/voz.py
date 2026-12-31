# Monta os pedidos de voz de uma aula: voz.py N saida.json [semente] [ids...]   (gerados por vox.py com a voz de referência de cada personagem)
import sys, os, json
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
from roteiro import AULAS, falado
REF = {'SP': f'{AQ}/voz/ref_SP.wav', 'J': f'{AQ}/voz/ref_J.wav'}
def pedidos(n, sem=1, so=(), cfg=2.0, passos=10):
    return [dict(n=i if sem == 1 else f'{i}_{sem}', t=f'({est}){falado(t)}', seed=sem * 100 + k, cfg=cfg, steps=passos, reference_wav_path=REF[q]) for k, (i, q, t, est) in enumerate(AULAS[n - 1]['falas']) if not so or i in so]
if __name__ == '__main__':
    n = int(sys.argv[1]); sem = int(sys.argv[3]) if len(sys.argv) > 3 else 1; json.dump(pedidos(n, sem, sys.argv[4:]), open(sys.argv[2], 'w'), ensure_ascii=False, indent=1); print('pedidos', len(pedidos(n, sem, sys.argv[4:])))
