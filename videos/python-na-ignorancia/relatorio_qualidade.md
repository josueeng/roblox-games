# Relatório de qualidade

Medições feitas nos arquivos de qualidade máxima entregues na conversa (`aula-N.mp4`, 1080x1920, 25 quadros por segundo, H.264, BT.709). As cópias em `aulas/` são as mesmas aulas, comprimidas para caber no GitHub.

| Aula | Duração | Taxa e tamanho | Volume | Quadros | Legenda contra a fala ouvida | Passou em tudo |
|---|---|---|---|---|---|---|
| 1 MANDA | 56.36 s | 12.3 Mb/s, 87.0 MB | I -14.0 LUFS, pico -1.4 dBTP | 1409 quadros, 0 pretos, maior sequência parada 0 | palavras iguais 99%, diferença típica 11 ms, 95% abaixo de 260 ms | sim |
| 2 GUARDA | 57.44 s | 12.4 Mb/s, 89.0 MB | I -14.0 LUFS, pico -1.5 dBTP | 1436 quadros, 0 pretos, maior sequência parada 0 | palavras iguais 96%, diferença típica 15 ms, 95% abaixo de 195 ms | sim |
| 3 PERGUNTA | 57.00 s | 12.4 Mb/s, 88.2 MB | I -14.0 LUFS, pico -1.6 dBTP | 1425 quadros, 0 pretos, maior sequência parada 0 | palavras iguais 87%, diferença típica 16 ms, 95% abaixo de 185 ms | sim |
| 4 DECIDE | 59.48 s | 12.4 Mb/s, 92.0 MB | I -14.0 LUFS, pico -1.6 dBTP | 1487 quadros, 0 pretos, maior sequência parada 0 | palavras iguais 96%, diferença típica 15 ms, 95% abaixo de 140 ms | sim |
| 5 REPETE | 59.52 s | 12.3 Mb/s, 91.8 MB | I -14.0 LUFS, pico -1.6 dBTP | 1488 quadros, 0 pretos, maior sequência parada 0 | palavras iguais 98%, diferença típica 11 ms, 95% abaixo de 139 ms | sim |

## Como ler

- **Volume**: o alvo é -14 LUFS, com pico abaixo de -1 dBTP, que é o padrão das redes.
- **Quadros**: procura quadro preto e imagem parada.
- **Legenda contra a fala ouvida**: um transcritor ouve o vídeo pronto sem ver o roteiro. A conta compara as palavras que ele entendeu com as da legenda e o instante de cada uma. Na aula 3 o número é menor porque ele escreve valores em algarismos ("22222", "10") e troca os comandos em inglês.

## O que foi conferido além dos números

- Folha de contato de cada aula (um quadro a cada 0,8 s) e os quadros em volta de cada corte.
- O trecho mais fraco de cada clipe de fala. Os que ficaram moles foram gerados de novo.
- O controle automático do guia de motion: as cinco aulas aprovadas.
- Os programas mostrados na lousa e os que estão nas descrições foram executados e dão o resultado que aparece no vídeo (`codigo/testa.py`).

## O que não foi conferido

- A conferência foi feita por quadros, medições e transcrição, sem ninguém assistir nem escutar. Vale ouvir cada aula uma vez com fone antes de postar.
- Nas aulas 1, 2 e 3, um quadro isolado (4 centésimos de segundo) em alguns clipes tem um leve pontilhado na pele, na emenda dos blocos do gerador. Não se percebe com o vídeo rodando. Nas aulas 4 e 5 ele é removido por `grade_local.py`.
