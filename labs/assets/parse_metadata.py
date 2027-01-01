#!/usr/bin/env python3
"""Lee la cabecera de un global-metadata.dat de laboratorio y lista sus cadenas."""
import struct, sys

def main(ruta):
    d = open(ruta, "rb").read()
    if len(d) < 16:
        sys.exit("fichero demasiado corto")
    magic, ver, n, off = struct.unpack_from("<IIII", d, 0)
    if magic != 0xFAB11BAF:
        sys.exit(f"magic incorrecto: 0x{magic:08x}")
    if off < 16 or off > len(d):
        sys.exit("tabla de cadenas fuera de rango")
    print(f"magic=0x{magic:08x} version={ver} cadenas={n} tabla_en={off}")
    p = off
    for i in range(n):
        if p + 4 > len(d):
            sys.exit(f"cadena {i} truncada")
        ln = struct.unpack_from("<I", d, p)[0]
        p += 4
        if ln > 256 or p + ln > len(d):
            sys.exit(f"longitud invalida en cadena {i}: {ln}")
        print(f"  {i}: {d[p:p+ln].decode('utf-8', 'replace')}")
        p += ln

if __name__ == "__main__":
    main(sys.argv[1])
