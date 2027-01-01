#!/usr/bin/env python3
import re, sys

PAT = re.compile(r"^flag\{[a-z0-9_]+\}$")

def valida(f: str) -> bool:
    return bool(PAT.match(f))

if __name__ == "__main__":
    for f in sys.argv[1:]:
        print(f, "->", "valida" if valida(f) else "no valida")
