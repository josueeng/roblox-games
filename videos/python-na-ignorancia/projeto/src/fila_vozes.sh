# grava as vozes das aulas pedidas, uma aula por vez. uso: fila_vozes.sh 2 3 4 5
S=/tmp/claude-0/s/656662862081/scratchpad; P=$S/prof; V=$S/tts/venv/bin/python
for n in "$@"; do echo "== voz $n"; T=4 $V $P/serie/garante_voz.py $n; done; echo VOZES_FIM
