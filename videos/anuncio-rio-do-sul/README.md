# Anúncio para Stories: sites em Rio do Sul e região por R$ 300

Vídeo vertical (1080×1920, 31,5 s) com imagens reais filmadas, um narrador só e linguagem de comercial. Uma cliente procura uma confeitaria no celular. Um raio de luz entra no prisma, se divide, e quatro agentes constroem o site ao mesmo tempo. No fim, a mesma cliente faz o pedido pelo WhatsApp.

| Arquivo | Para usar em |
| --- | --- |
| `anuncio-sites-rio-do-sul-hd.mp4` | Stories e Reels do Instagram e do Facebook |
| `anuncio-sites-rio-do-sul-whatsapp.mp4` | Status e conversas do WhatsApp (menos de 16 MB) |
| `relatorio_qc.md` | medições de imagem e som dos arquivos finais |
| `projeto/` | tudo que gera o vídeo |
| `projeto-versao-1/` | a primeira versão, com personagens, que foi substituída |

## Locução

| Tempo | Fala |
| --- | --- |
| 0:00 | O seu próximo cliente está procurando agora. |
| 0:04 | Ele vai encontrar você? |
| 0:06 | Vários agentes constroem o seu site. |
| 0:09 | Ao mesmo tempo. |
| 0:10 | Um no design. Um no texto. Um nas fotos. Um no código. |
| 0:16 | E um só objetivo: levar o cliente até o seu WhatsApp. |
| 0:20 | Site profissional, para Rio do Sul e região, por apenas trezentos reais. |
| 0:26 | Mandacodex. Chame no WhatsApp e peça o seu. |

## Antes de publicar

- O telefone na tela é **(87) 98824-0460**. Ele só aparece no cartão final.
- O vídeo diz "por apenas R$ 300", sem falar em mensalidade nem anuidade. Se o valor for por ano, vale colocar "por ano" na tela.
- A voz é sintética. Para usar uma voz gravada, veja "Trocar a locução".
- As pessoas são de banco de imagens com licença para uso comercial. "Sua Confeitaria" é um site de exemplo, inventado.

## Trocar o telefone ou o preço na tela

Os textos do final estão em `projeto/ui/ui.js`, na função `monta()`, cena `s6`. Eles só aparecem nos últimos 8,5 segundos, então dá para refazer só esse trecho e aproveitar o resto do MP4 pronto:

```bash
cd projeto
(cd fonts && npm ci) && python3 fontes.py && python3 site/fotos.py && python3 mont/prepara.py
node ui/captura.js 0 1 552 756
mkdir -p mont/tre
ffmpeg -i ../anuncio-sites-rio-do-sul-hd.mp4 -frames:v 552 -an -c:v libx264 -crf 6 mont/tre/00000-00552.mp4
python3 mont/filme.py r 552 756 mont/tre/00552-00756.mp4
ffmpeg -i ../anuncio-sites-rio-do-sul-hd.mp4 -vn mix/pronto.wav
bash mont/final.sh .. mix/pronto.wav
```

O preço também é falado: mudar o valor pede uma nova gravação da frase.

## Trocar a locução

1. Grave as seis falas em WAV mono de 48 kHz, num lugar silencioso, e salve em `projeto/voz3/` com nomes seus.
2. Rode `python3 palavras.py` nos arquivos (marca o tempo de cada palavra; pede `faster-whisper` e `librosa`) e aponte os nomes em `escolha.json`.
3. Siga "Renderizar de novo" a partir do passo 2: o vídeo se ajusta sozinho à duração das falas.

Para uma frase nova com a mesma voz sintética, edite os textos de `projeto/voz3/j4.py` e rode, dentro de `voz3`, `python3 j4.py && python3 vox.py j4.json v6`. O modelo [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) deve estar na pasta `voz3/vox`.

## Renderizar de novo

Dentro de `projeto`, com FFmpeg, Node com Playwright e Python (`numpy`, `scipy`, `opencv-python`, `soundfile`). O prisma pede também `bpy` e `OpenEXR`:

1. `(cd fonts && npm ci) && python3 fontes.py` baixa fontes, filmagens, trilha, sons e texturas. As licenças permitem usar, mas não republicar os originais aqui.
2. `(cd voz3 && python3 monta_voz.py escolha.json)` monta a locução e grava os tempos do vídeo em `ui/tempo.json`.
3. `python3 site/fotos.py && python3 mont/mao/fonte.py && node ui/telas.js && python3 mont/prepara.py` prepara as fotos do site, as telas do celular e as cenas.
4. `cd cena && AZ=-84 TX=.55,.2825 RZ=110 python3 cena.py exr 0 97 1 720 28 && python3 converte.py; cd ..` renderiza o prisma (cerca de 1 minuto por quadro).
5. `node ui/captura.js 0 1` desenha textos, celular e cursores.
6. `mkdir -p mont/tre && python3 mont/filme.py r 0 756 mont/tre/00000-00756.mp4` compõe tudo. Para ir mais rápido, divida em trechos e rode ao mesmo tempo.
7. `python3 mix/mix2.py mix/mix2.wav && bash mont/final.sh .. mix/mix2.wav` faz o som e os dois MP4.

O recorte do polegar na cena do celular já vem pronto (`mont/mao/dedo.npz`). Ele foi feito com `rastreia.py`, `recorta.py` e `une.py`.

## Créditos e licenças

| Item | Origem | Licença |
| --- | --- | --- |
| Filmagens (lista em `projeto/fontes.py`) | [Coverr](https://coverr.co) | uso comercial livre, sem redistribuir os originais |
| Trilha "Our World" | [Coverr](https://coverr.co/stock-music) | a mesma |
| Teclado, caneta, câmera, cafeteria, barbearia e cozinha | [BigSoundBank](https://bigsoundbank.com) | livre, inclusive comercial |
| Voz | VoxCPM2, a partir de uma descrição em texto (não imita nenhuma pessoa real) | Apache 2.0 |
| Recorte do polegar | SAM 2.1 | Apache 2.0 |
| Prisma | cena original em Blender, com textura e luz da [Poly Haven](https://polyhaven.com) | do projeto; CC0 |
| Fontes | Manrope, Fraunces e DM Mono | OFL 1.1 |
| Ícone do WhatsApp | Simple Icons | CC0 (marca da Meta) |
| Logo | Mandacodex (`sites/terto-veiculos/proposta/mandacodex.png`) | da marca |
