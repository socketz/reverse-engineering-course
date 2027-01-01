import struct

def palabra(x: int) -> bytes:
    return struct.pack("<H", x & 0xFFFF)

def leer(hexa: str) -> int:
    return struct.unpack("<H", bytes.fromhex(hexa))[0]

def pila(pushes, retira=1):
    mem = []
    sp = 0x2400
    for p in pushes:
        mem.append(p)
        sp -= 2
    salida = []
    for _ in range(retira):
        salida.append(mem.pop())
        sp += 2
    return salida, sp

if __name__ == "__main__":
    print("0x4400 ->", palabra(0x4400).hex())
    print("5e 4a ->", hex(leer("5e4a")))
    print("0x2400 ->", palabra(0x2400).hex())
    r, sp = pila([0x4400, 0x4A5E])
    print("pila ->", [hex(x) for x in r], hex(sp))
