#!/usr/bin/env python3
"""Simula la validacion de un servidor: rechaza estados imposibles."""
def valida(estado):
    if not (0 <= estado["salud"] <= 100):
        return "RECHAZADO: salud fuera de rango"
    if not (0 <= estado["municion"] <= 30):
        return "RECHAZADO: municion fuera de rango"
    return "ACEPTADO"

for e in ({"salud": 100, "municion": 30},
          {"salud": 999, "municion": 30},
          {"salud": 80, "municion": 999}):
    print(e, "->", valida(e))
