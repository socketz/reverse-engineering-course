#!/usr/bin/env python3
"""Extrae los bloques sin comprimir de un UnityFS de laboratorio."""
import hashlib, struct, sys

def rdstr(d, o):
    fin = d.index(b"\0", o)
    return d[o:fin].decode("utf-8", "replace"), fin + 1

def main(ruta):
    d = open(ruta, "rb").read()
    if d[:8] != b"UnityFS\0":
        sys.exit("no es UnityFS")
    ver = struct.unpack_from(">I", d, 8)[0]
    uv, o = rdstr(d, 12)
    ur, o = rdstr(d, o)
    tam, cbis, ubis, flags = struct.unpack_from(">qIII", d, o)
    o += 20
    if flags != 0:
        sys.exit(f"flags=0x{flags:x}: compresion no soportada en el laboratorio")
    if o + cbis > len(d):
        sys.exit("blocksInfo fuera de rango")
    info = d[o:o + cbis]
    if len(info) < 4:
        sys.exit("blocksInfo truncado")
    n = struct.unpack_from(">I", info, 0)[0]
    if n > 1024 or 4 + 10 * n > len(info):
        sys.exit(f"numero de bloques invalido: {n}")
    p = 4
    datos = b""
    for i in range(n):
        us, cs, fl = struct.unpack_from(">IIH", info, p)
        p += 10
        if us != cs or fl != 0:
            sys.exit(f"bloque {i} comprimido: no soportado")
        datos += d[o + cbis + len(datos):o + cbis + len(datos) + us]
    print(f"bytes={len(datos)} sha256={hashlib.sha256(datos).hexdigest()[:16]}")
    sys.stdout.write(datos.decode("utf-8", "replace"))

if __name__ == "__main__":
    main(sys.argv[1])
