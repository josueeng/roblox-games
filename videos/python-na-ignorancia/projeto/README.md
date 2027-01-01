# Projeto da série

Código que gera os vídeos do zero. Tudo roda na CPU.

| Arquivo | O que faz |
|---|---|
| `roteiro.py` | Falas das 5 aulas, com quem fala e o tom de cada uma |
| `direcao.py` | Direção: planos de câmera, código na lousa, letreiros, sons e paradas da música, tudo preso às palavras faladas |
| `voz.py`, `outra_voz.py`, `tempo.py` | Pedido das vozes, tomadas extras e montagem da linha do tempo, com o instante de cada palavra. Se passar de 1 minuto, encurta primeiro os silêncios e só depois acelera um pouco a fala |
| `pede_fala.py`, `fala_aula.sh` | Pedido dos vídeos em que os personagens falam |
| `cuida_falas.py`, `refaz.sh`, `escolhe.sh` | Medem cada vídeo de fala, geram de novo os que saíram moles e trocam pelo melhor |
| `detalhe.py`, `grade_local.py` | Levam a textura da foto (pele, palha, tecido) para o vídeo da fala e tiram o pontilhado que o gerador deixa a cada 24 quadros |
| `nitidez.py` | Amplia as fotos e separa a pessoa do fundo |
| `quadro.py`, `lousa.py` | Lousa com código, folhetos de cordel, varal e letreiros |
| `filme.py` | Montador: gera cada quadro do vídeo |
| `baiao.py`, `som.py` | Baião da série, tocado nota a nota com instrumentos gravados, e mixagem |
| `final.sh`, `confere.py` | Arquivo final e conferência automática |
| `fecha_aula.sh` | Aula inteira depois das vozes: falas em vídeo, montagem e conferência |
| `capa.py`, `textos.py` | Capas; título e descrição de cada aula a partir de `publicar.md` |
| `capa_pagina.py`, `simula_pagina.py` | Capa e foto de perfil da página no Facebook; prévia com os cortes do celular e do computador |
| `codigo/` | Programas ensinados nas aulas, com o teste que roda todos (`testa.py`) |

## Ferramentas e licenças

| Item | Uso | Licença |
|---|---|---|
| FLUX.2 klein 4B | Fotos dos personagens, bodega e xilogravuras | Apache 2.0 |
| VoxCPM2 | Vozes, criadas a partir de descrição (nenhuma pessoa real foi copiada) | Apache 2.0 |
| LiveTalk-DH / FlashHead Lite | Fala sincronizada | Apache 2.0 (o decodificador LTX 0.9 usa OpenRAIL-M) |
| FluidR3 GM (Frank Wen) | Sanfona e baixo gravados, usados no baião original da série | MIT |
| Real-ESRGAN | Ampliação das fotos | BSD 3 |
| MODNet | Recorte da pessoa | Apache 2.0 |
| BigSoundBank (Joseph Sardin) | Jumento, sino, porta, moedas, lata, tambor, triângulo e outros sons gravados | Uso livre, inclusive comercial (CC0) |
| JetBrains Mono, Londrina Solid | Letras | SIL OFL |
| Permanent Marker | Letra da lata | Apache 2.0 |

Os modelos não estão no repositório por causa do tamanho.
