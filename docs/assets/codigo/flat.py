import struct

def construir(valor):
    # raíz (uoffset) en 0 -> tabla en 12; vtable en 4; objeto 8 B: soffset + int32
    buf = bytearray()
    buf += struct.pack("<I", 12)                       # offset a la tabla raíz
    buf += struct.pack("<HHHH", 8, 8, 4, 0)            # vtable: 8 B, objeto 8 B, campo0 en +4
    buf += struct.pack("<i", 8)                        # soffset: 12 - 4 = 8
    buf += struct.pack("<i", valor)                    # campo 0
    return bytes(buf)

def leer(buf):
    tabla = struct.unpack_from("<I", buf, 0)[0]
    vt = tabla - struct.unpack_from("<i", buf, tabla)[0]
    vsize, osize = struct.unpack_from("<HH", buf, vt)
    off = struct.unpack_from("<H", buf, vt + 4)[0]
    return {"tabla": tabla, "vtable": vt, "vtable_size": vsize,
            "objeto_size": osize, "campo0": struct.unpack_from("<i", buf, tabla + off)[0]}
