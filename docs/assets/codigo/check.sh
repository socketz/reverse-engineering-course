#!/usr/bin/env bash
# Comprueba las salidas del laboratorio del curso.
# Uso: ./check.sh
set -u

cd "$(dirname "$0")" || exit 2
make -s all conv32 >/dev/null 2>&1 || { echo "FALLO: no compila"; exit 1; }

fallos=0
total=0

comprobar() {
    total=$((total + 1))
    local nombre="$1" esperado="$2" obtenido="$3"
    if [ "$obtenido" = "$esperado" ]; then
        echo "OK $nombre"
    else
        echo "FALLO $nombre"
        echo "  esperado: $esperado"
        echo "  obtenido: $obtenido"
        fallos=$((fallos + 1))
    fi
}

comprobar "calc 5"     "8 -2"                 "$(./calc 5)"
comprobar "insn"       "-1 255 40 60 4210752" "$(./insn)"
comprobar "control"    "7 10 30 47"           "$(./control)"
comprobar "args"       "21 36 42 778"         "$(./args)"
comprobar "frame"      "36"                   "$(./frame)"
comprobar "patterns"   "5 10 7 5"             "$(./patterns)"
comprobar "ejercicios" "1 7 10 10 120 4 2 16" "$(./ejercicios)"

total=$((total + 1))
if ./probe | grep -q "0x00000000ffffffff" && ./probe | grep -q "0xffffffffffffffff"; then
    echo "OK probe (cero extendido)"
else
    echo "FALLO probe (cero extendido)"
    fallos=$((fallos + 1))
fi

total=$((total + 1))
if ./conv32 | grep -q "^5$"; then
    echo "OK conv32 (cdecl)"
else
    echo "FALLO conv32 (cdecl)"
    fallos=$((fallos + 1))
fi

echo "$total comprobaciones, $fallos fallos"
[ "$fallos" -eq 0 ]
