#!/bin/bash
# junta.sh pasta_dos_trechos audio.wav pasta_de_saida : HD sem recomprimir a imagem e copia leve para WhatsApp (duas passagens)
# os trechos entram pela lista do ffmpeg, que preserva o tempo de exibicao de cada quadro (juntar o H.264 cru perde essa ordem)
set -e; T=$(realpath "$1"); A=$2; O=$3; N=anuncio-sites-rio-do-sul; mkdir -p "$O"; P=$(mktemp -d); q=0; FIM=$(python3 -c "import json,os;print(round(json.load(open('$(dirname "$0")/tempo.json'))['fim']*24))")
for f in "$T"/[0-9]*-[0-9]*.mp4; do b=$(basename "$f" .mp4); a=$((10#${b%-*})); z=$((10#${b#*-})); n=$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "$f" | tr -d ',')
  [ "$a" = "$q" ] && [ "$n" = "$((z-a))" ] || { echo "trecho fora de ordem ou incompleto: $b ($n quadros, esperava comecar em $q)"; exit 1; }; printf "file '%s'\nduration %s\n" "$f" "$(python3 -c "print('%.9f'%(($z-$a)/24))")" >> "$P/lista.txt"; q=$z; done
[ "$q" = "$FIM" ] || { echo "os trechos vao ate o quadro $q, o video tem $FIM"; exit 1; }
COR="-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
ffmpeg -y -v error -f concat -safe 0 -i "$P/lista.txt" -i "$A" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -movflags +faststart "$O/$N-hd.mp4"
W="-vf hqdn3d=1.5:1.2:3.5:3,format=yuv420p -c:v libx264 -profile:v high -preset slow -b:v ${LEVE:-3900k} -maxrate 7M -bufsize 10M $COR"
ffmpeg -y -v error -i "$O/$N-hd.mp4" -map 0:v $W -pass:v 1 -passlogfile:v "$P/p" -f null -
ffmpeg -y -v error -i "$O/$N-hd.mp4" -i "$A" -map 0:v -map 1:a $W -pass:v 2 -passlogfile:v "$P/p" -c:a aac -b:a 160k -ar 48000 -movflags +faststart "$O/$N-whatsapp.mp4"
echo "JUNTA_OK $q quadros"; ls -la "$O"/*.mp4
