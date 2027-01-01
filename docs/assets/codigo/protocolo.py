import struct

MAGIC = b"PR"
VER = 1

def trama(tipo, payload):
    cuerpo = struct.pack("<BBH", VER, tipo, len(payload)) + payload
    return MAGIC + cuerpo + bytes([sum(cuerpo) & 0xff])

def leer(buf):
    if len(buf) < 6 or buf[:2] != MAGIC:
        raise ValueError("cabecera invalida")
    ver, tipo, ln = struct.unpack_from("<BBH", buf, 2)
    fin = 6 + ln
    if len(buf) < fin + 1:
        raise ValueError("trama incompleta")
    payload = buf[6:fin]
    chk = buf[fin]
    if chk != sum(buf[2:fin]) & 0xff:
        raise ValueError("checksum invalido")
    return ver, tipo, payload
