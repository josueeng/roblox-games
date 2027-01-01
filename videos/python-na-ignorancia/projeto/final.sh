#!/bin/bash
# monta a aula pronta: 4 partes em paralelo, som, emenda sem recompressão, arquivo final e cópia leve. uso: final.sh N musica.wav pasta_saida
A=$(cd "$(dirname "$0")" && pwd); S=/tmp/claude-0/s/656662862081/scratchpad; PY="$S/tts/venv/bin/python"; n=$1; M=$2; O=$3; W=$A/render/a$n; mkdir -p "$O" "$W"; t0=$(date +%s)
N=$($PY -c "import json;print(json.load(open('$A/voz/a$n/linha.json'))['quadros'])"); k=$(( (N + 3) / 4 / 25 * 25 + 25 ))
rm -f $W/p?.mp4 $W/som.wav; pids=()
for i in 0 1 2 3; do a=$((i * k)); b=$((a + k)); [ $b -gt $N ] && b=$N; [ $a -lt $N ] && { T=1 $PY $A/filme.py $n $W/p$i.mp4 $a $b & pids+=($!); }; done
for p in "${pids[@]}"; do wait $p || { echo "ERRO na parte $p"; exit 1; }; done
$PY $A/som.py $n $W/som.wav $M || exit 1
ls $W/p?.mp4 | sed "s/^/file '/;s/$/'/" > $W/lista.txt
V="-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv"; f=$O/aula-$n
ffmpeg -v error -y -f concat -safe 0 -i $W/lista.txt -i $W/som.wav -map 0:v -map 1:a -c:v libx264 -preset medium -profile:v high -b:v 12M -maxrate 18M -bufsize 24M -g 50 -pix_fmt yuv420p $V -c:a aac -aac_tns 0 -b:a 256k -ar 48000 -movflags +faststart -shortest $f.mp4 || exit 1
ffmpeg -v error -y -i $f.mp4 -vf scale=720:1280:flags=lanczos -c:v libx264 -preset medium -crf 25 -maxrate 1900k -bufsize 3800k -pix_fmt yuv420p $V -c:a aac -aac_tns 0 -b:a 128k -movflags +faststart $f-leve.mp4
ls -la $f*.mp4; echo "FINAL_OK aula $n em $(( $(date +%s) - t0 ))s"
