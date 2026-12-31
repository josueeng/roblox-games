# Projeto da série

Código que gera os vídeos do zero. Tudo roda na CPU.

| Arquivo | O que faz |
|---|---|
| `roteiro.py` | Falas das 5 aulas, com quem fala e o tom de cada uma |
| `direcao.py` | Direção: planos de câmera, código na lousa, letreiros, sons e paradas da música, tudo preso às palavras faladas |
| `voz.py`, `tempo.py` | Pedido das vozes e montagem da linha do tempo, com o instante de cada palavra |
| `pede_fala.py`, `fala_aula.sh` | Pedido dos vídeos em que os personagens falam |
| `detalhe.py` | Leva a textura da foto (pele, palha, tecido) para o vídeo da fala |
| `nitidez.py` | Amplia as fotos e separa a pessoa do fundo |
| `quadro.py`, `lousa.py` | Lousa com código, folhetos de cordel, varal e letreiros |
| `filme.py` | Montador: gera cada quadro do vídeo |
| `baiao.py`, `som.py` | Baião da série, tocado nota a nota com instrumentos gravados, e mixagem |
| `final.sh`, `confere.py` | Arquivo final e conferência automática |
| `capa.py` | Capas |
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
