#!/usr/bin/env python3
"""Genera un global-metadata.dat de laboratorio (magic real, cuerpo simplificado)."""
import struct, sys

def main(destino):
    nombres = ["Suma", "MainActivity", "sumaNativo", "valida", "calcularDano"]
    tabla = b""
    for n in nombres:
        b = n.encode()
        tabla += struct.pack("<I", len(b)) + b
    cab = struct.pack("<IIII", 0xFAB11BAF, 24, len(nombres), 16)
    with open(destino, "wb") as f:
        f.write(cab + tabla)
    print(f"escrito {destino}: {16 + len(tabla)} bytes, {len(nombres)} cadenas")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "global-metadata.dat")
