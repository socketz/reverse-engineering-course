#!/usr/bin/env python3
"""Lee FPakInfo al final del .pak y lista las entradas del indice."""
import hashlib, json, struct, sys

def main(ruta):
    d = open(ruta, "rb").read()
    if len(d) < 44:
        sys.exit("fichero demasiado corto")
    magic, ver, off, size = struct.unpack_from("<Iiqq", d, len(d) - 44)
    if magic != 0x5A6F12E1:
        sys.exit(f"magic incorrecto: 0x{magic:08x}")
    if off + size > len(d) - 44 or off < 0 or size < 0:
        sys.exit("indice fuera de rango")
    idx = d[off:off + size]
    h = d[len(d) - 20:]
    print(f"version={ver} indice_en={off} tam={size} sha1_ok={hashlib.sha1(idx).digest() == h}")
    for ruta_e, meta in json.loads(idx).items():
        if meta["offset"] + meta["size"] > off:
            sys.exit(f"entrada fuera de rango: {ruta_e}")
        print(f"  {ruta_e} offset={meta['offset']} size={meta['size']}")

if __name__ == "__main__":
    main(sys.argv[1])
