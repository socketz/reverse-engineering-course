"""Semántica de máquina: enteros de 32 bits con resto truncado como en C."""
from z3 import BitVec, Solver, sat, SRem, UGT

pin = BitVec("pin", 32)
s = Solver()
s.add(pin > 1000)                  # comparación con signo
s.add(SRem(pin, 7) == 3)           # resto truncado, como el operador % de C
s.add(SRem(pin * 7 + 13, 1000) == 421)
print("restricciones:", len(s.assertions()))
if s.check() == sat:
    m = s.model()[pin]
    print("modelo: pin =", m)
