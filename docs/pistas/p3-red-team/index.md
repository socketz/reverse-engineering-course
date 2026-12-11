# P3 — Red team y adversary emulation

**Duración:** 74 h · **Requisito:** núcleo completo (00–13 + T0)

Tradecraft de adversario en laboratorio propio. Cada técnica se entrega junto a su detección: formato purple team, no arsenal.

## Bloques

| Bloque | Horas | Entregable |
|---|---|---|
| B2 · LOLBAS y GTFOBins | 12 | Catálogo de 15 binarios abusados + regla de detección |
| B1 · Implants y C2 | 20 | Análisis de un perfil de C2 propio: beacon, jitter, canal |
| B3 · Telemetría | 16 | Detección del beacon anterior con ETW/Sysmon |
| B4 · Evasión y detección | 14 | Informe purple: técnica → evidencia → detección → mitigación |
| B5 · .NET y PowerShell | 12 | Script ofuscado propio + regla |

## Cómo se cursa

Después del núcleo, nunca en paralelo. El orden de la tabla respeta las dependencias: la telemetría antes de la evasión, el heap antes del exploit.

## Ética

Todo se practica en laboratorio propio (VMs, red aislada, cuentas de prueba) y cada técnica ofensiva se entrega con su detección o su parche. Nada de sistemas de terceros.

## Fuentes y licencia

Contenido propio bajo CC BY-NC-SA 4.0. Fuentes externas con su licencia en [Fuentes, licencias y uso ético](../../anexos/fuentes-licencias.md).
