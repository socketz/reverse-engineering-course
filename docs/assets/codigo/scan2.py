#!/usr/bin/env python3
"""Busca 100, envia 'd' y vuelve a buscar 90: interseccion de direcciones."""
import subprocess

def buscar(pid, valor):
    res = set()
    mem = open(f"/proc/{pid}/mem", "rb", buffering=0)
    for m in open(f"/proc/{pid}/maps").read().splitlines():
        if "rw-p" not in m:
            continue
        ini, fin = [int(x, 16) for x in m.split()[0].split("-")]
        if fin - ini > 64 * 1024 * 1024:
            continue
        try:
            mem.seek(ini); datos = mem.read(fin - ini)
        except OSError:
            continue
        for i in range(0, len(datos) - 4, 4):
            if int.from_bytes(datos[i:i+4], "little") == valor:
                res.add(ini + i)
    return res

p = subprocess.Popen(["./objetivo"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
p.stdout.readline(); p.stdout.readline()
a = buscar(p.pid, 100)
print("candidatos con 100:", len(a))
p.stdin.write(b"d"); p.stdin.flush()
p.stdout.readline()
b = buscar(p.pid, 90)
print("candidatos con 90:", len(b))
p.stdin.write(b"d"); p.stdin.flush()
p.stdout.readline()
c = buscar(p.pid, 80)
print("candidatos con 80:", len(c))
inter = sorted(a & b & c)
print("interseccion:", [hex(x) for x in inter])
for m in open(f"/proc/{p.pid}/maps").read().splitlines():
    if "objetivo" in m and "rw-p" in m:
        ini, fin = [int(x, 16) for x in m.split()[0].split("-")]
        print("en objetivo:", [hex(x) for x in inter if ini <= x < fin])
p.kill()
