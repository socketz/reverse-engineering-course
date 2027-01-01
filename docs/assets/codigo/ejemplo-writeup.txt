# Writeup: crackme3 (acumulador de 8 bits)

## Objetivo

Encontrar la clave de `crackme3`, un binario ELF x86-64 que valida una cadena por
argumento y responde `Correcto: bienvenido` o `Incorrecto`.

## Entorno

- GCC 14.2.0, binutils, GDB 16.3, Python 3.13.
- Binario compilado con `-O0 -g -no-pie -fno-pie -Wall` desde `labs/crackme/crackme3.c`.
- Sin PIE (`EXEC`), sin canario, NX activo.

## Resumen

La clave es `algoritmo`. `valida` comprueba que la cadena mide 9 caracteres y después
recorre un acumulador de 8 bits:

    acc = (acc * 7 + s[i]) & 0xff

La tabla de valores esperados está en `.rodata` en `0x402008`:
`61 13 ec e3 a7 fa 4a 73 94`. La fórmula se invierte paso a paso:

    s[i] = (objetivo[i] - 7 * acc) & 0xff

## Evidencia

| Dirección | Hallazgo | Evidencia |
|---|---|---|
| `0x401162` | `cmp [rbp-0x18], 0x9` | `objdump` de `valida` |
| `0x401184` | `shl eax,3` + `sub` = `*7` | `objdump` de `valida` |
| `0x40119b` | `mov [rbp-1], al` (acumulador) | `objdump` de `valida` |
| `0x4011a2` | `add rax, 0x402008` (tabla) | `objdump` de `valida` |
| `0x402008` | `61 13 ec e3 a7 fa 4a 73 94` | `objdump -s -j .rodata` |
| `0x401217` | `je` que decide incorrecto | `objdump` de `main` |

## Pasos

1. `strings -n 4 crackme3` — solo aparecen los mensajes; la clave no está en texto.
2. `objdump -d -M intel crackme3 | sed -n '/<valida>:/,/ret/p'` — se ve la longitud 9,
   el bucle con `*7`, el acumulador en `[rbp-1]` y la comparación con la tabla.
3. `objdump -s -j .rodata crackme3` — bytes de la tabla en `0x402008`.
4. Invertir con un script:

       o = [0x61,0x13,0xec,0xe3,0xa7,0xfa,0x4a,0x73,0x94]
       acc = 0; r = []
       for t in o:
           r.append((t - 7 * acc) & 0xff)
           acc = t
       print(bytes(r).decode())

5. `./crackme3 algoritmo` — `Correcto: bienvenido`.

## Mitigación

- `strcmp` contra un valor derivado no evita el reto: la tabla y la fórmula están en el binario.
- Compilar con `-fPIE -pie -fstack-protector-strong -Wl,-z,now -D_FORTIFY_SOURCE=2` encarece
  el análisis y un parche trivial, pero no impide invertir una fórmula reversible.
- Para un secreto real: no comparar en el cliente, usar un protocolo con el servidor y un
  hash lento con sal.

## Conclusión

El reto se resuelve leyendo el bucle y despejando la fórmula. El parche en `0x401217`
(trasladado al offset `0x1217`) demuestra que se ha entendido la decisión: `74 11` → `90 90`.
