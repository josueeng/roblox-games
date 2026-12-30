#!/bin/bash
# monta os MP4 a partir de quadros/ e audio/master.wav: entrega.sh pasta_de_saida [nome]
set -e; cd "$(dirname "$0")"; O=${1:-saida}; N=${2:-anuncio-sites-rio-do-sul}; mkdir -p "$O"
COR="-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
VF="scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p"
# HD para Stories (Instagram e Facebook)
ffmpeg -y -v error -framerate 30 -i quadros/%04d.png -i audio/master.wav -vf "$VF" -c:v libx264 -profile:v high -level 4.2 -preset slow -b:v 18M -maxrate 24M -bufsize 36M $COR -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart "$O/$N-hd.mp4"
# leve, abaixo de 16 MB, para Status e conversa do WhatsApp (2 passadas, grao suavizado para render mais)
VL="$VF,hqdn3d=2:1.5:4.5:4"
T=$(mktemp -d); ffmpeg -y -v error -framerate 30 -i quadros/%04d.png -vf "$VL" -c:v libx264 -profile:v high -preset slow -b:v 3200k -maxrate 6M -bufsize 9M $COR -pass:v 1 -passlogfile:v $T/p -an -f null -
ffmpeg -y -v error -framerate 30 -i quadros/%04d.png -i audio/master.wav -vf "$VL" -c:v libx264 -profile:v high -preset slow -b:v 3200k -maxrate 6M -bufsize 9M $COR -pass:v 2 -passlogfile:v $T/p -c:a aac -b:a 160k -ar 48000 -shortest -movflags +faststart "$O/$N-whatsapp.mp4"; rm -rf $T
ls -la "$O"
