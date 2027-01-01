# Contribuir

Gracias por querer mejorar el curso. Este repositorio es material de estudio, no un producto: se agradecen las correcciones de contenido, los errores reproducibles y las mejoras de los laboratorios.

## Antes de abrir un issue o un pull request

1. Lee [Cómo usar el curso](https://socketz.github.io/reverse-engineering-course/como-usar/) y el [plan de implementación](docs/anexos/plan-de-implementacion.md).
2. Comprueba que el fallo no está ya cubierto por los avisos de la página (los bloques `> **Aviso`).
3. Para errores de herramientas, indica versión (`gcc --version`, `gdb --version`, `python3 --version`) y sistema.

## Qué se puede aportar

- **Erratas** en las páginas (`docs/**/*.md`), con la línea exacta y en qué falla.
- **Laboratorios** nuevos o mejorados en `labs/`, con su comando de verificación.
- **Traducciones** de recursos con licencia compatible (ver `docs/anexos/politica-de-traduccion.md`); las incompatibles solo se citan.
- **Mejoras de scripts** en `scripts/`.

## Qué no

- Contenido con copyright sin licencia compatible.
- Exploits contra sistemas de terceros, anti-cheats en producción, DRM, 0-day.
- Muestras de malware reales dentro del repositorio.
- Capturas sin el comando que las produjo.

## Reglas editoriales de una página

- Empieza por H1 y la línea `**Nivel:** … **Duración:** … **Prerrequisitos:** …`.
- Castellano; término técnico en inglés entre paréntesis la primera vez.
- Secciones `## Qué vas a saber hacer`, `## Paso N — …`, `## Lo que acabas de aprender`, `## Ejercicios`, `## Para profundizar`, `## Fuentes`.
- Cada paso: comando, «**Antes de ejecutarlo.**», «**Qué deberías ver.**» con bloque `text`, lectura y `<details class="checkpoint">` con la respuesta dentro.
- Sin HTML aparte de los checkpoints, sin `!!!` de MkDocs, sin tablas en la portada si hay más de dos, sin «se explica en el módulo X».
- Mínimo 1.800 palabras por página de concepto (`scripts/check_docs.py`), 450 en portadas.
- No inventar salidas, versiones ni URLs: si no se ha podido verificar, `PENDIENTE DE VERIFICAR`.

## Comprobar antes de abrir el PR

```bash
python3 scripts/sync_nav.py
python3 scripts/check_nav.py
python3 scripts/check_docs.py
```

Los tres deben pasar. Si tocas un artefacto de `labs/`, ejecuta su comando y pega la salida real en la página.

## Licencias

- Contenido: CC BY-NC-SA 4.0 (`LICENSE`).
- Código: MIT (`LICENSE-CODE`).
- Al contribuir aceptas publicar tu aportación bajo la licencia del fichero que tocas.

## Seguridad

No se aceptan muestras reales de malware. Si un laboratorio necesita un binario malicioso, se construye una muestra propia y benigna, como `labs/malware/sample.c`.
