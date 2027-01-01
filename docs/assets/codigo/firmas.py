#!/usr/bin/env python3
"""Busca constantes criptograficas conocidas en un binario."""
import sys

FIRMAS = [
    ("AES S-box",      bytes.fromhex("637c777bf26b6fc5")),
    ("AES Rcon",       bytes.fromhex("01020408102040801b36")),
    ("SHA-256 K[0]",   bytes.fromhex("6a09e667")[::-1]),
    ("SHA-1 IV",       bytes.fromhex("67452301")[::-1]),
    ("MD5 IV",         bytes.fromhex("67452301")[::-1]),
]

d = open(sys.argv[1], "rb").read()
for nombre, pat in FIRMAS:
    offs = []
    i = d.find(pat)
    while i >= 0 and len(offs) < 3:
        offs.append(hex(i))
        i = d.find(pat, i + 1)
    print(f"{nombre:14} {' '.join(offs) if offs else '-'}")
