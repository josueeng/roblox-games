# Conferência do vídeo pronto: formato, volume, quadros, legendas contra a fala ouvida. uso: confere.py N video.mp4
import sys, os, json, re, subprocess as sp, unicodedata, difflib, numpy as np, cv2
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ); n, f = int(sys.argv[1]), sys.argv[2]; ok = []
def ve(nome, bom, txt): ok.append(bool(bom)); print('certo ' if bom else 'FALHOU', nome, '|', txt, flush=True)
j = json.loads(sp.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', f], capture_output=True, text=True).stdout); v = [s for s in j['streams'] if s['codec_type'] == 'video'][0]; a = [s for s in j['streams'] if s['codec_type'] == 'audio'][0]; dur = float(j['format']['duration']); mb = int(j['format']['size']) / 1e6
ve('formato', (v['width'], v['height'], v['r_frame_rate'], v['pix_fmt'], v.get('color_space')) == (1080, 1920, '25/1', 'yuv420p', 'bt709'), f"{v['width']}x{v['height']} {v['r_frame_rate']} {v['codec_name']} {v['pix_fmt']} {v.get('color_space')}")
ve('duração', 40 <= dur <= 60.05, '%.2f s' % dur); ve('taxa', True, '%.1f Mb/s, %.1f MB' % (mb * 8 / dur, mb)); ve('áudio', a['codec_name'] == 'aac' and a['sample_rate'] == '48000', a['codec_name'] + ' ' + a['sample_rate'])
e = sp.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'ebur128=peak=true', '-vn', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]); tp = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1]); ve('volume', abs(I + 14) <= .5 and tp <= -.9, 'I %.1f LUFS, pico %.1f dBTP' % (I, tp))
c = cv2.VideoCapture(f); u = None; par = pr = N = 0; seq = mx = 0
while True:
    r, q = c.read()
    if not r: break
    g = cv2.resize(q, (135, 240), interpolation=cv2.INTER_AREA).astype('f4'); N += 1; pr += g.mean() < 8
    if u is not None: p = np.abs(g - u).mean() < .12; seq = seq + 1 if p else 0; mx = max(mx, seq)
    u = g
L = json.load(open(f'{AQ}/voz/a{n}/linha.json')); ve('quadros', N == L['quadros'] and pr == 0 and mx < 3, f'{N} quadros, {pr} pretos, maior sequência parada {mx}')
if '--ouve' in sys.argv:
    from faster_whisper import WhisperModel; import librosa
    y = np.frombuffer(sp.run(['ffmpeg', '-v', 'error', '-i', f, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, 'f4').copy(); W = WhisperModel('large-v3-turbo', device='cpu', compute_type='int8', cpu_threads=int(os.environ.get('T', '4'))); s, _ = W.transcribe(y, language='pt', beam_size=5, condition_on_previous_text=False, word_timestamps=True); w = [z for g in s for z in g.words]
    lim = lambda s: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()); A = [(lim(p['w']), p['a']) for q in L['falas'] for p in q['pal'] if lim(p['w'])]; B = [(lim(z.word), z.start) for z in w if lim(z.word)]; m = difflib.SequenceMatcher(None, [x[0] for x in A], [x[0] for x in B], autojunk=False); k = [(i.a + t, i.b + t) for i in m.get_matching_blocks() for t in range(i.size)]; dt = np.array([B[y][1] - A[x][1] for x, y in k]); ve('legenda x fala', len(k) / len(A) > .85 and np.median(np.abs(dt)) < .12, 'palavras iguais %.0f%%, diferença típica %.0f ms, 95%% abaixo de %.0f ms' % (100 * len(k) / len(A), 1000 * np.median(np.abs(dt)), 1000 * np.percentile(np.abs(dt), 95)))
    f_ = set(x for x, _ in k); print('   não reconhecidas:', ' '.join(A[i][0] for i in range(len(A)) if i not in f_)[:300])
print('CONFERIDO' if all(ok) else 'REVER'); sys.exit(not all(ok))
