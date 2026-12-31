#!/bin/bash
# refaz o filme do zero, na ordem em que ele foi feito
# precisa de: FFmpeg, Node com Playwright, Python com numpy scipy opencv-python soundfile pyloudnorm torch transformers bpy OpenEXR
set -e; cd "$(dirname "$0")"; P=${PYTHON:-python3}
(cd fonts && npm ci); $P fontes.py
# 1. mesa limpa, em alta resolucao, a partir da filmagem
(cd mesa; $P media.py; $P entrada.py; DN=.6 $P sr.py sr_in.npy sr_out.npy; $P placa.py; $P texturas.py)
# 2. foto que a confeiteira tira, sem os textos em ingles da camera
(cd clique; $P rastreia.py; $P corrige.py; $P foto_limpa.py; DN=.7 $P ../mesa/sr.py tela_in.npy tela_sr.npy; $P completa.py; $P limpa_quadros.py)
# 3. fotos dos produtos do site
(cd foto; $P cartoes.py)
# 4. celular e mao da cliente
(cd cliente; mkdir -p a b; $P extrai.py; $P recorta2.py $(seq 134 150); $P tela.py; DN=.7 $P ../mesa/sr.py ref_in.npy ref_sr.npy
 $P -c "import numpy as np; a=np.load('ref_sr.npy').astype('f4'); np.save('ref_sr.npy',(np.clip(a,0,1)*255+.5).astype('u1'))")
# 5. tempos do filme, tirados da locucao
(cd filme; $P tempo.py; $P quads.py; $P cache.py)
# 6. prisma, luz e celular em 3D. os quadros ja calculados (mesa/q3) sao aproveitados: apague a pasta para refazer (cerca de 1 hora)
(cd mesa; $P mapas.py 0 1; $P trabalhos.py; [ -f sombra/sombra.npz ] || $P cena3d.py sombra sb.json; for j in a b c d e; do $P cena3d.py q3 f_$j.json; done)
# 7. mao que coloca o cupcake na mesa
(cd pedido; $P alinha.py)
# 8. textos e telas, som, imagem e os dois arquivos finais
cd filme; ./cap_tudo.sh; $P mix3.py mix.wav
./render.sh tre 0-36 36-72 $(for a in $(seq 72 24 648); do echo $a-$((a+24)); done)
./junta.sh tre mix.wav ../..
