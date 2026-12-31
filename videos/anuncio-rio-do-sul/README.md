# Anúncio para Stories: sites em Rio do Sul e região por R$ 300

Vídeo vertical (1080×1920, 28 s) que conta uma história só. A confeiteira termina os cupcakes, fotografa com o celular e deixa o aparelho na mesa. Um raio de luz entra no prisma, se divide em cores, e quatro agentes constroem o site ali mesmo, com aquela foto. A cliente encontra o site, pede pelo WhatsApp, e o pedido chega ao celular da confeiteira.

| Arquivo | Para usar em |
| --- | --- |
| `anuncio-sites-rio-do-sul-hd.mp4` | Stories e Reels do Instagram e do Facebook |
| `anuncio-sites-rio-do-sul-whatsapp.mp4` | Status e conversas do WhatsApp (menos de 16 MB) |
| `relatorio_qc.md` | medições de imagem e som dos arquivos finais |
| `projeto/` | tudo que gera o vídeo |
| `projeto-versao-2/` e `projeto-versao-1/` | as versões anteriores, que foram substituídas |

## O que liga uma cena à outra

| Tempo | Cena | O que passa para a próxima |
| --- | --- | --- |
| 0:00 | A cobertura do cupcake | o cupcake pronto |
| 0:01 | A foto no celular | a mesma foto, no mesmo lugar da tela |
| 0:03 | O celular na mesa, o prisma e os agentes | a câmera mergulha na tela |
| 0:06 | O site sendo construído | o site pronto sobe e muda de mão |
| 0:13 | O mesmo site no celular da cliente | o toque no botão do WhatsApp |
| 0:15 | A cliente escreve o pedido | o balão da mensagem |
| 0:17 | O pedido chega à mesa da confeiteira | a mesma mesa vira o fundo da oferta |
| 0:19 | Preço, região, marca e telefone | |

## Locução

| Tempo | Fala |
| --- | --- |
| 0:00 | Quem faz com capricho merece ser encontrado. |
| 0:03 | Por isso, vários agentes constroem o seu site ao mesmo tempo. |
| 0:07 | Enquanto um cuida do design, outro escreve os textos, outro prepara as fotos, e outro programa. |
| 0:13 | Pronto. O cliente encontra, gosta, e já pede pelo WhatsApp. |
| 0:18 | Tudo isso por apenas trezentos reais, para Rio do Sul e região. |
| 0:22 | Mandacodex. Chame no WhatsApp e seja encontrado. |

## Antes de publicar

- O telefone na tela é **(87) 98824-0460**. Ele aparece nos últimos 4,5 segundos.
- O vídeo diz "por apenas R$ 300", sem falar em mensalidade nem anuidade. Se o valor for por ano, vale colocar "por ano" na tela.
- A voz é sintética. Para usar uma voz gravada, veja "Trocar a locução".
- As pessoas são de banco de imagens com licença para uso comercial. "Sua Confeitaria" é um site de exemplo, inventado, e o pedido no WhatsApp é uma encenação.

## Trocar o telefone ou o preço na tela

1. Abra `projeto/filme/ui3.js`. O telefone está na linha do `id="num"`, e o preço e a cidade, na linha do `id="of"`.
2. Rode `cd projeto && ./troca_final.sh`. Só os 10 segundos finais são refeitos, em poucos minutos. O resto da imagem e o som vêm do vídeo pronto.
3. Os dois arquivos novos saem em `projeto/novo/`.

Precisa de FFmpeg, Node com Playwright e Python com `numpy` e `opencv-python`. O preço também é falado: mudar o valor pede uma nova gravação da frase.

## Trocar a locução

1. Grave o texto inteiro numa tomada só, em WAV mono de 48 kHz, num lugar silencioso, e salve por cima de `projeto/voz/b1.wav`.
2. Em `projeto/voz`, rode `python3 palavras.py b1.wav`, que marca o tempo de cada palavra (pede `faster-whisper` e `librosa`).
3. Siga "Renderizar de novo". Os cortes caem na batida da música, então confira em `projeto/filme/tempo.py` se cada frase ainda cai na cena certa.

Para gerar outra leitura com a mesma voz sintética, edite `projeto/voz/fala.json` e rode `python3 vox.py fala.json nova`, com o modelo [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) na pasta `projeto/voz/vox`. O áudio sai em `nova/b1.wav`.

## Renderizar de novo

`projeto/refaz.sh` traz todos os passos, na ordem, com os programas de que cada um precisa. Ele baixa filmagens, trilha, sons e modelos (as licenças permitem usar, mas não republicar os originais aqui). Os 92 quadros 3D já calculados vêm em `projeto/mesa/q3`, porque levam cerca de 1 hora para refazer.

A montagem, os textos e o som foram testados a partir desta pasta e dão o mesmo resultado. O caminho completo, do download ao fim, ainda não foi testado em outro computador.

## Créditos e licenças

| Item | Origem | Licença |
| --- | --- | --- |
| Filmagens (lista em `projeto/fontes.py`) | [Coverr](https://coverr.co) | uso comercial livre, sem redistribuir os originais |
| Trilha "Our World" | [Coverr](https://coverr.co/stock-music) | a mesma |
| Sons gravados (câmera, teclado, toque, sinos, celular vibrando) | [BigSoundBank](https://bigsoundbank.com) | livre, inclusive comercial |
| Voz | VoxCPM2, a partir de uma descrição em texto (não imita nenhuma pessoa real) | Apache 2.0 |
| Recorte da mão | SAM 2.1 | Apache 2.0 |
| Detalhe das imagens ampliadas | Real-ESRGAN | BSD 3 |
| Prisma, luz e celular em 3D | cena original em Blender, com iluminação da [Poly Haven](https://polyhaven.com) | do projeto; CC0 |
| Fontes | Manrope, Fraunces e DM Mono | OFL 1.1 |
| Ícone do WhatsApp | Simple Icons | CC0 (marca da Meta) |
| Logo | Mandacodex (`sites/terto-veiculos/proposta/mandacodex.png`) | da marca |
