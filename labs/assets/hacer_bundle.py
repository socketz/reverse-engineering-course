#!/usr/bin/env python3
"""Genera un contenedor UnityFS de laboratorio (cabecera real, cuerpo simplificado)."""
import struct, sys

def cstr(s):
    return s.encode() + b"\0"

def main(destino):
    datos = b"hola desde el bundle\n" * 4          # 92 bytes, dos bloques de 46
    bloques = [datos[:46], datos[46:]]
    info = struct.pack(">I", len(bloques))
    for b in bloques:
        info += struct.pack(">IIH", len(b), len(b), 0)   # sin compresion
    cab = b"UnityFS\0"
    cab += struct.pack(">I", 6)
    cab += cstr("5.x.x") + cstr("2021.3.0f1")
    cuerpo = b"".join(bloques)
    tam = len(cab) + 8 + len(info) + len(cuerpo)
    cab += struct.pack(">qIII", tam, len(info), len(info), 0)
    with open(destino, "wb") as f:
        f.write(cab + info + cuerpo)
    print(f"escrito {destino}: {tam} bytes, {len(bloques)} bloques")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "bundle.unity3d")
