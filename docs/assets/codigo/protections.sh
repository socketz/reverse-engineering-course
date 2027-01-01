#!/bin/bash
for b in "$@"; do
    tipo=$(readelf -h "$b" | awk '/Type:/ {print $2}')
    pila=$(readelf -l "$b" | awk '/GNU_STACK/ {getline; print $3}')
    canario=$(nm -D "$b" 2>/dev/null | grep -c stack_chk_fail)
    fort=$(nm -D "$b" 2>/dev/null | grep -c _chk@)
    now=$(readelf -d "$b" | grep -c BIND_NOW)
    printf "%-16s tipo=%-5s pila=%-4s canario=%s fortify=%s bind_now=%s\n" "$b" "$tipo" "$pila" "$canario" "$fort" "$now"
done
