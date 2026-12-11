# Taller T0 — Explotación de binarios propios

**Nivel:** avanzado · **Duración:** 16 h · **Prerrequisitos:** 07

No se entiende un parche, un crash o una mitigación sin haber explotado algo propio una vez. Un analista que nunca construyó un exploit lee el parche como magia; uno que lo construyó reconoce al instante la comprobación que faltaba. Lo mismo vale para los cheats: sin haber manipulado memoria propia no se diseña una detección creíble.

## Reglas (no negociables)

- Se explotan **binarios escritos por ti** o retos públicos de CTF/ROP Emporium. Nunca software de terceros.
- Todo en VM con snapshot y red aislada.
- El entregable incluye siempre **el exploit y su defensa**: el parche que lo mata.
- No se publica ni se comparte un exploit que funcione contra un producto real.

## Objetivos

1. Provocar y analizar un desbordamiento de pila con offset exacto.
2. Controlar el flujo con `ret2win`, `ret2libc` y ROP.
3. Entender NX, canary, PIE, ASLR y RELRO desde dentro.
4. Escribir un exploit con fuga de información.
5. Cerrar el ciclo: parchear el fuente y demostrar que el exploit muere.

## Teoría mínima

- **Corrupción de pila**: escribir más allá del buffer sobrescribe `saved rbp` y `saved rip`.
- **Offset**: se calcula con patrón cíclico (`pattern_create`/`pattern_offset`), nunca a ojo.
- **ret2win**: si existe `win()`, basta poner su dirección en el retorno (requiere `-no-pie`).
- **NX**: la pila no se ejecuta; se salta a código existente (`ret2libc`) o a gadgets (ROP).
- **Canary**: valor aleatorio antes de `rbp`; si cambia, `__stack_chk_fail`. Se vence con un **leak**.
- **PIE + ASLR**: hay que filtrar una dirección y calcular la base.
- **RELRO**: con `full RELRO` la GOT es de solo lectura; quedan ROP y otras primitivas.
- **Del exploit al parche**: la defensa es una comprobación de longitud, un tipo correcto o un canary.

## Laboratorio (cinco escalones)

1. `vuln.c` con `strcpy` a un buffer de 64 bytes, `-fno-stack-protector -z execstack -no-pie`. Crash, patrón, offset exacto, `ret2win`.
2. Activa NX (`-z noexecstack`): ROP con `pop rdi; ret` y `system`.
3. Activa canary (`-fstack-protector-all`): mide el fallo y consigue el leak con un `printf(buf)` mal usado.
4. Activa PIE + ASLR: filtra una dirección, calcula la base y repite.
5. **Cierre**: parchea `vuln.c` (longitud + `snprintf`), recompila con todas las mitigaciones y demuestra que el exploit ya no funciona. Documenta el diff.
6. Extra: reescribe el ataque en `pwntools` con log de cada paso.
7. Extra 2: lee un CVE público y mapea la primitiva (qué se corrompe, qué se controla), sin exploit contra el producto.

**Variante Windows**: repite 1–3 con MSVC y WinDbg. Documenta `/GS`, `/DYNAMICBASE`, shadow space, SEH, `!analyze -v`, `kp`, `dt` y `ba`. Para reproducir el punto de partida, `/GS-` y `/DYNAMICBASE:NO`.

## Ejercicios

1. Calcula el offset a mano mirando el frame.
2. ¿Por qué `ret2libc` necesita a veces un gadget de alineación (`ret`)?
3. ¿Qué cambia `full RELRO` en tu estrategia?
4. Encuentra un UAF en 20 líneas de C propio y detéctalo con ASAN.
5. Escribe la defensa mínima para cada escalón.

### Soluciones

1. Distancia desde el inicio del buffer hasta `saved rip` en el listado de gdb.
2. `movaps` exige alineación de 16 en `system`; un `ret` extra la corrige.
3. La GOT deja de ser escribible; hay que atacar otra estructura.
4. Liberar y volver a usar sin anular el puntero; ASAN lo marca como `heap-use-after-free`.
5. Comprobación de longitud, `snprintf`, canary, PIE y RELRO completo.

## Autoevaluación

1. **¿Qué sobrescribe un desbordamiento?** → Datos locales, `saved rbp` y `saved rip`.
2. **¿Qué impide NX?** → Ejecutar código desde pila o heap.
3. **¿Cómo se vence un canary?** → Filtrando su valor.
4. **¿Qué es un gadget ROP?** → Secuencia corta terminada en `ret`.
5. **¿Por qué el taller exige el parche?** → Porque el objetivo es la defensa, no solo el ataque.
6. **¿Qué diferencia hay entre un exploit y un PoC?** → El PoC demuestra el fallo; el exploit lo aprovecha.

## Checklist de dominio

- **Puedo explicar**: layout del frame, mitigaciones y primitivas básicas.
- **Puedo hacer**: exploit propio en cuatro de los cinco escalones, con `pwntools`.
- **Puedo demostrar**: parche que anula el exploit y el diff correspondiente.

**Criterio de avance:** 4 de 5 escalones resueltos + writeup con defensa. El escalón 5 es obligatorio aunque fallen otros.

## Tiempo estimado

| Tarea | Horas |
|---|---|
| Teoría y entorno | 3 |
| Escalones 1–2 | 5 |
| Escalones 3–4 | 5 |
| Parche y writeup | 3 |

## Fuentes

- ROP Emporium, `shellphish/how2heap` (MIT), pwn.college, `pwntools` (MIT).
- Contenido original bajo CC BY-NC-SA 4.0.

## Continuación

Cuando el control de flujo ya se desvía, el paso siguiente es ejecutar un bloque de bytes propio: [T4 — Cargar un payload](../talleres/t4-cargar-payload/index.md).
