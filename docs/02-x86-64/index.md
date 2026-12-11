# 02 — Arquitectura x86/x64

**Nivel:** principiante · **Duración:** 24 h · **Prerrequisitos:** 01

```text
00000000004011e2: e8 5f ff ff ff   call   401146 <suma>
00000000004011e7: 48 89 da         mov    rdx,rbx
00000000004011ea: 89 c6            mov    esi,eax
00000000004011ec: bf 11 20 40 00   mov    edi,0x402011
```

Cuatro instrucciones, tres registros y una llamada. Detrás de ellas hay una convención que decide quién escribe cada registro, en qué orden, con qué ancho y qué se puede destruir. Este módulo trata de leer eso: el listado de un binario real, sin adivinar.

## Qué vas a saber hacer

- Nombrar los 16 registros de propósito general y saber qué mitad estás viendo.
- Leer un listado de `objdump` y separar prólogo, cuerpo, epílogo y llamada.
- Identificar la convención de llamada en un binario de Linux o de Windows.
- Reconstruir en C una función de un tamaño razonable a partir del desensamblado.
- Explicar por qué el mismo fuente compilado con `-O2` se parece tan poco al de `-O0`.

## Cómo está organizado

| Página | Qué resuelve | Horas |
|---|---|---|
| [Registros y flags](01-registros-y-flags.md) | Dónde viven los argumentos, el retorno y el estado | 3 |
| [Instrucciones de datos](02-instrucciones-datos.md) | `mov`, `lea`, corchetes, anchos y extensiones | 3 |
| [Instrucciones de control](03-instrucciones-control.md) | `cmp`, saltos, bucles y tablas de salto | 3 |
| [ABI SysV](04-abi-sysv.md) | La convención de Linux: registros, alineación, red zone | 3 |
| [ABI Win64](05-abi-win64.md) | La convención de Windows: shadow space y cuatro registros | 2 |
| [Marcos de pila](06-marcos-de-pila.md) | Prólogo, locales, argumentos en pila, epílogo | 3 |
| [De C a ensamblador](07-c-a-asm.md) | `if`, `for`, `switch`, `struct`, punteros, `std::string` | 4 |
| [32 bits](08-32-bits.md) | `cdecl`, `stdcall`, `fastcall`, `thiscall` | 2 |
| [Ejercicios](09-ejercicios.md) | Diez listados para reconstruir | 1 |

El orden no es negociable: cada página usa lo de la anterior. Las tres primeras enseñan a leer; las dos siguientes, a saber quién pone qué; las tres últimas, a reconstruir código.

## El artefacto

Todo se practica sobre `labs/calc`, el programa del curso, y sobre `insn.c`, que añade variables de varios tipos y funciones de una línea. Al final del módulo hay que poder mirar una función de `calc` sin fuente y decir qué hace, qué argumentos recibe y qué devuelve.

```bash
cd labs/calc && make && ./calc 5
```

```text
8 -2
```

## Criterio de avance

Se pasa a la página siguiente cuando se pueda explicar en voz alta lo que hace el listado de la página, sin leer el texto. El módulo se termina cuando se resuelven los diez ejercicios y se reconstruye, en C, una función de al menos 30 instrucciones con sus tipos.

## Repaso del módulo anterior

1. Un ELF tiene secciones y segmentos. ¿Cuál de los dos usa el cargador?
2. ¿Qué diferencia hay entre `.bss` y `.data` a la hora de ocupar espacio en disco?
3. ¿Qué es el `entry point` y quién lo fija?
4. ¿Por qué un binario PIE cambia de direcciones entre ejecuciones?
5. ¿Qué contiene la sección `.rodata` y por qué no se puede escribir en ella?

**Respuestas.**

1. Los segmentos: el cargador mapea segmentos con permisos, no secciones sueltas.
2. `.bss` reserva memoria sin guardar bytes en el fichero; `.data` sí guarda los valores iniciales.
3. La dirección de la primera instrucción que ejecuta el cargador; la fija el enlazador.
4. Porque el cargador elige una base aleatoria y aplica reubicaciones al cargar.
5. Datos de solo lectura, como literales de cadena; la página se mapea sin permiso de escritura.

## Para profundizar

- Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*: https://commons.libretexts.org/book/eng-19854
- System V ABI, AMD64 Supplement: https://gitlab.com/x86-psABIs/x86-64-ABI
- Intel SDM, volumen 2: https://www.intel.com/content/www/us/en/developer/articles/technical/intel-sdm.html

## Fuentes

- Ed Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*, capítulos 2, 7 y 9, CC BY-NC-SA 4.0.
- Salidas capturadas sobre `labs/calc` con GCC 14.2.0, binutils 2.44 y GDB 16.3.
