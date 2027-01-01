#!/bin/bash
# refaz clipes de fala fracos com outras sementes, em fala/cand (o clipe em uso não muda). uso: refaz.sh N "clipe clipe" "semente semente" [linhas de execução]
A=$(cd "$(dirname "$0")" && pwd); S=/tmp/claude-0/s/656662862081/scratchpad; PY="$S/tts/venv/bin/python"; export PYTHONPATH=$S/img/pkgs; mkdir -p $A/fala/cand
PED=$A/fala/cand/pedido_$1_$(date +%s)_$$.json; $PY - "$A/fala/pedido_a$1.json" "$2" "$3" $PED <<'PYEOF' || exit 1
import sys, json
J = {j['n']: j for j in json.load(open(sys.argv[1]))}; O = []
for n in sys.argv[2].split():
    for s in sys.argv[3].split(): O.append(dict(J[n], n=f'{n}__s{s}', seed=int(s)))
json.dump(O, open(sys.argv[4], 'w'), indent=1); print('refazer', [o['n'] for o in O])
PYEOF
T=${4:-2} $PY $S/prof/src/fala.py $PED $A/fala/cand 0/1 && echo REFAZ_OK
