# Capítulo 8 — Instrucciones de inmediato y movimiento en ARM

> **Adaptación al castellano.** Original: «RP2350 ARM Assembler Course — Chapter 8: ARM Immediate and Move Instructions», de mytechnotalent, publicado en https://github.com/mytechnotalent/RP2350-ARM-ASM-Tutorial/blob/main/CHAPTER-08.md bajo licencia **Apache License 2.0** (https://www.apache.org/licenses/LICENSE-2.0).
> Traducción y adaptación: curso de Reverse Engineering, 2026. Cambios: traducción al castellano, conversión de tablas y diagramas al formato Markdown de este sitio; el código y los nombres de registros se conservan literales.
> Esta adaptación se distribuye bajo **CC BY-NC-SA 4.0**.

## Introducción

Antes de que un procesador pueda operar con un dato, tiene que meterlo en un registro. En una máquina RISC, mover constantes a registros es una de las operaciones más frecuentes. Este capítulo explica cómo carga valores inmediatos el Cortex-M33, las restricciones que impone la codificación y el papel de la pseudoinstrucción `ldr Rd, =value`, de la que depende buena parte del firmware de parpadeo.

## La instrucción `mov`

`mov` copia un valor al registro destino:

```asm
  mov   r0, #16                                  // r0 = 16 (número de GPIO)
```

Thumb-2 codifica el inmediato dentro de la propia palabra de instrucción. El rango disponible depende de la codificación:

| Codificación | Rango | Notas |
|---|---|---|
| `mov` de 16 bits | 0–255 | Solo registros bajos, r0–r7 |
| `mov` de 32 bits | Inmediato modificado | Valor de 8 bits rotado dentro de la palabra de 32 |
| `movw` de 32 bits | 0–65535 | Inmediato completo de 16 bits |
| `movt` | 0–65535 en la mitad alta | Se combina con `movw` para valores de 32 bits |

La codificación de «inmediato modificado» puede representar valores como `0xFF`, `0xFF00` o `0xFF000000`, pero no constantes arbitrarias de 32 bits.

## La pseudoinstrucción `ldr Rd, =value`

Cuando una constante no cabe en ninguna codificación de `mov`, el ensamblador ofrece una pseudoinstrucción:

```asm
  ldr   r0, =PADS_BANK0_GPIO16_OFFSET            // r0 = 0x44
  ldr   r1, =IO_BANK0_GPIO16_CTRL_OFFSET          // r1 = 0x84
```

El ensamblador lo resuelve colocando la constante de 32 bits en un **literal pool** —una zona de datos cercana al código— y generando un `ldr` relativo al PC:

```
Antes del ensamblado:
  ldr   r0, =0x40038000                           // pseudoinstrucción

Después del ensamblado:
  ldr   r0, [pc, #offset]                         // instrucción real
  ...
  .word 0x40038000                                 // entrada del literal pool
```

Esto es crítico en el firmware, porque direcciones base de periféricos como `0x40028000` (`IO_BANK0_BASE`) y `0x40038000` (`PADS_BANK0_BASE`) son valores de 32 bits que no caben en ninguna codificación de inmediato.

## Ubicación del literal pool

El literal pool tiene que estar a menos de ±4095 bytes de la instrucción `ldr` (para la codificación Thumb-2 de 32 bits). El ensamblador suele colocarlo después del siguiente salto incondicional o al final de la sección:

```
+-----------------+
| ldr r0, [pc, #] | -----+
| ldr r1, [pc, #] | ---+ |
| ...             |    | |
| b  .Loop        |    | |
+-----------------+    | |
| .word 0x40038000| <--|-+  (literal pool)
| .word 0x40028000| <--+
+-----------------+
```

## Uso de inmediatos en el firmware

En el driver de parpadeo, las constantes llegan a los registros de varias formas:

1. **`ldr Rd, =constante`** para direcciones de periféricos, presente en todos los archivos fuente:

```asm
  ldr   r0, =XOSC_BASE                           // r0 = 0x40048000
  ldr   r1, =RESETS_BASE                          // r1 = 0x40020000
```

2. **Operandos inmediatos** para manipulación de bits, habituales en `gpio.s`:

```asm
  bic   r5, r5, #(1<<7)                          // limpia el bit OD 7
  orr   r5, r5, #(1<<6)                          // activa el bit IE 6
```

Aquí `(1<<7)` = 0x80 y `(1<<6)` = 0x40, y ambos caben en la codificación de inmediato modificado.

3. **Inmediatos pequeños en `mov`**, usados en `delay.s`:

```asm
  mov   r4, #3600                                // iteraciones por milisegundo
```

El valor 3600 (0xE10) cabe en una codificación `movw` de 16 bits.

4. **`ldr` de constantes completas de 32 bits** para valores de registros de control:

```asm
  ldr   r1, =0x00FAB000                          // valor de XOSC_CTRL
  orr   r1, r1, #0xAA0                           // forma 0x00FABAA0
```

## ¿Por qué no usar siempre `mov`?

La mayoría de las direcciones de periféricos son valores de 32 bits en rangos `0x4xxx_xxxx` o `0x2xxx_xxxx`. No se pueden representar con ninguna constante de inmediato modificado de Thumb-2, así que `ldr Rd, =value` es obligatorio. El ensamblador gestiona el literal pool de forma transparente: el código queda limpio y el binario contiene la indirección necesaria.

## Resumen

- `mov` carga inmediatos pequeños directamente en registros, con los límites que impone la codificación.
- `ldr Rd, =value` es una pseudoinstrucción que usa un literal pool para constantes arbitrarias de 32 bits.
- El firmware depende intensamente de `ldr Rd, =value` para direcciones base de periféricos.
- Los operandos inmediatos en `bic`/`orr`/`tst` usan la codificación de inmediato modificado para operaciones de un solo bit y máscaras pequeñas.

## Por qué este capítulo está en el curso

El módulo 03 enseña AArch64, y este capítulo es A32/Thumb-2 (Cortex-M). Sirve para dos cosas concretas:

1. **Ver el mismo problema en otra ISA**: cómo meter una constante de 32 bits en instrucciones de 16 o 32 bits. En x86-64 la respuesta es `mov rax, imm64`; en AArch64, `movz`/`movk`; en Thumb-2, `movw`/`movt` o un literal pool.
2. **Reconocer un patrón de decompilado**: cuando Ghidra muestra `ldr r0, [pc, #0x24]` seguido de una palabra de datos, no es una variable: es una constante cargada desde el literal pool. Confundirlo descoloca el análisis entero.
