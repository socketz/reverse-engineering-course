"""Añadir una condición contradictoria: el solver demuestra que no hay solución."""
from z3 import Int, Solver, sat

pin = Int("pin")
s = Solver()
s.add(pin % 7 == 3)
s.add((pin * 7 + 13) % 1000 == 421)
s.add(pin == 5345)
print("resultado:", s.check())
