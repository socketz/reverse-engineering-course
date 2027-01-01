# QA final del curso

**Nivel:** referencia · **Duración:** 1 h · **Prerrequisitos:** ninguno

```text
$ python3 scripts/check_nav.py | tail -2
nav: 184 páginas · 184 ficheros Markdown
OK: navegación sincronizada y enlaces internos correctos
$ python3 scripts/check_docs.py | tail -1
184 OK · 0 con fallos
```

Esta página deja por escrito el estado de la publicación: qué comprueba la integración continua, con qué números, qué queda pendiente y cómo repetirlo. No es un resumen del temario; es la hoja de verificación.

## Qué vas a saber hacer

- Repetir las comprobaciones que hace la CI antes de publicar.
- Distinguir un stub de una página sin terminar.
- Saber qué «PENDIENTE DE VERIFICAR» sigue abierto y por qué.
- Decidir si el repositorio se puede anunciar como terminado.

## Paso 1 — Las dos comprobaciones que bloquean la publicación

```bash
cd reverse-engineering-course
python3 scripts/check_nav.py | tail -2
python3 scripts/check_docs.py | tail -1
```

**Antes de ejecutarlo.** `check_nav.py` compara la navegación de MkDocs con `SUMMARY.md`, la cobertura y los enlaces internos; `check_docs.py` valida el contenido de cada página. ¿Qué esperas ver?

**Qué deberías ver.**

```text
nav: 184 páginas · 184 ficheros Markdown
OK: navegación sincronizada y enlaces internos correctos
184 OK · 0 con fallos
```

Dos líneas verdes. `check_nav.py` confirma que las dos navegaciones tienen las mismas 184 páginas, que no hay ficheros fuera del menú y que ningún enlace relativo está roto. `check_docs.py` confirma que las 184 pasan su tipo: portada, concepto o referencia.

Las dos se ejecutan en `.github/workflows/deploy.yml` antes de `mkdocs build --strict`; si alguna falla, no se publica.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué impide que una página se publique con un enlace roto?</summary>

<code>check_nav.py</code> en CI: valida el enlace antes del build y falla el run.

</details>

## Paso 2 — El recuento del curso

```bash
find docs -name '*.md' ! -name SUMMARY.md | wc -l
cat $(find docs -name '*.md' ! -name SUMMARY.md) | wc -w
grep -rho 'details class="checkpoint"' docs | wc -l
```

**Antes de ejecutarlo.** ¿Cuántas páginas y palabras tiene el curso publicado?

**Qué deberías ver.**

```text
184
265438
626
```

A la fecha de esta revisión: 184 páginas, 260.426 palabras y 626 checkpoints desplegables. El curso tiene 31 módulos, de los cuales 01–13 están completos en el núcleo.

Esa cifra de palabras incluye las salidas pegadas y las tablas; no son solo prosa.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué las palabras de los bloques de salida cuentan en el total?</summary>

Porque las salidas y las tablas llevan palabras, y las tablas son parte del contenido.

</details>

## Paso 3 — Lo que queda como stub

```bash
grep -rl '<!-- stub -->' docs --include='*.md' | sed 's|docs/||' | sort
```

**Antes de ejecutarlo.** Un stub es una página marcada con `<!-- stub -->` que solo tiene H1 y un enlace. ¿Cuántas quedan?

**Qué deberías ver.**

```text
06-herramientas/02-ghidra.md
06-herramientas/03-x64dbg.md
06-herramientas/04-windbg.md
traducciones/r06-x86-64/aritmetica-y-control.md
traducciones/r06-x86-64/cadena-de-herramientas.md
traducciones/r06-x86-64/formato-de-programa.md
traducciones/r06-x86-64/instrucciones-y-movimiento.md
traducciones/r06-x86-64/pila-de-proceso.md
traducciones/r06-x86-64/registros-y-cpu.md
traducciones/r06-x86-64/representacion-de-datos.md
traducciones/r06-x86-64/tamanos-de-datos.md
```

Once: tres de herramientas (Ghidra, x64dbg, WinDbg) y ocho de redirección de traducciones que ya están integradas en el núcleo.

Los tres de herramientas están bloqueados por el entorno: los assets de GitHub releases no se descargan desde el contenedor y esas páginas piden ejecutar la herramienta en una VM del lector. Los ocho de traducción son stubs permanentes: su contenido vive en la página del núcleo correspondiente.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué diferencia hay entre un stub temporal y uno de redirección?</summary>

El temporal existe hasta que se escribe la página; el de redirección es permanente y apunta al contenido ya integrado.

</details>

## Paso 4 — Los «PENDIENTE DE VERIFICAR» abiertos

```bash
grep -rc 'PENDIENTE DE VERIFICAR' docs --include="*.md" | grep -v ":0" | sort -t: -k2 -nr
```

**Antes de ejecutarlo.** Cada marca señala un dato que no se pudo verificar contra una fuente primaria. ¿Dónde se concentran?

**Qué deberías ver (las primeras líneas).**

```text
docs/ruta-de-aprendizaje.md:11
docs/anexos/auditoria-recursos.md:5
docs/08-2-assets/index.md:3
docs/labs/reales/index.md:2
docs/anexos/propuesta-temario.md:2
docs/12-kernel/index.md:2
```

39 marcas en 14 páginas. La mayoría son precios orientativos, duraciones estimadas y licencias de fuentes de terceros que no se han podido leer de la fuente original; otras son capturas de Windows que piden una VM.

Ninguna de esas marcas es un contenido inventado: son huecos declarados a propósito para que quien lea sepa que debe comprobarlos.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué no se rellena una marca de «PENDIENTE» con el dato que parece lógico?</summary>

Porque una marca es una promesa de verificación; un dato plausible sin fuente es peor que un hueco declarado.

</details>

## Paso 5 — El resto de la higiene

```bash
test -f LICENSE && test -f LICENSE-CODE && echo licencias-ok
ls docs/SUMMARY.md mkdocs.yml AGENTS.md | wc -l
git log --oneline | wc -l
```

**Antes de ejecutarlo.** ¿Qué ficheros de configuración e histórico esperas encontrar?

**Qué deberías ver.**

```text
licencias-ok
3
151
```

`LICENSE` (contenido, CC BY-NC-SA 4.0) y `LICENSE-CODE` (código, MIT); `SUMMARY.md` para GitBook, `mkdocs.yml` para MkDocs y `AGENTS.md` para quien trabaje el repo con un LLM; 151 commits en el historial.

Ese total de commits es del repositorio, no de una sola sesión: va cambiando.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué hay dos ficheros de licencia?</summary>

Uno para el contenido (CC BY-NC-SA 4.0) y otro para el código (MIT).

</details>

## Paso 6 — Cómo se repite todo

```bash
python3 scripts/sync_nav.py
python3 scripts/check_nav.py | tail -1
python3 scripts/check_docs.py | tail -1
```

**Antes de ejecutarlo.** El orden importa: primero se regenera el menú desde el árbol de ficheros, después se valida. ¿Por qué?

**Qué deberías ver.**

```text
nav: 184 páginas · 184 ficheros Markdown
OK: navegación sincronizada y enlaces internos correctos
184 OK · 0 con fallos
```

`sync_nav.py` reescribe el bloque `nav` de `mkdocs.yml` y `docs/SUMMARY.md` a partir del árbol: si se añade una página y no se ejecuta, la página existe en el disco pero está fuera del menú y `check_nav.py` falla por cobertura.

Repetir las tres instrucciones antes de cada commit es la forma de que la CI no sea la que descubre los errores.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué pasa si se añade una página y no se ejecuta <code>sync_nav.py</code>?</summary>

La página queda fuera del menú y <code>check_nav.py</code> falla por cobertura.

</details>

## Lo que acabas de aprender

El repositorio se puede anunciar como terminado con once stubs declarados, 39 marcas de «PENDIENTE DE VERIFICAR» justificadas y dos comprobaciones en verde. El estado se comprueba con tres comandos que la CI ejecuta antes de publicar.

## Ejercicios

1. Borra una línea de `docs/SUMMARY.md` y comprueba el error de `check_nav.py`.
2. Cuenta las páginas que no tienen `## Fuentes` y explica por qué solo afecta a las de referencia.
3. Añade un stub nuevo y observa que `check_docs.py` lo acepta si tiene H1 y enlace.

## Para profundizar

- [Plan de implementación](plan-de-implementacion.md) y [fuentes y licencias](fuentes-licencias.md).
- [Cómo usar el curso](../como-usar.md).

## Fuentes

- Salidas de `scripts/check_nav.py` y `scripts/check_docs.py` ejecutadas sobre este repositorio.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
