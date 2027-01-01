#!/usr/bin/env python3
"""XOR con clave repetida: cifra o descifra (la operacion es la misma)."""
import sys

clave = b"REV"
datos = open(sys.argv[1], "rb").read()
salida = bytes(b ^ clave[i % len(clave)] for i, b in enumerate(datos))
if len(sys.argv) > 2:
    open(sys.argv[2], "wb").write(salida)
else:
    sys.stdout.buffer.write(salida)
