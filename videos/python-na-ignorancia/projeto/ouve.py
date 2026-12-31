# Ouve as falas gravadas de uma aula, compara com o roteiro e marca o tempo das palavras. uso: ouve.py N [arquivos.wav ...]
import sys, os, re, json, difflib, unicodedata, warnings; warnings.filterwarnings('ignore'); import numpy as np, soundfile as sf, librosa, torch
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ); from roteiro import AULAS, falado
T = int(os.environ.get('T', '4')); torch.set_num_threads(T); torch.set_grad_enabled(False)
lim = lambda s: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
TOM = {'SP': (95, 235), 'J': (145, 320)}   # altura de voz esperada de cada personagem (Hz)
def altura(y, e, lo=75, hi=350, n=1024, h=320, sr=16000):   # altura da voz somando harmônicos (aguenta voz rouca e grito)
    S = np.abs(np.fft.rfft(librosa.util.frame(np.pad(y, n // 2), frame_length=n, hop_length=h).T * np.hanning(n), 4096)) ** .5; g = np.exp(np.linspace(np.log(lo), np.log(hi), 240)); x = np.arange(2049); r = []
    for k in range(min(len(e), len(S))):
        if e[k] >= e.max() * .12: r.append(g[np.argmax(sum((.86 ** (m - 1)) * (np.interp(np.clip(g * m / sr * 4096, 0, 2047), x, S[k]) - .9 * np.interp(np.clip(g * (m - .5) / sr * 4096, 0, 2047), x, S[k])) for m in range(1, 9)))])
    return np.array(r)
class Ouvido:
    def __init__(s):
        from faster_whisper import WhisperModel; import distillmos
        s.W = WhisperModel('large-v3-turbo', device='cpu', compute_type='int8', cpu_threads=T); s.M = distillmos.ConvTransformerSQAModel(); s.M.eval()
    def mede(s, p, fala):   # fala = (id, quem, texto, tom)
        i, q, txt, _ = fala; x, sr = sf.read(p); x = x.mean(1) if x.ndim > 1 else x; y = librosa.resample(x.astype('f4'), orig_sr=sr, target_sr=16000)
        g, _ = s.W.transcribe(y, language='pt', beam_size=5, condition_on_previous_text=False, word_timestamps=True); w = [(round(z.start, 2), round(z.end, 2), z.word.strip(), round(z.probability, 2)) for k in g for z in k.words]; json.dump(w, open(p[:-4] + '.palavras.json', 'w'), ensure_ascii=False)
        A = [lim(z) for z in falado(txt).split() if lim(z)]; B = [lim(z[2]) for z in w if lim(z[2])]; sim = difflib.SequenceMatcher(None, ''.join(A), ''.join(B), autojunk=False).ratio(); mos = float(s.M(torch.tensor(y)[None])[0])
        f = altura(y, librosa.feature.rms(y=y, frame_length=1024, hop_length=320)[0]); e = librosa.feature.rms(y=y, frame_length=400, hop_length=160)[0]; d = 20 * np.log10(e + 1e-9); on = np.flatnonzero(d > d.max() - 38); a, z = on[0] / 100, on[-1] / 100; b = d[on[0]:on[-1]] < d.max() - 38
        vao = max([0] + [sum(1 for _ in k) for v, k in __import__('itertools').groupby(b) if v]) / 100; cala = float(b.mean() * (z - a)); syl = len(re.findall(r'[aeiouáéíóúâêôãõà]+', txt.lower())); f0 = float(np.median(f)) if len(f) else 0.; vel = syl / max(.2, z - a - cala)
        r = dict(arq=os.path.basename(p)[:-4], q=q, dur=z - a, calado=cala, vao=vao, vel=vel, f0=f0, mel=float(np.std(12 * np.log2(f / np.median(f)))) if len(f) else 0., mos=mos, sim=sim, ouviu=' '.join(z[2] for z in w))
        r['ok'] = bool(sim > .93 and mos > 3.6 and TOM[q][0] < f0 < TOM[q][1] and vao < 1.1 and 2.6 < vel < 9.5); r['nota'] = min(sim, .97) * 6 + min(mos, 4.5) + .05 * min(r['mel'], 8) - 1.5 * (not TOM[q][0] < f0 < TOM[q][1]) - max(0, vao - .8) - max(0, vel - 8) * .4; return r
def linha(r): return '%s %-6s %-2s fala %.1fs calado %.2fs vão %.2f %.1f sil/s f0 %3d mel %.1f MOS %.2f igual %3d%% | %s' % ('ok   ' if r['ok'] else 'REVER', r['arq'], r['q'], r['dur'], r['calado'], r['vao'], r['vel'], r['f0'], r['mel'], r['mos'], r['sim'] * 100, r['ouviu'])
if __name__ == '__main__':
    n = int(sys.argv[1]); D = f'{AQ}/voz/a{n}'; F = {f[0]: f for f in AULAS[n - 1]['falas']}; arq = sys.argv[2:] or [f'{D}/{i}.wav' for i in F]; O = Ouvido(); tot = 0
    for p in arq:
        if not os.path.exists(p): print('falta', p); continue
        r = O.mede(p, F[os.path.basename(p)[:-4].split('_')[0]]); tot += r['dur']; print(linha(r), flush=True)
    print('soma das falas %.1fs' % tot)
