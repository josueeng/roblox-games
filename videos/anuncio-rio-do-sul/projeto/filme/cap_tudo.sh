#!/bin/bash
# captura as tres camadas graficas em partes
cd "$(dirname "$0")"; export SAIDA=cam
node captura3.js pg 0 1 72 360 > cap_pg1.log 2>&1 &
node captura3.js pg 0 1 420 473 > cap_pg2.log 2>&1
node captura3.js tb 0 1 88 162 > cap_tb.log 2>&1
wait
node captura3.js tp 0 2 0 672 > cap_tp0.log 2>&1 &
node captura3.js tp 1 2 0 672 > cap_tp1.log 2>&1
wait; echo CAPTURA_TUDO_OK; grep -h "OK\|ERRO" cap_*.log
