# Super-resolução (Real-ESRGAN general x4v3, BSD-3) para placas e para os quadros de fala. uso: nitidez.py placas  |  nitidez.py fala a.mp4 b.mp4 ...
import sys, os, time, subprocess as sp, numpy as np, cv2, torch, torch.nn as nn
AQ = os.path.dirname(os.path.abspath(__file__)); PS = os.environ.get('PESOS_SR', '/tmp/claude-0/s/656662862081/scratchpad/sr'); torch.set_grad_enabled(False); torch.set_num_threads(int(os.environ.get('T', '4')))
class Rede(nn.Module):
    def __init__(s, nf=64, nc=32, up=4):
        super().__init__(); L = [nn.Conv2d(3, nf, 3, 1, 1), nn.PReLU(nf)]
        for _ in range(nc): L += [nn.Conv2d(nf, nf, 3, 1, 1), nn.PReLU(nf)]
        L += [nn.Conv2d(nf, 3 * up * up, 3, 1, 1)]; s.body = nn.ModuleList(L); s.u = nn.PixelShuffle(up); s.up = up
    def forward(s, x):
        o = x
        for m in s.body: o = m(o)
        return s.u(o).float() + nn.functional.interpolate(x.float(), scale_factor=s.up, mode='nearest')
def rede(limpa=.5):
    a, b = (torch.load(f'{PS}/realesr-general-{k}.pth', map_location='cpu', weights_only=True)['params'] for k in ('x4v3', 'wdn-x4v3')); n = Rede(); n.load_state_dict({k: limpa * a[k] + (1 - limpa) * b[k] for k in a}); return n.eval().to(torch.bfloat16).to(memory_format=torch.channels_last)
def sobe(n, im, bloco=256, m=12):   # BGR uint8 -> x4 float 0..1
    h, w = im.shape[:2]; X = cv2.copyMakeBorder(im, m, m, m, m, cv2.BORDER_REFLECT_101)[..., ::-1].astype('f4') / 255; o = np.zeros((h * 4, w * 4, 3), 'f4')
    for y in range(0, h, bloco):
        for x in range(0, w, bloco):
            a, b = min(y + bloco, h), min(x + bloco, w); t = torch.from_numpy(X[y:a + 2 * m, x:b + 2 * m].transpose(2, 0, 1)[None].copy()).to(torch.bfloat16).to(memory_format=torch.channels_last); r = n(t)[0].numpy().transpose(1, 2, 0); o[y * 4:a * 4, x * 4:b * 4] = r[m * 4:-m * 4, m * 4:-m * 4]
    return np.clip(o, 0, 1)[..., ::-1]
def placas(nomes):
    import onnxruntime as ort
    M = ort.InferenceSession(os.environ.get('MODNET', '/tmp/claude-0/s/656662862081/scratchpad/prof/baixado/modelos/modnet.onnx'), providers=['CPUExecutionProvider']); n = rede(0.)
    for q in nomes:
        im = cv2.imread(f'{AQ}/imagens/{q}.png'); h, w = im.shape[:2]; t = time.time()
        x = cv2.resize(im, (512, 896), interpolation=cv2.INTER_AREA)[..., ::-1].astype('f4') / 127.5 - 1; a = M.run(None, {M.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0][0, 0]; a = cv2.resize(a, (w, h)); cv2.imwrite(f'{AQ}/imagens/{q}_alfa.png', (a * 255).astype('u1'))
        if not os.path.exists(f'{AQ}/imagens/{q}_2x.png'):   # metade ampliação, metade foto original, e textura fina de filme (mais na pele)
            g = sobe(n, im); o = cv2.resize(g, (w * 2, h * 2), interpolation=cv2.INTER_AREA) * 255; b = cv2.resize(im, (w * 2, h * 2), interpolation=cv2.INTER_CUBIC).astype('f4'); o = .55 * o + .45 * b
            r = cv2.GaussianBlur(np.random.default_rng(1).normal(0, 1, (h * 2, w * 2)).astype('f4'), (0, 0), .9); r /= r.std(); l = o.mean(2) / 255; f = 2.9 * (.5 + .9 * np.clip(1 - np.abs(l - .45) * 1.6, 0, 1)) * (.45 + .55 * cv2.resize(a, (w * 2, h * 2))); cv2.imwrite(f'{AQ}/imagens/{q}_2x.png', np.clip(o + (r * f)[..., None] + .5, 0, 255).astype('u1'))
        # profundidade: pessoa = 1; borda larga e macia, e o balcão (parte de baixo) vai junto com a pessoa
        k = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (45, 45))); base = np.clip((np.arange(h) / h - .74) / .14, 0, 1)[:, None]; k = np.maximum(k, base); k = cv2.GaussianBlur(k, (0, 0), 16); cv2.imwrite(f'{AQ}/imagens/{q}_prof.png', (np.clip(k, 0, 1) * 255).astype('u1')); print(q, '%.0fs' % (time.time() - t), flush=True)
def caixa(f, m=1.28):   # região do rosto dentro do recorte de 512 (só ela recebe super-resolução)
    sys.path.insert(0, AQ); from placas import PLACAS
    n = max((k for k in PLACAS if '_' + k + '_' in '_' + os.path.basename(f)), key=len); d = PLACAS[n]; x, y, l = d['corte']; cx, cy, r = d['rosto']; k = 512 / l; cx, cy, r = (cx - x) * k, (cy - y) * k, r * k; q = lambda v: int(round(v / 16) * 16); x0, x1, y0, y1 = q(max(0, cx - r * m)), q(min(512, cx + r * m)), q(max(0, cy - r * m * 1.05)), q(min(512, cy + r * m * 1.25)); return x0, y0, x1, y1
def fala(arqs, lado=1024):
    n = rede(.35)
    for f in arqs:
        o = f.replace('/bruto/', '/'); t = time.time()
        if os.path.exists(o): continue
        c = cv2.VideoCapture(f); N = int(c.get(7)); x0, y0, x1, y1 = caixa(f); k = lado / 512; X0, Y0, X1, Y1 = (int(v * k) for v in (x0, y0, x1, y1)); b = 44; h, w = Y1 - Y0, X1 - X0
        r = lambda n_, a_, b_: np.clip(np.minimum(np.arange(n_) / b if a_ else 9, np.arange(n_)[::-1] / b if b_ else 9), 0, 1); m = np.minimum(r(h, y0 > 0, y1 < 512)[:, None], r(w, x0 > 0, x1 < 512)[None])[..., None].astype('f4'); m = m * m * (3 - 2 * m)
        e = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{lado}x{lado}', '-r', '25', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '11', '-pix_fmt', 'yuv444p', o + '.tmp.mp4'], stdin=sp.PIPE)
        for i in range(N):
            ok, q = c.read()
            if not ok: break
            B = cv2.resize(q, (lado, lado), interpolation=cv2.INTER_CUBIC).astype('f4'); g = cv2.resize(sobe(n, q[y0:y1, x0:x1], 512), (w, h), interpolation=cv2.INTER_AREA) * 255; z = B[Y0:Y1, X0:X1]; z += (g * .8 + z * .2 - z) * m; e.stdin.write(np.clip(B + .5, 0, 255).astype('u1').tobytes())
        e.stdin.close(); assert e.wait() == 0; os.replace(o + '.tmp.mp4', o); print(os.path.basename(o), N, 'rosto', (x1 - x0, y1 - y0), '%.0fs (%.2fs por quadro)' % (time.time() - t, (time.time() - t) / max(1, N)), flush=True)
if __name__ == '__main__':
    if sys.argv[1] == 'placas': placas(sys.argv[2:])
    else: fala(sys.argv[2:])
    print('NITIDEZ_OK')
