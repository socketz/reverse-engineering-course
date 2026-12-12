"""Ejecución simbólica: el mismo problema como restricciones."""
from z3 import Int, Solver, sat

pin = Int("pin")
s = Solver()
s.add(pin > 1000)
s.add(pin % 7 == 3)
s.add((pin * 7 + 13) % 1000 == 421)

print("restricciones:", len(s.assertions()))
if s.check() == sat:
    m = s.model()
    print("modelo: pin =", m[pin])
else:
    print("insatisfacible")
