import os
import sys

def visibles_de_proc(ruta="/proc/modules"):
    salida = {}
    with open(ruta, encoding="utf-8", errors="replace") as f:
        for linea in f:
            campos = linea.split()
            if len(campos) < 5:
                continue
            salida[campos[0]] = {
                "tamano": int(campos[1]),
                "refs": campos[2],
                "deps": campos[3],
                "estado": campos[4],
                "dir": campos[5] if len(campos) > 5 else None,
            }
    return salida

def visibles_de_sys(base="/sys/module"):
    salida = set()
    for nombre in os.listdir(base):
        if os.path.isdir(os.path.join(base, nombre, "sections")):
            salida.add(nombre)
    return salida

def comparar(proc, sysv):
    ocultos = sorted(sysv - set(proc))
    fantasma = sorted(set(proc) - sysv)
    return ocultos, fantasma

if __name__ == "__main__":
    proc = visibles_de_proc(sys.argv[1] if len(sys.argv) > 1 else "/proc/modules")
    sysv = visibles_de_sys()
    ocultos, fantasma = comparar(proc, sysv)
    print("en /proc/modules:", len(proc), "en /sys/module/*/sections:", len(sysv))
    print("ocultos:", len(ocultos), ocultos[:5])
    print("sin directorio:", len(fantasma), fantasma[:5])
