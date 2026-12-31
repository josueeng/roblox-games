#!/bin/bash
# gera todas as falas em vídeo de uma aula (2 processos dividindo os pedidos), refaz as que amoleceram e recupera a textura da foto. uso: fala_aula.sh N [processos]
A=$(cd "$(dirname "$0")" && pwd); S=/tmp/claude-0/s/656662862081/scratchpad; PY="$S/tts/venv/bin/python"; export PYTHONPATH=$S/img/pkgs; k=${2:-2}
$PY $A/pede_fala.py $1 $A/fala/pedido_a$1.json || exit 1
pids=(); for i in $(seq 0 $((k - 1))); do T=$((4 / k)) $PY $S/prof/src/fala.py $A/fala/pedido_a$1.json $A/fala/bruto $i/$k & pids+=($!); done
for p in "${pids[@]}"; do wait $p || { echo "ERRO na fala"; exit 1; }; done
echo "CLIPES_PRONTOS $(date +%H:%M:%S)"; $PY $A/cuida_falas.py $1 || { echo "ERRO ao cuidar das falas"; exit 1; }
T=4 $PY $A/detalhe.py $A/fala/bruto/a$1_*.mp4 && echo FALA_AULA_OK
