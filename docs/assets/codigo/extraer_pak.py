#!/usr/bin/env python3
"""Extrae una entrada de un .pak de laboratorio tras validar pie e indice."""
import hashlib, json, struct, sys

def main(ruta, nombre=None):
    d = open(ruta, "rb").read()
    if len(d) < 44:
        sys.exit("fichero demasiado corto para FPakInfo")
    magic, ver, off, size = struct.unpack_from("<Iiqq", d, len(d) - 44)
    if magic != 0x5A6F12E1:
        sys.exit(f"magic incorrecto: 0x{magic:08x}")
    if off < 0 or size < 0 or off + size > len(d) - 44:
        sys.exit("indice fuera de rango")
    idx = d[off:off + size]
    if hashlib.sha1(idx).digest() != d[len(d) - 20:]:
        sys.exit("sha1 del indice no coincide")
    entradas = json.loads(idx)
    for r, meta in entradas.items():
        if meta["offset"] < 0 or meta["size"] < 0 or meta["offset"] + meta["size"] > off:
            sys.exit(f"entrada fuera de rango: {r}")
    if nombre is None:
        for r, meta in entradas.items():
            print(f"{r} offset={meta['offset']} size={meta['size']}")
        return
    if nombre not in entradas:
        sys.exit(f"no existe: {nombre}")
    m = entradas[nombre]
    sys.stdout.write(d[m["offset"]:m["offset"] + m["size"]].decode("utf-8", "replace"))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
