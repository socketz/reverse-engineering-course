#!/usr/bin/env python3
"""Genera un .pak de laboratorio con FPakInfo al final e indice JSON."""
import hashlib, json, struct, sys

def main(destino):
    entradas = {
        "Config/DefaultGame.ini": b"[Online]\nServidor=http://localhost:8080\n",
        "Content/Tabla.csv": b"id,nombre,valor\n1,espada,10\n2,escudo,4\n",
    }
    cuerpo = b""
    indice = {}
    for ruta, datos in entradas.items():
        indice[ruta] = {"offset": len(cuerpo), "size": len(datos)}
        cuerpo += datos
    idx = json.dumps(indice, separators=(",", ":")).encode()
    idx_off = len(cuerpo)
    h = hashlib.sha1(idx).digest()
    pie = struct.pack("<Iiqq", 0x5A6F12E1, 8, idx_off, len(idx)) + h
    with open(destino, "wb") as f:
        f.write(cuerpo + idx + pie)
    print(f"escrito {destino}: cuerpo={len(cuerpo)} indice={len(idx)} en {idx_off}")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "juego.pak")
