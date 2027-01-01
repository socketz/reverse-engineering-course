import random

CORTO = 0.02   # segundos que representa un 0
LARGO = 0.08   # segundos que representa un 1
UMBRAL = 0.05  # el receptor decide con este corte

def bits_de(texto):
    return "".join(f"{b:08b}" for b in texto.encode())

def texto_de(bits):
    return bytes(int(bits[i:i+8], 2) for i in range(0, len(bits), 8)).decode()

def emisor(bits, jitter=0.0, semilla=1):
    """Devuelve los instantes en que se envía cada trama."""
    rnd = random.Random(semilla)
    t = 0.0
    tiempos = []
    for b in bits:
        tiempos.append(t)
        t += (LARGO if b == "1" else CORTO) + rnd.uniform(-jitter, jitter)
    tiempos.append(t)
    return tiempos

def receptor(tiempos):
    bits = []
    for a, b in zip(tiempos, tiempos[1:]):
        bits.append("1" if b - a > UMBRAL else "0")
    return "".join(bits)

def histograma(tiempos, ancho=0.02):
    cuentas = {}
    for a, b in zip(tiempos, tiempos[1:]):
        cubo = round((b - a) / ancho) * ancho
        cuentas[round(cubo, 2)] = cuentas.get(round(cubo, 2), 0) + 1
    return dict(sorted(cuentas.items()))
