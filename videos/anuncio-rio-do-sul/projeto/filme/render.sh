#!/bin/bash
# render.sh pasta a-b a-b ...   (quadros a ate b-1), quatro de cada vez
cd "$(dirname "$0")"; O=$1; shift; mkdir -p "$O"
printf '%s\n' "$@" | OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 xargs -P 4 -I{} bash -c 'r={}; a=${r%-*}; b=${r#*-}; f=$(printf "%s/%03d-%03d.mp4" "'"$O"'" $a $b); python3 filme3.py r $a $b "$f" || echo "FALHOU $r"'
echo RENDER_FIM
