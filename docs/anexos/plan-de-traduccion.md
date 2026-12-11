# Plan de traducción

Objetivo: que el curso se lea en castellano de principio a fin, sin depender del inglés para seguir la ruta. Todo lo traducible según `politica-de-traduccion.md` se traduce; lo que no, se enlaza y se resume en el módulo correspondiente.

> **Todas las cifras de volumen y horas son estimaciones** de orden de magnitud, calculadas sobre el tamaño de los repos y páginas consultadas y a un ritmo de 350–450 palabras por hora con revisión. Se ajustan al abrir cada recurso.

## Nivel 1 — imprescindible (≈ 60 h)

Lo que el alumno necesita **leer en castellano** para seguir el núcleo sin fricción.

| Recurso | Licencia | Qué se traduce | Volumen est. | Horas est. |
|---|---|---|---|---|
| **R01** mytechnotalent/Reverse-Engineering | Apache-2.0 | 6 lecciones: fundamentos, x86_64, ARM64, memoria, syscalls, primer crackme | 15–20 k palabras | 25–30 |
| **R24** RISC-V Assembly Programmer's Manual | CC BY 4.0 | Capítulos de registros, ABI y pseudoinstrucciones | 6–8 k | 10–12 |
| **Microsoft Learn** PE format | CC BY 4.0 | Estructura de cabeceras, secciones e imports (3 páginas) | 8–10 k | 12–14 |
| **R04** dsasmblr/game-hacking | Unlicense | Solo las anotaciones propias del repo, no los enlaces | 3–4 k | 4–5 |
| **R13** free-programming-books | CC BY 4.0 | Selección de libros **con edición en castellano**, no la lista entera | 2 k | 3–4 |

## Nivel 2 — recomendable (≈ 155 h)

| Recurso | Licencia | Qué se traduce | Volumen est. | Horas est. |
|---|---|---|---|---|
| **R03** FLARE Learning Hub | Apache-2.0 | 4 módulos de método (no los laboratorios con muestras) | 15–20 k | 25–30 |
| **Microsoft Learn** WinDbg + ETW | CC BY 4.0 | Guía de inicio, símbolos, `!analyze`, ETW básico | 10–12 k | 15–18 |
| **R01** (resto) | Apache-2.0 | Lecciones de Android y de análisis de malware del repo | 20–25 k | 30–35 |
| **R24** (resto) | CC BY 4.0 | Resto del manual | 10 k | 15–18 |
| **OST2** (curso con licencia BY/BY-SA/NC) | por curso | Un curso completo, previa verificación de su ficha | 12–15 k | 20–25 |
| **R07** 0xAX/asm | CC BY-NC-SA 4.0 | Curso completo: ensamblador x86-64 para Linux | 18–22 k | 28–34 |
| **R02** ghidra-101 | BSD-3 no comercial | Tutoriales y guías de laboratorio | 8–10 k | 12–16 |
| **R06** Jorgensen, x86-64 Assembly | CC BY-NC-SA 4.0 | Capítulos de registros, instrucciones y convenciones | 25–30 k | 40–50 |

## Nivel 3 — opcional

- **Microsoft Learn** de WDK y driver samples: traducción de las páginas que se citan en el módulo 12.
- **Manifiestos y documentación de herramientas** (Ghidra, x64dbg, rizin) cuando su licencia lo permita.

## Lo que NO se traduce, y por qué

| Recurso | Licencia | Motivo | Alternativa en el curso |
|---|---|---|---|
| **R16** covert channels | Sin licencia | Todos los derechos reservados | Teoría propia en 11.3 |
| **R09** NetAcad | Propietaria | Prohibida la reproducción | Resumen propio en 04 |
| **R10** Stallings | Copyright | Solo referencia de capítulos | Teoría propia en 04 |
| **R12** malwareintel.es | Sin licencia | Ya está en castellano; se enlaza | Enlace directo en 06 |
| **R17** Cybrary | Propietaria | No aporta a la ruta | Fuera |
| **R21** OST2 con licencia NC | NC | Incompatible con BY-SA | Enlace + resumen |

## Orden de trabajo sugerido

1. **Nivel 1 completo** antes de publicar el sitio: sin esto, el alumno tropieza con inglés en los primeros módulos.
2. **Nivel 2** durante la Fase 4, módulo a módulo, traduciendo lo que ese módulo necesita.
3. **Nivel 3** solo si sobra tiempo; no bloquea nada.

## Registro de traducciones

Cada página traducida se anota aquí al publicarse:

| Fecha | Recurso | Sección | Revisor | Commit |
|---|---|---|---|---|
| — | — | — | — | — |

## Advertencia final

Traducir **no** es reescribir el original. Si al traducir aparece la tentación de «mejorar» el contenido, se para: se traduce lo que dice, y si hay un error o una laguna se añade una nota propia claramente marcada como **«Nota del curso»**, separada del texto adaptado.
