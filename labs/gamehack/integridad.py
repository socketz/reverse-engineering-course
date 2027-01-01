#!/usr/bin/env python3
"""Compara el sha256 de la seccion .text con el valor esperado."""
import hashlib, re, subprocess, sys

def seccion_texto(ruta):
    out = subprocess.check_output(["readelf", "-SW", ruta], text=True)
    for l in out.splitlines():
        if " .text " in l:
            p = l.split()
            i = p.index(".text")
            return int(p[i + 3], 16), int(p[i + 4], 16)
    sys.exit("no hay .text")

ruta = sys.argv[1]
esperado = sys.argv[2]
off, tam = seccion_texto(ruta)
h = hashlib.sha256(open(ruta, "rb").read()[off:off + tam]).hexdigest()
print(f".text offset=0x{off:x} size=0x{tam:x}")
print(f"sha256={h}")
print("OK" if h == esperado else "ALTERADO")
