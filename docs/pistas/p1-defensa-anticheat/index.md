# P1 — Defensa y anti-cheat

**Duración:** 74 h · **Requisito:** núcleo completo (00–13 + T0)

Telemetría, evasión y su detección, ML aplicado y Windows internals profundo. Es la pista que más se parece al trabajo diario en integridad de producto.

## Bloques

| Bloque | Horas | Entregable |
|---|---|---|
| B3 · Telemetría y EDR internals | 16 | Pipeline ETW→Sigma con 3 reglas que detecten tu propio detector del módulo 10 |
| B4 · Evasión: conceptos y detección | 14 | Matriz de 8 técnicas con detección y coste de falsos positivos, sin implementarlas |
| D3 · ML aplicado a seguridad | 16 | Clasificador de telemetría sintética + análisis de sesgos |
| C3 · Windows internals profundo | 16 | Ficha de 6 estructuras del kernel y su uso en un AC real |
| T1 + T3 | 12 | Reglas YARA/Sigma e informe defendido |

## Cómo se cursa

Después del núcleo, nunca en paralelo. El orden de la tabla respeta las dependencias: la telemetría antes de la evasión, el heap antes del exploit.

## Ética

Todo se practica en laboratorio propio (VMs, red aislada, cuentas de prueba) y cada técnica ofensiva se entrega con su detección o su parche. Nada de sistemas de terceros.

## Fuentes y licencia

Contenido propio bajo CC BY-NC-SA 4.0. Fuentes externas con su licencia en [Fuentes, licencias y uso ético](../../anexos/fuentes-licencias.md).
