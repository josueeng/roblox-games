set -e; cd "$(dirname "$0")"; ISPC=${ISPC:-ispc}
$ISPC prisma.ispc -O3 --opt=fast-math --math-lib=fast --target=${ALVO:-avx512skx-x16} --pic -o prisma.o 2>&1 | grep -v "Performance Warning" | grep -E "Error|error|Warning" -A6 | head -80 || true
g++ -O3 -march=native -fopenmp -fPIC -shared host.cpp prisma.o -o libprisma.so && echo COMPILOU
