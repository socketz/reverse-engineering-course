#!/usr/bin/env python3
"""Emite latidos con secuencia creciente a un fichero JSONL."""
import json, sys, time

ruta = sys.argv[1] if len(sys.argv) > 1 else "/workspace/tmp/telemetria.jsonl"
n = int(sys.argv[2]) if len(sys.argv) > 2 else 3
with open(ruta, "a") as f:
    for i in range(1, n + 1):
        f.write(json.dumps({"seq": i, "ts": time.time(), "tipo": "heartbeat"}) + "\n")
        f.flush()
        time.sleep(0.2)
print(f"emitidos={n} en {ruta}")
