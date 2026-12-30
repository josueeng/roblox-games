# recorte do polegar (SAM 2.1 tiny, Apache 2.0) quadro a quadro + borda refinada pela cor
import os, sys, numpy as np, torch
torch.set_num_threads(int(os.environ.get('T', '3')))
torch.set_grad_enabled(False)
from transformers import Sam2Model
D = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/'
F = np.load(D + 'mont/mao/fonte.npy', mmap_mode='r')
C = np.load(D + 'mont/mao/cantos.npy')
A, Z = int(sys.argv[1]), int(sys.argv[2])
m = Sam2Model.from_pretrained(D + 'sam').eval()
MD, SD = torch.tensor([.485, .456, .406])[:, None, None], torch.tensor([.229, .224, .225])[:, None, None]
X0, Y0, W = 820, 40, 1024  # janela quadrada em volta do aparelho


out = []
for k in range(A, Z):
    i = F[k][Y0:Y0 + W, X0:X0 + W]
    c = C[k] - [X0, Y0]
    # pontos: tres no polegar, varios na tela
    u = lambda x, y: (c[0] * (1 - x) + c[1] * x) * (1 - y) + (c[3] * (1 - x) + c[2] * x) * y
    pos = [u(.80, .56), u(.93, .62), u(1.02, .74)]
    neg = [u(.35, .55), u(.5, .38), u(.55, .75), u(.86, .40), u(.3, .8), u(.62, .62)]
    P = [[[list(map(float, x)) for x in pos + neg]]]
    L = [[[1] * len(pos) + [0] * len(neg)]]
    x = (torch.tensor(i[..., ::-1].copy()).permute(2, 0, 1).float() / 255 - MD) / SD  # a janela ja tem 1024 x 1024
    e = dict(pixel_values=x[None], input_points=torch.tensor(P), input_labels=torch.tensor(L))
    o = m(**e, multimask_output=False)
    s = torch.nn.functional.interpolate(o.pred_masks[0].float(), size=(W, W), mode='bilinear', align_corners=False)[0, 0]
    a = torch.sigmoid(s).numpy()
    out.append(a.astype('f4'))
    print(k, 'nota %.3f' % float(o.iou_scores.ravel()[0]), 'area %d' % (a > .5).sum(), flush=True)
np.save(D + f'mont/mao/dedo_{A:03d}.npy', np.stack(out))
print('RECORTE_OK')
