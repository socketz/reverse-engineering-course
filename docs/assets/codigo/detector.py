#!/usr/bin/env python3
"""Aplica reglas a eventos JSONL y emite alertas."""
import json, sys

BLANCA = {
    "/usr/bin/bash", "/usr/local/bin/python3.13", "/usr/sbin/docker-init",
    "/usr/bin/sleep", "/usr/bin/head", "/usr/bin/cat",
}

def reglas(e):
    img = e.get("imagen") or ""
    if "(deleted)" in img:
        yield "R1", "ejecutable borrado"
    if img.startswith("/tmp/") or img.startswith("/dev/shm/"):
        yield "R2", "ejecutable en directorio no ejecutable"
    if e.get("sha256") is None:
        yield "R3", "hash no disponible"
    elif img not in BLANCA:
        yield "R4", "binario fuera de lista blanca"

n = alertas = 0
for linea in open(sys.argv[1]):
    e = json.loads(linea)
    n += 1
    for r, d in reglas(e):
        alertas += 1
        print(f"ALERTA {r} pid={e['pid']} {d}: {e['imagen']}")
print(f"eventos={n} alertas={alertas}")
