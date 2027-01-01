#!/usr/bin/env python3
"""Valida secuencia creciente y detecta huecos o replays en la telemetria."""
import json, sys, time

ruta = sys.argv[1] if len(sys.argv) > 1 else "/workspace/tmp/telemetria.jsonl"
ultimo = 0
for linea in open(ruta):
    e = json.loads(linea)
    s = e["seq"]
    if s <= ultimo:
        print(f"REPLAY rechazado: seq={s} (ultimo={ultimo})")
        continue
    if s != ultimo + 1:
        print(f"HUECO: esperaba {ultimo + 1}, llego {s}")
    print(f"ACK seq={s}")
    ultimo = s
ahora = time.time()
print(f"ultimo_seq={ultimo} silencio={ahora - e['ts']:.1f}s")
