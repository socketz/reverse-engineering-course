# P4 — Plataformas

**Duración:** 64 h · **Requisito:** núcleo completo (00–13 + T0)

Firmware, Windows profundo, motores y Apple. Todo opt-in: nada bloquea el avance y cada bloque tiene ruta sin hardware específico salvo el de Apple.

## Bloques

| Bloque | Horas | Entregable |
|---|---|---|
| C2 · Firmware e IoT | 18 | Firmware OpenWrt extraído con binwalk y binario MIPS analizado |
| C3 · Windows internals profundo | 16 | Estructuras y callbacks con símbolos públicos |
| C1-bis · Motores y assets | 16 | Parser de `.pak` y `AssetBundle` + fuzzing |
| C4 · macOS/iOS (opt-in) | 14 | Mach-O y codesign; requiere Mac y cuenta de desarrollador |

## Cómo se cursa

Después del núcleo, nunca en paralelo. El orden de la tabla respeta las dependencias: la telemetría antes de la evasión, el heap antes del exploit.

## Ética

Todo se practica en laboratorio propio (VMs, red aislada, cuentas de prueba) y cada técnica ofensiva se entrega con su detección o su parche. Nada de sistemas de terceros.

## Fuentes y licencia

Contenido propio bajo CC BY-NC-SA 4.0. Fuentes externas con su licencia en [Fuentes, licencias y uso ético](../../anexos/fuentes-licencias.md).
