"""Enumeración: prueba todos los PIN hasta encontrar el que pasa."""
def check(pin):
    if pin <= 1000: return False
    if pin % 7 != 3: return False
    if (pin * 7 + 13) % 1000 != 421: return False
    return True

intentos = 0
for pin in range(100000):
    intentos += 1
    if check(pin):
        print("encontrado", pin, "tras", intentos, "intentos")
        break
