# Mede o pior trecho de cada fala em vídeo da aula, refaz com outras sementes as que amolecem e fica com a melhor. uso: cuida_falas.py N [limite=0.62] [so_mede]
import sys, os, json, time, shutil, subprocess as sp, numpy as np, cv2
AQ = os.path.dirname(os.path.abspath(__file__)); S = '/tmp/claude-0/s/656662862081/scratchpad'; cv2.setNumThreads(1)
def mede(f):   # nitidez do rosto na pior janela de 9 quadros, em relação à mediana do próprio clipe; e fração de quadros moles
    c = cv2.VideoCapture(f); s = []
    while True:
        ok, x = c.read()
        if not ok: break
        s.append(cv2.Laplacian(cv2.GaussianBlur(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY)[110:410, 110:400], (0, 0), 1.0), cv2.CV_32F).var())
    s = np.array(s); m = np.median(s); k = min(9, len(s) | 1); w = np.convolve(s, np.ones(k) / k, 'valid'); return round(float(w.min() / m), 2), round(float((s < .6 * m).mean()), 2), round(float(m), 1)
def refaz(L, sems, proc=2):
    d = f'{AQ}/fala/cand'; os.makedirs(d, exist_ok=True); J = [dict(j, n=f"{j['n']}__s{q}", seed=j['seed'] + q) for q in sems for j in L]; J = [j for j in J if not os.path.exists(f"{d}/{j['n']}.mp4")]
    if not J: return
    f = f'{d}/pedido_{int(time.time())}.json'; json.dump(J, open(f, 'w'), indent=1); n = min(proc, len(J)); e = dict(os.environ, PYTHONPATH=S + '/img/pkgs', T=str(4 // n))
    P = [sp.Popen([sys.executable, S + '/prof/src/fala.py', f, d, f'{i}/{n}'], env=e, stdout=sp.PIPE, stderr=sp.STDOUT, text=True) for i in range(n)]; [p.communicate() for p in P]; assert all(p.returncode == 0 for p in P), 'erro ao refazer'
if __name__ == '__main__':
    n = int(sys.argv[1]); lim = float(sys.argv[2]) if len(sys.argv) > 2 else .62; J = {j['n']: j for j in json.load(open(f'{AQ}/fala/pedido_a{n}.json'))}; M = {k: mede(f'{AQ}/fala/bruto/{k}.mp4') for k in J}
    ruim = lambda m: m[0] < lim or m[1] > .06
    for k, m in M.items(): print('%-20s pior %.2f mole %.2f nitidez %.0f %s' % (k, *m, 'REFAZER' if ruim(m) else 'ok'), flush=True)
    fr = [k for k in J if ruim(M[k])]
    if len(sys.argv) > 3 or not fr: print('CUIDA_OK', 'fracos', fr); sys.exit()
    for sem in ((100, 200), (300,)):
        refaz([J[k] for k in fr], sem); troca = []
        for k in list(fr):
            C = {f'{k}__s{q}': mede(f'{AQ}/fala/cand/{k}__s{q}.mp4') for q in (100, 200, 300) if os.path.exists(f'{AQ}/fala/cand/{k}__s{q}.mp4')}; b = max(C, key=lambda c: C[c][0] - C[c][1]); print('  ', k, 'antes', M[k][:2], 'opções', {c.split('__')[1]: v[:2] for c, v in C.items()}, flush=True)
            if C[b][0] - C[b][1] > M[k][0] - M[k][1]:
                os.makedirs(f'{AQ}/fala/velhos', exist_ok=True); shutil.move(f'{AQ}/fala/bruto/{k}.mp4', f'{AQ}/fala/velhos/{k}_{int(time.time())}.mp4'); shutil.copy(f'{AQ}/fala/cand/{b}.mp4', f'{AQ}/fala/bruto/{k}.mp4'); M[k] = C[b]; print('   ficou', b, C[b], flush=True)
                if os.path.exists(f'{AQ}/fala/{k}.mp4'): os.remove(f'{AQ}/fala/{k}.mp4')
            if not ruim(M[k]): fr.remove(k)
        if not fr: break
    print('CUIDA_OK', 'ainda fracos', fr)
