# Lista os planos em que alguém aparece e pede o vídeo da fala de cada um. uso: pede_fala.py N saida.json [guia]
import sys, os, json, cv2, soundfile as sf
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
from placas import PLACAS
PRE = .32
def pre(t0): return min(round(t0 * 25) / 25, PRE)
if __name__ == '__main__':
    from filme import Filme
    n = int(sys.argv[1]); F = Filme(n); J = []; os.makedirs(f'{AQ}/fala/rosto', exist_ok=True); tot = 0
    for p in F.pl:
        if p.get('sem_fala'): continue
        d = PLACAS[p['placa']]; x, y, l = d['corte']; f = f"{AQ}/fala/rosto/{p['placa']}.png"; im = cv2.imread(f"{AQ}/imagens/{p['placa']}_2x.png")[2 * y:2 * (y + l), 2 * x:2 * (x + l)]; cv2.imwrite(f, cv2.resize(im, (512, 512), interpolation=cv2.INTER_AREA))
        q = 'SP' if p['placa'].startswith('sp') else 'J'; t1 = min(p['t1'], F.L['fim']); a = pre(p['t0']); dur = t1 - p['t0'] + a + .06; tot += dur
        J.append(dict(n=f"a{n}_{p['nome']}", img=f, wav=f'{AQ}/voz/a{n}/voz_{q}.wav', ini=round(p['t0'] - a, 3), dur=round(dur, 3), wh=[512, 512], seed=3 + p['i'], gp=2, guia=float(sys.argv[3]) if len(sys.argv) > 3 else d.get('guia', 2.5 if q == 'SP' else 2.0)))
    json.dump(J, open(sys.argv[2], 'w'), indent=1); print('aula', n, 'planos', len(J), 'segundos %.1f' % tot)
