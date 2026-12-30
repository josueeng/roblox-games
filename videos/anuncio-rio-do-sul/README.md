# Anúncio para Stories: sites em Rio do Sul e região por R$ 300

Vídeo vertical (1080×1920, 36 s, 30 quadros por segundo) em que um raio de luz passa por um prisma e se divide em seis agentes, que constroem um site na frente de quem assiste. Cada agente tem voz e uma fala própria, que também aparece em balão para quem vê sem som.

| Arquivo | Para usar em |
| --- | --- |
| `anuncio-sites-rio-do-sul-hd.mp4` | Stories e Reels do Instagram e do Facebook (76 MB) |
| `anuncio-sites-rio-do-sul-whatsapp.mp4` | Status e conversas do WhatsApp (15 MB) |
| `relatorio_qc.md` | medições de imagem e som do arquivo final |
| `projeto/` | tudo que gera o vídeo |

## Falas

| Tempo | Quem | Fala |
| --- | --- | --- |
| 0:00 | Luz | Ei, Rio do Sul! Cadê o seu site? |
| 0:03 | Luz | Relaxa. Eu trouxe a equipe! |
| 0:07 | Todos | Bora construir! |
| 0:08 | Design | Aqui, feio não entra! |
| 0:10 | Texto | Eu escrevo, você vende. |
| 0:12 | Fotos | Hummm... essa deu até fome! |
| 0:14 | Código | Abre num piscar de olhos! |
| 0:16 | WhatsApp | Clicou? Caiu no seu zap! |
| 0:18 | Publicar | E... tá no ar! |
| 0:19 | Vários | Uhul! Eba! Aí sim! |
| 0:22 | Design | Tá, mas tudo isso por quanto? |
| 0:24 | Texto | Trezentos reais. |
| 0:25 | Todos | Só?! |
| 0:26 | Luz | Sites pra Rio do Sul e região, por apenas trezentos reais. |
| 0:30 | Luz | Entra uma ideia, sai um site. Chama no WhatsApp! |

## Antes de publicar

- O telefone na tela é o das propostas deste repositório: (87) 99919-6460.
- O vídeo diz "por apenas R$ 300", sem falar em mensalidade nem anuidade. Se o valor for por ano, coloque "por ano" na tela.
- As vozes são sintéticas e as fotos dos sites de exemplo foram geradas por computador. O Instagram tem um rótulo de IA para esse tipo de conteúdo.

## Trocar o telefone ou o preço

O telefone só aparece no cartão final, então basta refazer os últimos segundos:

1. Em `projeto/film/tex.js`, mude o texto de `f_zap` (telefone) ou de `r300` e `r300cor` (preço).
2. Prepare o ambiente (passos 1 a 3 abaixo) e extraia os quadros prontos: `mkdir -p quadros && ffmpeg -i ../../anuncio-sites-rio-do-sul-hd.mp4 -start_number 0 quadros/%04d.png`.
3. Apague de `quadros/` os que mudam (0896 a 1091 no cartão final) e rode os passos 5 e 6.

O preço também é falado, aos 24 s e aos 29 s. Mudar o valor pede novas falas (textos e vozes em `projeto/vozes-geracao/`).

## Renderizar de novo

Dentro de `projeto/film`, com Python (`numpy`, `scipy`, `numba`, `opencv-python`), Node com Playwright, FFmpeg e [ISPC](https://ispc.github.io/) 1.29:

1. `(cd ../fonts && npm ci)`
2. `ISPC=/caminho/do/ispc bash engine/build.sh` (processador sem AVX-512: acrescente `ALVO=avx2-i32x8`)
3. `node tex.js && python3 mapa.py && python3 extras.py`
4. `python3 mix.py` (som, cerca de 10 s)
5. `for p in 0 1 2 3; do python3 render.py $p 4 & done; wait` (1.092 quadros, cerca de 40 min em 4 núcleos)
6. `bash entrega.sh ../..`

## Créditos e licenças

| Item | Origem | Licença |
| --- | --- | --- |
| Animação 3D, trilha e efeitos sonoros | originais, feitos por código neste projeto | do projeto |
| Vozes | Qwen3-TTS | Apache 2.0 |
| Fotos dos sites de exemplo | FLUX.2 klein 4B | Apache 2.0 |
| Fontes | Manrope, Fraunces, DM Mono, Comic Neue | OFL 1.1 |
| Ícones | Lucide; símbolo do WhatsApp de Simple Icons | ISC; CC0 (marca da Meta) |
| Mapa | malha municipal do IBGE | dado público |
| Logo | Mandacodex (`sites/terto-veiculos/proposta/mandacodex.png`) | da marca |

Os sites mostrados (restaurante, loja, oficina, salão, pousada e pet shop) são exemplos inventados, sem marca de cliente.
