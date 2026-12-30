#!/bin/bash
# provas.sh saida.jpg colunas largura t1 t2 ... : captura os graficos, compoe em 3 processos e monta a folha
S=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd); o=$1; c=$2; w=$3; shift 3
L=$(python3 -c "import sys; print(','.join(str(round(float(t)*24)) for t in sys.argv[1:]))" "$@"); (cd $S/ui && LISTA=$L SAIDA=capp node captura.js)
cd $S/mont; export CAP=capp; A=(); B=(); C=(); i=0; for t in "$@"; do case $((i%3)) in 0) A+=($t);; 1) B+=($t);; 2) C+=($t);; esac; i=$((i+1)); done
(python3 filme.py q ${A[@]} | grep -v ok & [ ${#B[@]} -gt 0 ] && python3 filme.py q ${B[@]} | grep -v ok & [ ${#C[@]} -gt 0 ] && python3 filme.py q ${C[@]} | grep -v ok & wait)
python3 - $o $c $w "$@" <<'PY'
import sys,cv2,numpy as np
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); r=[]
for t in sys.argv[4:]:
    i=cv2.resize(cv2.imread('prova/%05.2f.png'%float(t)),(w,w*16//9),interpolation=cv2.INTER_AREA); cv2.putText(i,t,(8,20),0,.5,(0,0,0),3); cv2.putText(i,t,(8,20),0,.5,(255,255,255),1); r.append(i)
while len(r)%c: r.append(np.zeros_like(r[0]))
cv2.imwrite(o,np.vstack([np.hstack(r[i:i+c]) for i in range(0,len(r),c)]),[1,92])
PY
