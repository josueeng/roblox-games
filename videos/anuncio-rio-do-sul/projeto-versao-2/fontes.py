# baixa o material de terceiros usado no video (as licencas permitem usar, mas nao redistribuir os originais)
import os, subprocess as sp
from concurrent.futures import ThreadPoolExecutor
D = os.path.dirname(os.path.abspath(__file__)) + '/'
PH = 'https://dl.polyhaven.org/file/ph-assets/'
CLIPES = {  # Coverr: https://coverr.co/videos/<nome>
    'a-graphic-designer-scrolls-his-website-8hrujf7oyd': 'https://cdn.coverr.co/videos/coverr-a-graphic-designer-scrolls-his-website-9604/1080p.mp4?download=true',
    'a-man-working-on-a-laptop-at-the-office-ateyvbvtie': 'https://cdn.coverr.co/videos/coverr-a-man-working-on-a-laptop-at-the-office-9085/1080p.mp4?download=true',
    'a-woman-smiling-while-using-her-smartphone-5kfvzwrrni': 'https://cdn.coverr.co/videos/coverr-a-woman-smiling-while-using-her-smartphone-1705/1080p.mp4?download=true',
    'barista-gives-coffee-to-a-customer-o0v2li1o0w': 'https://cdn.coverr.co/videos/coverr-barista-hands-the-coffee-to-the-customer-7194/1080p.mp4?download=true',
    'chef-cooking-in-a-restaurant-d7i8bxpc5k': 'https://cdn.coverr.co/videos/coverr-chef-cooking-in-a-restaurant-3327/1080p.mp4?download=true',
    'coding-on-a-laptop-rxf1hyrfkk': 'https://cdn.coverr.co/videos/coverr-coding-on-a-laptop-2116/1080p.mp4?download=true',
    'cutting-hair-in-the-barbershop-iv8kbspqpf': 'https://cdn.coverr.co/videos/coverr-cutting-hair-in-the-barbershop-6113/1080p.mp4?download=true',
    'decorating-a-cake-ru8ds0zbis': 'https://cdn.coverr.co/videos/coverr-decorating-a-cake-9004/1080p.mp4?download=true',
    'decorating-cupcakes-with-frosting-xpniryhjeo': 'https://cdn.coverr.co/videos/coverr-decorating-cupcakes-with-frosting-9251/1080p.mp4?download=true',
    'decorating-cupcakes-with-sprinkles-9qntiw8kom': 'https://cdn.coverr.co/videos/coverr-decorating-cupcakes-with-sprinkles-6323/1080p.mp4?download=true',
    'festive-desserts-for-valentines-day-nzfrb2ksfd': 'https://cdn.coverr.co/videos/coverr-festive-desserts-for-valentine-s-day-1267/1080p.mp4?download=true',
    'putting-frosting-on-cupcakes-pi0pedcram': 'https://cdn.coverr.co/videos/coverr-putting-frosting-on-cupcakes-7908/1080p.mp4?download=true',
    'sketching-an-iphone-jvaozc3ciu': 'https://cdn.coverr.co/videos/coverr-sketching-an-iphone-8761/1080p.mp4?download=true',
    'taking-photos-of-cupcakes-zzzaw46qiu': 'https://cdn.coverr.co/videos/coverr-taking-photos-of-cupcakes-235/1080p.mp4?download=true',
    'typing-on-a-laptop-keyboard-wy1qd1rw2k': 'https://cdn.coverr.co/videos/coverr-typing-on-a-laptop-keyboard-8013/1080p.mp4?download=true',
    'valentines-day-cake-a7fvwsm2ui': 'https://cdn.coverr.co/videos/coverr-valentine-s-day-cake-9154/1080p.mp4?download=true',
    'valentines-day-cakes-on-a-table-d4qybzbz49': 'https://cdn.coverr.co/videos/coverr-valentine-s-day-cakes-on-a-table-5821/1080p.mp4?download=true',
}
BAIXA = {f'clipes/{n}.mp4': u for n, u in CLIPES.items()}
BAIXA['musica/mp3/our_world.mp3'] = 'https://cdn.coverr.co/audios/coverr-our-world-9670/preview.mp3?download=true'
for i in '0128 0307 0410 0485 0890 1035 1426 1731 1738 1742 2561 2650 2747'.split():  # BigSoundBank: https://bigsoundbank.com
    BAIXA[f'som/bsb/{i}.mp3'] = f'https://bigsoundbank.com/UPLOAD/mp3/{i}.mp3'
BAIXA['cena/tex/photo_studio_loft_hall.hdr'] = PH + 'HDRIs/hdr/2k/photo_studio_loft_hall_2k.hdr'
for n, r in dict(gp_diffuse='diff', gp_rough='rough', gp_nor_gl='nor_gl').items():
    BAIXA[f'cena/tex/{n}.jpg'] = PH + f'Textures/jpg/2k/grey_plaster_03/grey_plaster_03_{r}_2k.jpg'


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
