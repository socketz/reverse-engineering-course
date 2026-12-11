# RISC-V: registros y convención de nombres

> **Adaptación al castellano.** Original: «RISC-V Assembly Programmer's Manual», apartado *Registers*, publicado por RISC-V International en https://github.com/riscv-non-isa/riscv-asm-manual/blob/main/src/asm-manual.adoc bajo licencia **CC BY 4.0** (https://creativecommons.org/licenses/by/4.0/).
> Traducción y adaptación: curso de Reverse Engineering, 2026. Cambios: traducción al castellano, conversión de las tablas de AsciiDoc a Markdown y notas del curso marcadas como tales al final.
> Esta adaptación se distribuye bajo **CC BY-NC-SA 4.0**.

## Los registros

Los registros son la parte más importante de cualquier procesador. RISC-V define varios tipos según las extensiones incluidas: los registros generales (junto con el contador de programa), los registros de control, los registros de coma flotante (extensión F) y los registros vectoriales (extensión V).

## Registros generales

La ISA base de enteros RV32I incluye 32 registros, llamados `x0` a `x31`. El contador de programa `PC` es independiente de estos registros, a diferencia de otros procesadores como ARM-32. El primer registro, `x0`, tiene una función especial: leerlo devuelve siempre 0 y las escrituras se ignoran. Como se verá más adelante, esto permite varios trucos y simplificaciones.

En la práctica, el programador no usa esa notación para los registros. Aunque `x1` a `x31` son igual de «generales» para el procesador, por convención ciertos registros se destinan a tareas concretas. En ensamblador reciben nombres normalizados como parte de la **ABI** (*application binary interface*) de RISC-V. Eso es lo que se ve habitualmente en los listados. Si de verdad quieres ver los nombres numéricos, el argumento `-Mnumeric` de `objdump` los muestra.

| Registro | ABI | Uso por convención | ¿Se preserva? |
|---|---|---|---|
| x0 | zero | fijado a 0, ignora escrituras | _n/a_ |
| x1 | ra | dirección de retorno de los saltos | no |
| x2 | sp | puntero de pila | sí |
| x3 | gp | puntero global | _n/a_ |
| x4 | tp | puntero de hilo | _n/a_ |
| x5 | t0 | registro temporal 0 | no |
| x6 | t1 | registro temporal 1 | no |
| x7 | t2 | registro temporal 2 | no |
| x8 | s0 _o_ fp | registro salvado 0 _o_ puntero de marco | sí |
| x9 | s1 | registro salvado 1 | sí |
| x10 | a0 | valor de retorno _o_ argumento 0 | no |
| x11 | a1 | valor de retorno _o_ argumento 1 | no |
| x12 | a2 | argumento 2 | no |
| x13 | a3 | argumento 3 | no |
| x14 | a4 | argumento 4 | no |
| x15 | a5 | argumento 5 | no |
| x16 | a6 | argumento 6 | no |
| x17 | a7 | argumento 7 | no |
| x18 | s2 | registro salvado 2 | sí |
| x19 | s3 | registro salvado 3 | sí |
| x20 | s4 | registro salvado 4 | sí |
| x21 | s5 | registro salvado 5 | sí |
| x22 | s6 | registro salvado 6 | sí |
| x23 | s7 | registro salvado 7 | sí |
| x24 | s8 | registro salvado 8 | sí |
| x25 | s9 | registro salvado 9 | sí |
| x26 | s10 | registro salvado 10 | sí |
| x27 | s11 | registro salvado 11 | sí |
| x28 | t3 | registro temporal 3 | no |
| x29 | t4 | registro temporal 4 | no |
| x30 | t5 | registro temporal 5 | no |
| x31 | t6 | registro temporal 6 | no |
| pc | _(ninguno)_ | contador de programa | _n/a_ |

Como regla general, los **registros salvados** `s0` a `s11` se conservan entre llamadas a función, mientras que los **registros de argumento** `a0` a `a7` y los **temporales** `t0` a `t6` no. El uso de registros especializados como `sp` se detalla más adelante en el manual original.

## Registros de control

El manual original los deja pendientes de redactar («TBA»). En este curso se cubren en el módulo 13 a partir de la especificación oficial de RISC-V, no de este manual.

## Registros de coma flotante (extensión F)

La extensión F añade 32 registros de coma flotante, `f0` a `f31`, de 32 bits cada uno. La extensión D los ensancha a 64 bits y la extensión Q a 128.

Igual que los registros generales, reciben nombres normalizados dentro de la ABI de RISC-V.

| Registro | ABI | Uso por convención | ¿Se preserva? |
|---|---|---|---|
| f0 | ft0 | registro temporal 0 | no |
| f1 | ft1 | registro temporal 1 | no |
| f2 | ft2 | registro temporal 2 | no |
| f3 | ft3 | registro temporal 3 | no |
| f4 | ft4 | registro temporal 4 | no |
| f5 | ft5 | registro temporal 5 | no |
| f6 | ft6 | registro temporal 6 | no |
| f7 | ft7 | registro temporal 7 | no |
| f8 | fs0 | registro salvado 0 | sí |
| f9 | fs1 | registro salvado 1 | sí |
| f10 | fa0 | valor de retorno _o_ argumento 0 | no |
| f11 | fa1 | valor de retorno _o_ argumento 1 | no |
| f12 | fa2 | argumento 2 | no |
| f13 | fa3 | argumento 3 | no |
| f14 | fa4 | argumento 4 | no |
| f15 | fa5 | argumento 5 | no |
| f16 | fa6 | argumento 6 | no |
| f17 | fa7 | argumento 7 | no |
| f18 | fs2 | registro salvado 2 | sí |
| f19 | fs3 | registro salvado 3 | sí |
| f20 | fs4 | registro salvado 4 | sí |
| f21 | fs5 | registro salvado 5 | sí |
| f22 | fs6 | registro salvado 6 | sí |
| f23 | fs7 | registro salvado 7 | sí |
| f24 | fs8 | registro salvado 8 | sí |
| f25 | fs9 | registro salvado 9 | sí |
| f26 | fs10 | registro salvado 10 | sí |
| f27 | fs11 | registro salvado 11 | sí |
| f28 | ft8 | registro temporal 8 | no |
| f29 | ft9 | registro temporal 9 | no |
| f30 | ft10 | registro temporal 10 | no |
| f31 | ft11 | registro temporal 11 | no |

Los valores en coma flotante de los **registros salvados** solo se conservan entre llamadas si no superan el ancho de un registro de coma flotante en la ABI objetivo. Si se usa la convención de llamada de enteros, estos registros pueden tratarse como temporales.

## Registros vectoriales (RV32V)

Pendiente en el manual original. Se cubren en el módulo 13 solo a nivel conceptual.

---

## Notas del curso (no forman parte del original)

- **Por qué importa la tabla**: al desensamblar código RISC-V, Ghidra y `objdump` muestran los nombres ABI (`a0`, `s1`, `ra`). Sin esta correspondencia, no hay forma de saber qué argumento es cuál ni qué se conserva entre llamadas.
- **Comparación con x86-64**: allí los argumentos van en `rdi, rsi, rdx, rcx, r8, r9` y el retorno en `rax`; aquí en `a0–a7` y `a0`. En AArch64, `x0–x7` y `x0`. Tres arquitecturas, la misma idea.
- **El caso `x0`**: es el equivalente al `xzr` de AArch64 y al `$zero` de MIPS. Reconocerlo explica instrucciones como `add a0, a0, zero`, que simplemente copia.
- **`gp` y `tp`**: casi nunca aparecen en código de aplicación, pero sí en bibliotecas y en el arranque. Si los ves, estás mirando código de inicialización o TLS.
