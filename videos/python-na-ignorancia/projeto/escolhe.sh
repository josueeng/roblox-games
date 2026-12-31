#!/bin/bash
# troca um clipe de fala por um candidato aprovado no olho e recupera a textura. uso: escolhe.sh a2_sp_lata_0000__s103 [...]
A=$(cd "$(dirname "$0")" && pwd); PY=/tmp/claude-0/s/656662862081/scratchpad/tts/venv/bin/python; mkdir -p $A/fala/velhos
for c in "$@"; do n=${c%%__s*}; [ -f $A/fala/cand/$c.mp4 ] || { echo "não achei $c"; exit 1; }
  [ -f $A/fala/bruto/$n.mp4 ] && mv $A/fala/bruto/$n.mp4 $A/fala/velhos/${n}_$(date +%s).mp4; cp $A/fala/cand/$c.mp4 $A/fala/bruto/$n.mp4; rm -f $A/fala/$n.mp4; T=${T:-2} $PY $A/detalhe.py $A/fala/bruto/$n.mp4 | tail -1; echo "ficou $n = $c"; done
