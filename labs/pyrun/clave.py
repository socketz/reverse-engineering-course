import sys

OBJETIVO = [0x70, 0x29, 0x87, 0x40, 0xb6, 0x5f]

def valida(s: str) -> bool:
    if len(s) != len(OBJETIVO):
        return False
    acc = 0
    for i, ch in enumerate(s):
        acc = (acc * 13 + ord(ch)) & 0xff
        if acc != OBJETIVO[i]:
            return False
    return True

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("uso: clave.py <clave>")
        sys.exit(1)
    print("Correcto" if valida(sys.argv[1]) else "Incorrecto")
