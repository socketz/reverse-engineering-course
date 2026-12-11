# Traducciones

Aquí viven las adaptaciones al castellano de materiales con licencia que lo permite. El objetivo es que el curso se pueda seguir sin leer inglés, no solo que esté "disponible en español".

## Regla

Solo se traduce lo que la licencia autoriza, y cada página lo dice al principio: autor, enlace, licencia original, cambios realizados y licencia de la adaptación. La política completa está en [Política de traducción](../anexos/politica-de-traduccion.md).

| Licencia original | ¿Se traduce? |
|---|---|
| CC BY, CC BY-SA, Apache-2.0, MIT, Unlicense | Sí |
| CC BY-NC, CC BY-NC-SA, BSD-3 no comercial | Sí (el curso ya es BY-NC-SA) |
| Sin licencia, propietaria | No: enlace y resumen propio |

## Estado

| Recurso | Licencia | Qué se traduce | Estado |
|---|---|---|---|
| [R24 · RISC-V Assembly Manual](r24-riscv/registros.md) | CC BY 4.0 | Apartado de registros y ABI | ✅ publicado |
| [R01 · RP2350 ARM ASM](rp2350-arm/cap-08.md) | Apache-2.0 | Capítulo 8: inmediatos y movimiento | ✅ publicado |
| [R06 · Jorgensen, x86-64 Assembly](r06-x86-64/que-es-el-ensamblador.md) | CC BY-NC-SA 4.0 | Introducción: qué es y por qué aprenderlo | ✅ publicado |
| [R06 · Tamaños de datos](r06-x86-64/tamanos-de-datos.md) | CC BY-NC-SA 4.0 | Sección 2.2 y su equivalente en C | ✅ publicado |
| [R06 · CPU y registros](r06-x86-64/registros-y-cpu.md) | CC BY-NC-SA 4.0 | Sección 2.3: GPR, XMM y caché | ✅ publicado |
| [R06 · La pila del proceso](r06-x86-64/pila-de-proceso.md) | CC BY-NC-SA 4.0 | Secciones 9.2 y 9.3: push/pop e implementación | ✅ publicado |
| [R06 · Cadena de herramientas](r06-x86-64/cadena-de-herramientas.md) | CC BY-NC-SA 4.0 | Secciones 5.1–5.3 y 5.5: ensamblador, enlazador y cargador | ✅ publicado |
| [R06 · Instrucciones y movimiento](r06-x86-64/instrucciones-y-movimiento.md) | CC BY-NC-SA 4.0 | Secciones 7.1–7.3 y 8.1: notación, `mov`, corchetes y `lea` | ✅ publicado |
| [R06 · Aritmética y control](r06-x86-64/aritmetica-y-control.md) | CC BY-NC-SA 4.0 | Secciones 7.5–7.7: aritmética, lógica, etiquetas y saltos | ✅ publicado |
| [R06 · Representación de datos](r06-x86-64/representacion-de-datos.md) | CC BY-NC-SA 4.0 | Capítulo 3: enteros, IEEE 754 y texto | ✅ publicado |
| [R06 · Formato de programa](r06-x86-64/formato-de-programa.md) | CC BY-NC-SA 4.0 | Capítulo 4: secciones, tipos y `equ` | ✅ publicado |
| R01 · Reverse-Engineering (resto) | Apache-2.0 | Lecciones de x86-64 y ARM64 | 🚧 siguiente |
| Microsoft Learn · PE format | CC BY 4.0 | Cabeceras, secciones e imports | 🚧 |
| Microsoft Learn · WinDbg | CC BY 4.0 | Inicio, símbolos, `!analyze` | 🚧 |
| R04 · game-hacking | Unlicense | Anotaciones propias del repo | 🚧 |
| R06 · Jorgensen (LibreTexts) | CC BY-NC-SA 4.0 (verificado) | Capítulos de registros e instrucciones | 🚧 en curso |
| R07 · 0xAX/asm | CC BY-NC-SA 4.0 | Curso completo | 🚧 (Nivel 2) |
| R02 · ghidra-101 | BSD-3 no comercial | Tutoriales | 🚧 (Nivel 2) |
| R16 · covert channels | **Sin licencia** | Nada: solo enlace | ⛔ |

## Cómo se traduce

1. Se descarga el original y se anota **versión y fecha**.
2. Se traduce por secciones, respetando el [glosario](../anexos/glosario.md).
3. El código, los comandos y los nombres de registros **no se tocan**.
4. No se añaden afirmaciones nuevas. Si hace falta contexto, va en un apartado marcado **«Notas del curso»**, separado del texto adaptado.
5. Revisión en dos pasadas: fidelidad y castellano.
6. Se marca la página con el aviso de adaptación.

## Lo que no se traduce, y por qué

- **R16 (covert channels)**: sin licencia declarada. Todos los derechos reservados. Se enlaza y se explica con palabras propias en el módulo 11.3.
- **NetAcad, Stallings, JavaRush, Cybrary**: obras propietarias. Solo resumen y cita.
- **R06 (Jorgensen)**: verificada CC BY-NC-SA 4.0 el 11/12/2026; ya es traducible con atribución a Ed Jorgensen.

## Aviso sobre calidad

Una traducción automática sin revisar es peor que el original en inglés: traduce identificadores, invierte negaciones y convierte `stack` en «pila de la pila». Aquí se usa como borrador, nunca como resultado.
