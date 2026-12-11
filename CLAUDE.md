# CLAUDE.md

@AGENTS.md

Las instrucciones completas están en **AGENTS.md** (importado arriba). Este archivo solo añade lo específico de Claude Code; si hay conflicto, manda AGENTS.md.

## Resumen operativo

- Proyecto: curso de reverse engineering en **castellano**, publicado con **MkDocs Material** y **GitBook** desde `docs/`.
- Contenido **CC BY-NC-SA 4.0**, código **MIT**. No cambiar licencias.
- Antes de commitear: `python scripts/check_nav.py` debe imprimir `OK`.
- Un archivo nuevo en `docs/` requiere entrada en `mkdocs.yml` (`nav`) **y** en `docs/SUMMARY.md`, en el mismo orden.
- Sin HTML ni admonitions (`!!!`): GitBook no los renderiza igual. Avisos en cita (`>`).
- Nunca inventar URLs, licencias ni versiones: `PENDIENTE DE VERIFICAR`.
- Nada de contenido ofensivo contra terceros: solo binarios propios, VM aislada y siempre con la defensa documentada.

## Hábitos que ahorran tiempo aquí

1. **Lee antes de escribir**: `docs/ruta-de-aprendizaje.md` contiene el diseño de los 17 bloques; úsalo como fuente para el contenido de cada módulo.
2. **No renumeres módulos** (00–13, con 08.1/08.2 y 11.1–11.3) sin corregir todas las referencias cruzadas.
3. **Comprueba los fences** al escribir bloques anidados: usa cuatro backticks para el bloque exterior.
4. **Respeta el glosario** (`docs/anexos/glosario.md`): «stack» → pila; «heap», «exploit», «hook» y «shellcode» se mantienen en inglés.
5. **No reformatees** tablas ni listas existentes: los diffs grandes dificultan la revisión.
6. **Commits** en castellano, imperativos, sin punto final; empuja a `main` y `master`.

## Pendientes conocidos

- `.gitbook.yaml` debería moverse a `docs/.gitbook.yaml` con `root: ./` (hoy está en la raíz con `root: ./docs/`).
- Licencias por confirmar: R06 (LibreTexts), R08 (freeCodeCamp), cursos de OST2.
- Contenido redactado: módulos 00–05. Siguiente: 06 (herramientas) y 07 (reversing guiado).
