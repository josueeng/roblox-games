#!/bin/bash
# final.sh pasta_de_saida audio.wav [pasta_dos_trechos]
# junta os trechos QUADRO1-QUADRO2.mp4 (o segundo quadro nao entra) e gera os dois MP4, 24 quadros por segundo, BT.709
set -e; S=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd); O=$1; A=$2; T=${3:-$S/mont/tre}; N=anuncio-sites-rio-do-sul; mkdir -p "$O"
FIM=$(python3 -c "import json;print(round(json.load(open('$S/ui/tempo.json'))['fim']*24))")
I=(); F=""; k=0; q=0
for f in "$T"/[0-9]*-[0-9]*.mp4; do
  b=$(basename "$f" .mp4); a=$((10#${b%-*})); z=$((10#${b#*-}))
  n=$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "$f" | tr -d ',')
  [ "$a" = "$q" ] && [ "$n" = "$((z-a))" ] || { echo "trecho fora de ordem ou incompleto: $b ($n quadros, esperava comecar em $q)"; exit 1; }
  I+=(-i "$f"); F+="[$k:v]setpts=N/24/TB[v$k];"; k=$((k+1)); q=$z
done
[ "$q" = "$FIM" ] || { echo "os trechos vao ate o quadro $q, o video tem $FIM"; exit 1; }
for ((i=0;i<k;i++)); do F+="[v$i]"; done; F+="concat=n=$k:v=1:a=0,fps=24,format=yuv420p"
COR="-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"; P=$(mktemp -d)
LEVE="hqdn3d=1.5:1.2:3.5:3"; WA="-c:v libx264 -profile:v high -preset slow -b:v 3650k -maxrate 7M -bufsize 10M $COR"
ffmpeg -y -v error "${I[@]}" -i "$A" -filter_complex "$F,split=2[h][w0];[w0]$LEVE[w]" \
 -map "[h]" -map $k:a -c:v libx264 -profile:v high -level 4.2 -preset slow -b:v 18M -maxrate 24M -bufsize 36M -g 48 $COR -c:a aac -b:a 320k -ar 48000 -movflags +faststart "$O/$N-hd.mp4" \
 -map "[w]" -an $WA -pass:v 1 -passlogfile:v "$P/p" -f null /dev/null
for f in "$P"/p-[1-9]*.log*; do cp "$f" "$P/p-0.log${f##*.log}"; done  # o registro da primeira passada leva o numero da faixa de video
ffmpeg -y -v error "${I[@]}" -i "$A" -filter_complex "$F,$LEVE[w]" -map "[w]" -map $k:a $WA -pass:v 2 -passlogfile:v "$P/p" -c:a aac -b:a 160k -ar 48000 -movflags +faststart "$O/$N-whatsapp.mp4"
echo "FINAL_OK $q quadros"; ls -la "$O"/*.mp4
