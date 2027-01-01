# Plan de implementación por fases

El curso se escribe por fases publicables: cada una deja el sitio coherente y verificable. Esta página es el estado real, no una promesa: lo marcado como hecho está en `master` y desplegado.

## Criterio de una fase terminada

- Todas sus páginas pasan `python3 scripts/check_docs.py`.
- `python3 scripts/check_nav.py` sin errores.
- Build de GitHub Actions en verde.
- Cada comando publicado se ha ejecutado y su salida está pegada.

## Estado

| Fase | Contenido | Páginas | Estado |
|---|---|---|---|
| F0 | Herramientas: `sync_nav.py`, `check_docs.py`, reglas editoriales | — | Hecho |
| F1 | Piloto: artefacto `calc` y 02/01 registros y flags | 2 | Hecho |
| F2 | Módulo 02: datos, control, ABI SysV, ABI Win64 | 3 | Hecho |
| F3 | Módulo 02: marcos de pila, C→asm, 32 bits, ejercicios | 4 | Hecho |
| F4 | Talleres T1–T4 (YARA/Sigma, Ghidra, informe, payloads) | 7 | Hecho |
| F5 | Módulo 01: memoria, tipos, stack, heap, ELF, PE, compilación y ejercicios | 8 | Hecho |
| F6 | Módulo 04: procesos, hilos, memoria virtual, syscalls, kernel, carga, observabilidad, protecciones | 8 | Hecho |
| F7 | Módulo 00: laboratorio, shell, legalidad, método | 4 | Hecho (00: 4 subpáginas) |
| F8 | Módulos 06 y 07: herramientas y reversing guiado | 15 | En curso (06: 5 de 7; quedan x64dbg y WinDbg (pendientes de verificar en VM); 07 completo) |
| F9 | Módulos 03 y 05: ARM y lenguajes | 15 | Hecho (03 y 05 completos) |
| F10 | Módulos 08.1, 08.2, 09, 10 | 23 | Hecho (08.1, 08.2, 09 y 10 completos: 23 páginas) |
| F11 | Módulos 11.1–11.3, 12, 13 | 28 | Hecho (11.1–11.3, 12 y 13 completos) |
| F12 | Capstone, pistas, anexos, glosario, QA final | 15 | Hecho (capstone, 7 pistas, anexos, glosario y `qa-final.md`) |
| F13 | Mejoras del repositorio (CI, enlaces, redirecciones, plantillas) | — | En curso |

## Orden y dependencias

F3 cierra el módulo 02 y desbloquea F5 y F6, que son la base de todo lo demás. F7 (nivelación) puede escribirse en paralelo porque no depende de contenido técnico, solo del entorno. A partir de F8 el orden importa menos: cada módulo usa lo anterior, pero las páginas son independientes entre sí.

Las fases de contenido grande (F9–F11) se dividen por módulo, no por número de páginas: un módulo terminado vale más que diez empezados.

## Qué falta en cada módulo

Los módulos con una sola página muestran solo «Portada» en el menú. Eso no es un fallo de navegación: es contenido que aún no existe. La jerarquía ya está preparada para cuando llegue.

## Estimación

Cada página cuesta entre 3 y 6 horas reales: escribir, ejecutar los comandos, pegar la salida, corregir el texto y validar. Las 110 páginas del plan completo son 400–600 horas. Las fases 0–4 (lo hecho) son unas 70.

## Cómo se revisa una fase

1. `python3 scripts/check_docs.py docs/<módulo>`
2. `python3 scripts/check_nav.py`
3. `git push` y comprobar el run de Actions.
4. Leer una página en frío y seguirla solo con los comandos.

## Mejoras del repositorio

| Mejora | Estado | Nota |
|---|---|---|
| `check_docs.py` en el workflow | Hecho | Falla el build si una página no cumple el contrato editorial |
| `mkdocs build --strict` | Hecho | Convierte avisos en errores |
| Comprobador de enlaces externos | Hecho | `scripts/check_links.py`; workflow semanal `links.yml` |
| Fecha de revisión y versión de herramientas por página | Pendiente | Postergado: cada página ya cita sus versiones en `## Fuentes`; la fecha vive en `qa-final.md` |
| Redirecciones reales en lugar de stubs | Decidido no hacer | `mkdocs-redirects` no lo lee GitBook; los 11 stubs funcionan en las dos plataformas |
| `CONTRIBUTING.md` y plantillas de issue | Hecho | `CONTRIBUTING.md` y `.github/ISSUE_TEMPLATE/` |
| Cabecera MIT en los `.c` y `.s` del laboratorio | Decidido no hacer | Las páginas citan ventanas de líneas de esos fuentes; una cabecera las desplazaría. La licencia está en `LICENSE-CODE` |
| Unificar anexos de licencias y temario | Hecho | Auditoría corregida a BY-NC-SA; `licencias-y-traduccion.md` es el documento de referencia |
| Verificar la importación en GitBook tras la nueva jerarquía | Pendiente | El `SUMMARY.md` anidado es válido; falta verlo renderizado |
