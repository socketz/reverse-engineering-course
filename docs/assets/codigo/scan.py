#!/usr/bin/env python3
"""Lanza objetivo y busca el entero 100 en sus regiones con permiso de escritura."""
import os, re, subprocess, sys

p = subprocess.Popen(["./objetivo"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
linea = p.stdout.readline().decode().strip()
print("hijo:", linea)
mapas = open(f"/proc/{p.pid}/maps").read().splitlines()
candidatos = []
mem = open(f"/proc/{p.pid}/mem", "rb", buffering=0)
for m in mapas:
    if "rw-p" not in m:
        continue
    ini, fin = [int(x, 16) for x in m.split()[0].split("-")]
    if fin - ini > 64 * 1024 * 1024:
        continue
    try:
        mem.seek(ini)
        datos = mem.read(fin - ini)
    except OSError:
        continue
    for i in range(0, len(datos) - 4, 4):
        if int.from_bytes(datos[i:i+4], "little") == 100:
            candidatos.append((ini + i, m.split()[-1] if len(m.split()) > 5 else "anon"))
print(f"candidatos={len(candidatos)}")
for a, r in candidatos[:5]:
    print(f"  0x{a:x} {r}")
p.kill()
