#!/bin/bash
# aula inteira depois das vozes: falas em vídeo que faltam, montagem e conferência. uso: fecha_aula.sh N pasta_saida
A=$(cd "$(dirname "$0")" && pwd); PY=/tmp/claude-0/s/656662862081/scratchpad/tts/venv/bin/python; cd $A
bash fala_aula.sh $1 2 || exit 1
rm -f fala/r_sp_testa_muda.mp4.tmp.mp4; T=4 $PY detalhe.py fala/bruto/r_*.mp4
echo "FALAS_PRONTAS $(date +%H:%M:%S)"; bash final.sh $1 musica/baiao.wav $2 || exit 1
$PY confere.py $1 $2/aula-$1.mp4 --ouve; echo "FECHOU aula $1 $(date +%H:%M:%S)"
