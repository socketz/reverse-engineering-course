"""Enumeración con la condición estricta: hasta dónde llega un for razonable."""
def check(pin):
    if pin <= 1_000_000: return False
    if pin % 7 != 3: return False
    if (pin * 7 + 13) % 1000 != 421: return False
    return True

LIMITE = 10_000_000
for pin in range(LIMITE):
    if check(pin):
        print("encontrado", pin)
        break
else:
    print("no encontrado en", LIMITE, "intentos")
