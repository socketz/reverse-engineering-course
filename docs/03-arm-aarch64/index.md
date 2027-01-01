# 03 — Arquitectura ARM/AArch64 básica

**Nivel:** principiante · **Duración:** 16 h · **Prerrequisitos:** 02

ARM está en el bolsillo de todo el mundo y en la mitad de los dispositivos que se analizan hoy: móviles, consolas, routers, coches, cámaras. AArch64 (ARM de 64 bits) es una ISA más limpia que x86 y, precisamente por eso, engaña: parece fácil hasta que aparece un delay slot de MIPS, un Thumb mal alineado o un `ldp` que no esperabas.

## Objetivos

1. Nombrar los registros AArch64 y explicar `xzr`, `sp`, `pc` y `PSTATE`.
2. Leer instrucciones de carga/almacenamiento y distinguirlas de las aritméticas.
3. Reconstruir un prólogo y un epílogo AArch64.
4. Explicar AAPCS64 y localizar argumentos y retorno.
5. Distinguir A32, Thumb y A64, y saber por qué no se analizan igual.
6. Situar ARM en su contexto real: Android, IoT, embebido.

## 1. Registros

- **`x0`–`x30`**: 64 bits. Su vista de 32 bits es `w0`–`w30`.
- **`x31`** no existe como registro direccionable: en contexto de pila es **`sp`**; en cualquier otro, **`xzr`**/`wzr` (el registro cero: leer da 0, escribir se descarta).
- **`x29`**: frame pointer. **`x30`**: link register (dirección de retorno de `bl`).
- **`pc`**: contador de programa. Existe, pero no se escribe directamente.
- **`PSTATE`**: flags NZCV (Negative, Zero, Carry, oVerflow), más bits de modo y excepciones.

| Concepto | x86-64 | AArch64 |
|---|---|---|
| Argumentos | `rdi,rsi,rdx,rcx,r8,r9` | `x0`–`x7` |
| Retorno | `rax` | `x0` |
| Pila | `rsp` | `sp` |
| Marco | `rbp` | `x29` |
| Retorno de llamada | en la pila | en `x30` (o en la pila si hay llamadas anidadas) |
| Cero | — | `xzr` |

## 2. ISA fija y load/store

Todas las instrucciones A64 miden **4 bytes** y están alineadas a 4. No hay longitudes variables como en x86, lo que simplifica el desensamblado… y hace que un offset equivocado produzca basura perfectamente alineada.

La aritmética **no accede a memoria**. Solo `ldr`/`str` y sus variantes lo hacen:

```asm
ldr   x0, [x1]              ; x0 = *(u64*)x1
ldr   w0, [x1, #4]          ; w0 = *(u32*)(x1+4)
str   x2, [x3, x4, lsl #3]  ; *(u64*)(x3 + x4*8) = x2
ldp   x29, x30, [sp], #16   ; carga dos registros y sube sp
stp   x29, x30, [sp, #-16]! ; reserva 16 y guarda dos registros
```

El `!` es **pre-indexado**: actualiza la base antes/durante el acceso. `[sp], #16` es **post-indexado**: accede y luego ajusta. Es el equivalente al `push`/`pop` de x86, pero explícito.

## 3. Instrucciones núcleo

```
mov movz movk mvn
add sub mul madd sdiv udiv neg
and orr eor bic lsl lsr asr ror
cmp cmn tst
b bl br blr ret cbz cbnz tbz tbnz
ldr str ldp stp ldrb strb ldrh strh
adr adrp
csel cset ccmp
```

- **`movz`/`movk`**: cargan 16 bits y luego insertan mitades. Una constante de 32 bits suele ser `movz w0, #0x1234` + `movk w0, #0x5678, lsl #16`.
- **`adrp` + `add`**: la forma de obtener la dirección de una global en código PIC (equivalente a `lea rip-relativo`).
- **`cbz`/`cbnz`**: comparar con cero y saltar en una sola instrucción.
- **`csel`**: selección condicional sin salto (evita predicción de saltos).

## 4. Prólogo y epílogo

```asm
func:
    stp  x29, x30, [sp, #-32]!   ; reserva 32, guarda FP y LR
    mov  x29, sp                 ; nuevo marco
    str  w0, [x29, #16]          ; guarda el argumento
    ...
    ldp  x29, x30, [sp], #32     ; restaura y libera
    ret
```

Diferencias con x86:

- El retorno **no está en la pila** por defecto: está en `x30`. Si la función llama a otra, tiene que guardar `x30` (normalmente con el `stp` del prólogo).
- `sp` debe estar alineado a **16 bytes** en cualquier llamada.
- No hay `push`/`pop`: se usan `stp`/`ldp` con pre/post-indexado.

## 5. AAPCS64

- Argumentos enteros y punteros: `x0`–`x7`; el 9.º en adelante, en la pila.
- Flotantes: `v0`–`v7`.
- Retorno: `x0` (o `x0`/`x1` para estructuras de 16 bytes).
- Preservados por el llamado: `x19`–`x28`, `x29`, `sp`.
- No preservados: `x0`–`x18`, `x30`.
- Pila alineada a 16 y **sin red zone**.

## 6. A32, Thumb y A64

| | A32 (ARMv7) | Thumb-2 | A64 (ARMv8+) |
|---|---|---|---|
| Tamaño de instrucción | 4 bytes | 2 o 4 mezcladas | 4 bytes |
| Registros | `r0`–`r15` | igual | `x0`–`x30` |
| Retorno | `lr` (`r14`) | `lr` | `x30` |
| Estado | CPSR | CPSR | PSTATE |
| Bits de instrucción | 32 | 16/32 | 32 |

En binarios de Android antiguos o de IoT conviven A32 y Thumb. **Si empiezas a desensamblar en el offset equivocado, Thumb produce instrucciones válidas pero sin sentido.** Señal de alarma: saltos a direcciones impares (el bit 0 indica modo Thumb).

## 7. Contexto real

- **Android**: APK con `classes.dex` (Java/Kotlin) y `lib/<abi>/*.so` (nativo). Un juego suele traer `arm64-v8a` y `armeabi-v7a`. Se profundiza en el módulo 08.1.
- **IoT y routers**: MIPS y ARM32; firmware extraído con `binwalk` (módulo 13 y pista P7).
- **Consolas y móvil**: ARM64 con extensiones propias; solo se estudian a nivel conceptual y legal.
- **Servidores**: ARM64 en cloud (Graviton, Ampere): cada vez más común en backend de juego.

## Laboratorio guiado

**Preparación (VM-A):**

```bash
sudo apt install -y gcc-aarch64-linux-gnu qemu-user gdb-multiarch
mkdir -p lab/03 && cd lab/03
```

**1. Compilar y comparar**

```bash
cat > f.c <<'EOF'
long suma(long a, long b){ return a+b; }
int cond(int a,int b){ return a>b ? a-b : b-a; }
long cinco(long a,long b,long c,long d,long e){ return a+b+c+d+e; }
EOF
aarch64-linux-gnu-gcc -O0 -S f.c -o f_arm.s
aarch64-linux-gnu-gcc -O2 -S f.c -o f_arm_O2.s
diff -u f_arm.s f_arm_O2.s | head -60
```

**2. Desensamblar**

```bash
aarch64-linux-gnu-gcc -O0 -c f.c -o f.o
aarch64-linux-gnu-objdump -d f.o | sed -n '/<suma>:/,/^$/p'
```

Localiza `stp`, `ldp`, `add` y `ret`. Observa que `suma` en `-O2` es solo `add x0, x0, x1; ret`.

**3. Ejecutar en x86 con qemu**

```bash
cat > m.c <<'EOF'
#include <stdio.h>
long suma(long a, long b){ return a+b; }
int main(void){ printf("%ld\n", suma(2,3)); return 0; }
EOF
aarch64-linux-gnu-gcc -O0 -static m.c -o m_arm
qemu-aarch64 ./m_arm          # imprime 5
```

**4. Depurar con gdb-multiarch**

```bash
qemu-aarch64 -g 1234 ./m_arm &
gdb-multiarch ./m_arm -ex "target remote :1234" -ex "b suma" -ex c \
  -ex "info registers x0 x1 x29 x30 sp" -ex "x/4gx \$sp" -ex quit
```

Dibuja el marco: `x29` apunta al marco, `x30` guarda el retorno.

**5. A32/Thumb (opcional pero recomendado)**

```bash
sudo apt install -y gcc-arm-linux-gnueabihf
arm-linux-gnueabihf-gcc -mthumb -O0 -S f.c -o f_thumb.s
```

Busca `push {r7, lr}` y `pop {r7, pc}`: el retorno se hace cargando `pc`.

**6. Traducción disponible**

Lee [ARM: inmediatos y movimiento](../traducciones/rp2350-arm/cap-08.md), traducción del capítulo 8 del curso RP2350 (Apache-2.0). Explica el literal pool y por qué `ldr r0, =0x40038000` no es un `mov`.

## Ejercicios

1. ¿Qué hace `stp x29, x30, [sp, #-16]!`?
2. Traduce a C: `ldr w0,[x1]; add w0,w0,#1; str w0,[x1]`.
3. ¿Por qué no hay `push`/`pop` en A64?
4. ¿Dónde está el 5.º argumento entero?
5. ¿Qué implica que un `.so` sea `armeabi-v7a`?
6. ¿Por qué un salto a dirección impar es sospechoso?

### Soluciones

1. Reserva 16 bytes en la pila, guarda frame pointer y link register, y actualiza `sp` (pre-indexado con `!`).
2. `(*x1) = (*x1) + 1;` sobre un `int`.
3. La ISA usa load/store con pre/post-incremento; `push` es azúcar de A32.
4. `x4`.
5. Es A32/Thumb (32 bits), con otra ABI y otros registros; no se analiza como A64.
6. Porque el bit 0 de la dirección indica modo Thumb en A32; el desensamblado cambia por completo.

## Autoevaluación

1. **¿Qué es `xzr`?** → Registro cero: leer da 0, escribir se descarta.
2. **¿Cuántos bytes mide una instrucción A64?** → Siempre 4.
3. **¿Qué registro guarda el retorno de `bl`?** → `x30`.
4. **¿La aritmética accede a memoria?** → No; solo `ldr`/`str`.
5. **¿Qué alineación exige `sp`?** → 16 bytes.
6. **¿Qué diferencia hay entre `ldp` y dos `ldr`?** → `ldp` carga dos registros en una instrucción, a menudo con actualización de base.

## Checklist de dominio

- **Puedo explicar**: registros A64, load/store, AAPCS64 y la diferencia con A32/Thumb.
- **Puedo hacer**: compilar, ejecutar con qemu y depurar AArch64 con gdb-multiarch.
- **Puedo demostrar**: tabla comparativa x86-64 vs AArch64 del mismo código, con prólogos anotados.

**Criterio de avance:** reconocer un prólogo AArch64 en un listado sin etiquetas ni contexto.

## Tiempo estimado

| Tarea | Horas |
|---|---|
| Registros e ISA | 4 |
| Prólogo, epílogo y ABI | 4 |
| Laboratorio con qemu y gdb | 5 |
| A32/Thumb y contexto | 2 |
| Ejercicios y autoevaluación | 1 |

## Fuentes

- [R08 freeCodeCamp: ARM assembly](https://www.freecodecamp.org/news/learn-assembly-language-programming-with-arm/) — licencia **PENDIENTE DE VERIFICAR**; se enlaza, no se traduce.
- [R01 mytechnotalent/Reverse-Engineering](https://github.com/mytechnotalent/Reverse-Engineering) (Apache-2.0) — parte ARM64, resumida.
- [Traducción del capítulo 8 de RP2350](../traducciones/rp2350-arm/cap-08.md) (Apache-2.0) — incluida en el sitio.
- *ARM Architecture Reference Manual* — **verificar licencia de redistribución** antes de citar tablas.
- Contenido original del curso bajo CC BY-NC-SA 4.0.

## Mapa del módulo

- [01 · Registros y ABI](01-registros-y-abi.md) — **disponible**: registros, argumentos, `bl`/`ret` y AAPCS64.
- [02 · Instrucciones y flags](02-instrucciones.md) — **disponible**: `cmp`, `cset`, `csel` y `nzcv`.
- [03 · Cargas y almacenamientos](03-cargas-y-almacenamientos.md) — **disponible**: `ldr`/`str`, `ldp`/`stp` y `adrp`.
- [04 · Marcos de pila](04-marcos-de-pila.md) — **disponible**: prólogo, `x29`/`x30` y canario.
- [05 · AAPCS64 en detalle](05-aapcs64.md) — **disponible**: estructuras, `x8` y extensión.
- [06 · A32, Thumb y A64](06-a32-y-thumb.md) — **disponible**: ejecución condicional, `it` blocks y `bx lr`.
- [07 · ARM en Android](07-android.md) — **disponible**: APK, `classes.dex`, `smali` y `.so` JNI.
- [08 · Ejercicios](08-ejercicios.md) — **disponible**: cinco cálculos resueltos.
