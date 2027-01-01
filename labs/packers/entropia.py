#!/usr/bin/env python3
"""Entropia de Shannon por seccion ELF (bits por byte)."""
import math, subprocess, sys

def entropia(d):
    if not d: return 0.0
    c = [0]*256
    for b in d: c[b] += 1
    n = len(d)
    return -sum((x/n)*math.log2(x/n) for x in c if x)

ruta = sys.argv[1]
out = subprocess.check_output(["readelf", "-SW", ruta], text=True)
datos = open(ruta, "rb").read()
for l in out.splitlines():
    p = l.split()
    if len(p) > 6 and p[0].startswith("[") and p[1] in (".text", ".rodata", ".data"):
        off = int(p[4], 16); tam = int(p[5], 16)
        print(f"{p[1]:8} off=0x{off:x} size=0x{tam:x} entropia={entropia(datos[off:off+tam]):.2f}")
