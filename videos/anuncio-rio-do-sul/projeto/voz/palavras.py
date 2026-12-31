# tempo de cada palavra: palavras.py a.wav b.wav ...
import os, sys, json
from faster_whisper import WhisperModel
import soundfile as sf, librosa
W = WhisperModel('large-v3-turbo', device='cpu', compute_type='int8', cpu_threads=int(os.environ.get('T', '2')))
for f in sys.argv[1:]:
    x, sr = sf.read(f)
    x = x.mean(1) if x.ndim > 1 else x
    s, _ = W.transcribe(librosa.resample(x, orig_sr=sr, target_sr=16000).astype('f4'), language='pt', beam_size=5,
                        condition_on_previous_text=False, word_timestamps=True)
    L = [(round(w.start, 2), round(w.end, 2), w.word.strip(), round(w.probability, 2)) for g in s for w in g.words]
    json.dump(L, open(f[:-4] + '.palavras.json', 'w'), ensure_ascii=False)
    print(os.path.basename(f), '%.2fs' % (len(x) / sr))
    print(' '.join('%.2f:%s' % (a, w) for a, b, w, p in L), flush=True)
