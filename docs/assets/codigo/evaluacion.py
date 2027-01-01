#!/usr/bin/env python3
"""Evalua las reglas sobre un conjunto etiquetado: cobertura y falsos positivos."""
import json, os

BLANCA = {"/usr/bin/bash", "/usr/local/bin/python3.13", "/usr/sbin/docker-init",
          "/usr/bin/sleep", "/usr/bin/head", "/usr/bin/cat"}
HASHES = {
    "9e10feb0a974f1804e4a9d6a5f45334b217b083763e8c0e9658d5570a4689f44",
    "223fe8564b60636bc738b6178d3ba9a50ef7d791266b0efae6363bb716e4c47f",
    "88ec9342403c9259d17bd68177ecb460753075937f3f56c98073dadf48d0e80d",
    "d75b123e441ed3bd503eb3dc45b716c861fcbf5c2228ac302a50bc45f6346f6b",
}

def reglas(e):
    img = e.get("imagen") or ""
    if "(deleted)" in img: return "R1"
    if img.startswith("/tmp/") or img.startswith("/dev/shm/"): return "R2"
    if e.get("sha256") is None: return "R3"
    if img not in BLANCA: return "R4"
    if e.get("sha256") not in HASHES: return "R5"
    return None

casos = [
    ({"imagen": "/usr/bin/bash", "sha256": HASHES and "223fe8564b60636bc738b6178d3ba9a50ef7d791266b0efae6363bb716e4c47f"}, False),
    ({"imagen": "/usr/local/bin/python3.13", "sha256": "88ec9342403c9259d17bd68177ecb460753075937f3f56c98073dadf48d0e80d"}, False),
    ({"imagen": "/workspace/tmp/bash", "sha256": "223fe8564b60636bc738b6178d3ba9a50ef7d791266b0efae6363bb716e4c47f"}, True),
    ({"imagen": "/workspace/tmp/x (deleted)", "sha256": None}, True),
    ({"imagen": "/memfd:oculto (deleted)", "sha256": None}, True),
    ({"imagen": "/tmp/evil", "sha256": "00"}, True),
    ({"imagen": "/usr/bin/head", "sha256": "d75b123e441ed3bd503eb3dc45b716c861fcbf5c2228ac302a50bc45f6346f6b"}, False),
]

tp = fp = fn = tn = 0
for e, malo in casos:
    r = reglas(e)
    if r and malo: tp += 1
    elif r and not malo: fp += 1
    elif not r and malo: fn += 1
    else: tn += 1
    print(f"{'MALO' if malo else 'OK  '} {e['imagen']:34} -> {r or '-'}")
print(f"tp={tp} fp={fp} fn={fn} tn={tn}")
print(f"cobertura={tp/(tp+fn):.2f} falsos_positivos={fp/(fp+tn):.2f}")
