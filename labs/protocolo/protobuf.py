def varint(n):
    out = bytearray()
    while True:
        b = n & 0x7f
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)

def campo(num, wt, datos):
    return varint((num << 3) | wt) + datos

def leer_varint(buf, i):
    n = 0; s = 0
    while True:
        b = buf[i]; i += 1
        n |= (b & 0x7f) << s
        if not b & 0x80:
            return n, i
        s += 7

def decodificar(buf):
    i = 0; out = []
    while i < len(buf):
        tag, i = leer_varint(buf, i)
        num, wt = tag >> 3, tag & 7
        if wt == 0:
            v, i = leer_varint(buf, i)
        elif wt == 2:
            ln, i = leer_varint(buf, i)
            v = buf[i:i+ln]; i += ln
        else:
            raise ValueError(f"wire_type {wt} no soportado")
        out.append((num, wt, v))
    return out
