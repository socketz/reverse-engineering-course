#!/usr/bin/env python3
"""Detector por hash: lista blanca de sha256, no de nombres."""
import json, sys

HASHES = {
    "9e10feb0a974f1804e4a9d6a5f45334b217b083763e8c0e9658d5570a4689f44",
    "223fe8564b60636bc738b6178d3ba9a50ef7d791266b0efae6363bb716e4c47f",
    "88ec9342403c9259d17bd68177ecb460753075937f3f56c98073dadf48d0e80d",
    "d75b123e441ed3bd503eb3dc45b716c861fcbf5c2228ac302a50bc45f6346f6b",
    "0637e6d47579929cb72efa46f361861b319d62c62fe8a9d10731fd7655eb5936",
}
n = alertas = 0
for linea in open(sys.argv[1]):
    e = json.loads(linea)
    n += 1
    if e.get("sha256") not in HASHES:
        alertas += 1
        print(f"ALERTA hash desconocido pid={e['pid']}: {e['imagen']}")
print(f"eventos={n} alertas={alertas}")
