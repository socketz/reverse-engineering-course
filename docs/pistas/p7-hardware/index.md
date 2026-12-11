# P7 — Hardware y firmware (opt-in)

**Duración:** 94 h con práctica física · ~56 h en modo solo-teoría · **Requisito:** núcleo completo

La teoría nunca depende del bolsillo: cada bloque tiene **ruta 0 €** con emulación y **ruta física** con material barato o de segunda mano. Quien no compre nada aprende los mismos conceptos y ejecuta los mismos laboratorios en QEMU.

## Bloques

| Bloque | Horas | Ruta 0 € | Entregable |
|---|---|---|---|
| H1 · Protocolos y depuración física (UART/SPI/I2C/SWD) | 14 | capturas y `sigrok` | Mapa de pines + transacción decodificada |
| H2 · Firmware y cadena de arranque | 16 | OVMF en QEMU | Mapa de flash y análisis del binario |
| H3 · TEE y TrustZone | 14 | OP-TEE en QEMU | Trusted Application propia y su versión corregida |
| H4 · Virtualización e hypervisors | 16 | KVM (única vía) | Hypervisor mínimo + traza de VM exits |
| H5 · Canales laterales y fault injection | 14 | ataque de temporización | Curva de tiempos, tasa de acierto y mitigación |
| H6 · Radio y buses de campo | 12 | `vcan` + python-can | Mapa de tramas CAN propio |
| H7 · Consolas y DRM (solo teoría) | 8 | — | Análisis de un caso público |

## Kit por niveles

- **K0 (0 €)**: PC con virtualización. Cubre H2, H3, H4, parte de H5 y H6, y H7.
- **K1 (10–20 €)**: Raspberry Pi Pico. Añade H1 real y el primer glitch.
- **K2 (40–70 €)**: CH341A, Bus Pirate clon, analizador lógico, multímetro. Lectura de flash SPI.
- **K3 (120–180 €)**: RTL-SDR, CAN, placa IoT y Raspberry Pi de segunda mano.
- **K4 (+50 €)**: ChipWhisperer-Nano para análisis de potencia.

Detalle, avisos de seguridad y precios orientativos en [Detalle y kit](detalle.md).

## Ética

Solo dispositivos propios o con autorización escrita. Nada de circunvención de DRM o consolas, ni fault injection sobre hardware de terceros.

## Licencia

Contenido propio bajo CC BY-NC-SA 4.0. Fuentes en [Fuentes, licencias y uso ético](../../anexos/fuentes-licencias.md).
