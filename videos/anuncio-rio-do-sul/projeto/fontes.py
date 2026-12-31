# baixa o material de terceiros usado no video (as licencas permitem usar, mas nao redistribuir os originais)
import os, subprocess as sp
from concurrent.futures import ThreadPoolExecutor
D = os.path.dirname(os.path.abspath(__file__)) + '/'
CLIPES = {  # Coverr: https://coverr.co/videos/<nome>
    'iphone-with-green-screen-psjanamivz': 'https://cdn.coverr.co/videos/coverr-iphone-with-green-screen-6732/1080p.mp4?download=true',
    'putting-frosting-on-cupcakes-pi0pedcram': 'https://cdn.coverr.co/videos/coverr-putting-frosting-on-cupcakes-7908/1080p.mp4?download=true',
    'sweet-treats-for-valentines-day-ezegq48fob': 'https://cdn.coverr.co/videos/coverr-sweet-treats-for-valentine-s-day-7881/1080p.mp4?download=true',
    'taking-photos-of-cupcakes-zzzaw46qiu': 'https://cdn.coverr.co/videos/coverr-taking-photos-of-cupcakes-235/1080p.mp4?download=true',
    'using-iphone-with-green-screen-7qzcrtc3h9': 'https://cdn.coverr.co/videos/coverr-using-iphone-with-green-screen-332/1080p.mp4?download=true',
    'valentines-day-cakes-on-a-table-d4qybzbz49': 'https://cdn.coverr.co/videos/coverr-valentine-s-day-cakes-on-a-table-5821/1080p.mp4?download=true',
    'woman-smiling-and-using-iphone-dct1xppawo': 'https://cdn.coverr.co/videos/coverr-woman-smiling-and-using-iphone-292/1080p.mp4?download=true',
}
BAIXA = {f'clipes/{n}.mp4': u for n, u in CLIPES.items()}
BAIXA['musica/mp3/our_world.mp3'] = 'https://cdn.coverr.co/audios/coverr-our-world-9670/preview.mp3?download=true'
for i in '0040 0128 0307 0410 1034 1731 1738 1742 2650'.split():  # BigSoundBank: https://bigsoundbank.com
    BAIXA[f'som/bsb/{i}.mp3'] = f'https://bigsoundbank.com/UPLOAD/mp3/{i}.mp3'
BAIXA['cena/tex/photo_studio_loft_hall.hdr'] = 'https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/photo_studio_loft_hall_2k.hdr'
for n in ('realesr-general-x4v3', 'realesr-general-wdn-x4v3'):  # recupera detalhe das imagens ampliadas
    BAIXA[f'sr/{n}.pth'] = f'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/{n}.pth'
for n in ('config.json', 'model.safetensors', 'preprocessor_config.json', 'processor_config.json'):  # recorte da mao
    BAIXA['sam/' + n] = 'https://huggingface.co/facebook/sam2.1-hiera-tiny/resolve/main/' + n


def um(x):
    f, u = D + x[0], x[1]
    os.makedirs(os.path.dirname(f), exist_ok=True)
    if not os.path.exists(f):
        r = sp.run(['curl', '-sfL', '--retry', '3', '-o', f + '.p', u])
        if r.returncode:
            return f'FALHOU {x[0]}  {u}'
        os.rename(f + '.p', f)
    return f'ok {x[0]}'


with ThreadPoolExecutor(4) as e:
    for r in e.map(um, BAIXA.items()):
        print(r, flush=True)
