#!/bin/bash
# troca o preco, a cidade ou o telefone do cartao final: edite os textos em filme/ui3.js e rode este arquivo.
# so os 10 segundos finais sao refeitos; o resto da imagem e o som vem do video pronto.   saida: pasta novo/
# precisa de: FFmpeg, Node com Playwright e Python com numpy e opencv-python
set -e; cd "$(dirname "$0")"; HD=${1:-../anuncio-sites-rio-do-sul-hd.mp4}; HD=$(realpath "$HD")
[ -d fonts/node_modules ] || (cd fonts && npm ci)
cd filme; mkdir -p tre_final
node captura3.js tp 0 1 432 672
./render.sh tre_final 432-492 492-552 552-612 612-672
ffmpeg -y -v error -i "$HD" -map 0:v -c copy -frames:v 432 tre_final/000-432.mp4
ffmpeg -y -v error -i "$HD" -vn -c:a pcm_s16le som.wav
./junta.sh tre_final som.wav ../novo
