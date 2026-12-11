# AGENTS.md — instrucciones para agentes LLM

Este archivo es la fuente de verdad para cualquier LLM que trabaje en este repositorio. Si algo de aquí choca con una instrucción puntual del usuario, gana el usuario; si choca con la licencia o con la ética del curso, gana este archivo y se avisa.

## 1. Qué es este repositorio

Curso de **reverse engineering en castellano**, gratuito y sin ánimo de lucro. Núcleo de 17 bloques (00–13, con 08.1/08.2 y 11.1–11.3), taller T0, capstone y siete pistas de especialización (P1–P7). Se publica como sitio **MkDocs Material** y como **GitBook**, desde el mismo `docs/`.

- Idioma: **castellano neutro**. Términos técnicos en inglés entre paréntesis la primera vez.
- Contenido: **CC BY-NC-SA 4.0**. Código y scripts: **MIT**. No cambiar sin autorización explícita.
- El curso **no** está atado a videojuegos: los juegos son el hilo de ejemplos.

## 2. Mapa del repositorio

```
docs/                     contenido del sitio (única raíz de contenido)
  index.md                portada
  como-usar.md            método de estudio
  ruta-de-aprendizaje.md  diseño curricular completo (17 bloques + T0 + capstone)
  SUMMARY.md              navegación de GitBook (espejo del nav de mkdocs.yml)
  00-nivelacion/ … 13-malware-diffing/
  taller-t0/ · capstone/
  pistas/p1-… … p7-hardware/
  talleres/t1-… t3-…
  anexos/                 glosario, licencias, ética, plantillas, auditoría
  traducciones/           adaptaciones al castellano con atribución
  labs/ · assets/
mkdocs.yml                sitio Material + nav
gitbook-docs.yaml         sitio GitBook: un espacio → ./docs
docs/.gitbook.yaml        configuración del espacio (root: ./)
scripts/check_nav.py      valida nav ↔ SUMMARY y enlaces internos
.github/workflows/deploy.yml
```

## 3. Comandos

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt          # mkdocs-material==9.8.2

mkdocs serve                             # http://127.0.0.1:8000
mkdocs build --strict                    # debe pasar sin avisos
python scripts/check_nav.py              # debe imprimir OK
```

Antes de cada commit: `check_nav.py` en verde. Si hay PyPI disponible, además `mkdocs build --strict`.

## 4. Reglas de contenido

1. **No inventar.** Lo no verificado va como `PENDIENTE DE VERIFICAR`. Nunca inventes URLs, licencias, versiones, precios ni citas.
2. **Toda página de módulo** sigue esta plantilla:
   `# NN — Título` · `**Nivel:** · **Duración:** · **Prerrequisitos:**` · Objetivos · Teoría · Laboratorio · Ejercicios **con soluciones** · Autoevaluación **con respuestas** · Checklist (explicar / hacer / demostrar) · Criterio de avance · Tiempo estimado · Fuentes y licencia.
3. **Progresión**: nada de herramientas antes del ensamblador; cada arquitectura empieza por registros/ABI/instrucciones; anti-cheat después del reversing guiado; kernel, malware y capstone al final.
4. **Numeración intocable**: 00–13 con 08.1/08.2 y 11.1–11.3. Si hay que renumerar, se hace de mayor a menor y se corrigen **todas** las referencias cruzadas (grep de `módulo NN`, tablas y prerrequisitos).
5. **Castellano**: sigue `docs/anexos/glosario.md`. `stack` → pila; `heap`, `exploit`, `shellcode`, `hook` se mantienen. Primera aparición: «pila (stack)».
6. **Sin HTML ni admonitions** (`!!!`, `<div>`): GitBook no los renderiza igual. Los avisos van en cita (`> **Aviso:** …`).
7. **Código literal**: comandos, rutas, nombres de registros y APIs no se traducen ni se "arreglan".
8. **Cada laboratorio** debe poder ejecutarse en las VMs descritas en el módulo 00, y ser legal por construcción.

## 5. Licencias y atribución

- Solo se traduce o adapta lo que la licencia permite: CC BY, BY-SA, BY-NC*, Apache-2.0, MIT, Unlicense.
- **No** se traduce ni se copia: obras **sin licencia** (R16) ni **propietarias** (NetAcad, Stallings, JavaRush, Cybrary). Ahí: enlace + resumen con palabras propias + cita breve.
- Cada página adaptada empieza con:

  ```
  > **Adaptación al castellano.** Original: «Título», de Autor (enlace),
  > bajo licencia CC BY 4.0 (enlace). Traducción y adaptación: [nombre], año.
  > Cambios: … Esta adaptación se distribuye bajo CC BY-NC-SA 4.0.
  ```

- Material Apache-2.0: conservar `NOTICE` y declarar cambios. BSD-3 no comercial (R02): conservar copyright de LLNS y la cláusula de no endoso.
- El detalle vive en `docs/anexos/politica-de-traduccion.md`, `plan-de-traduccion.md`, `licencias-y-traduccion.md` y `fuentes-licencias.md`. Si cambia una licencia, se actualizan esas páginas **y** la auditoría.

## 6. Doble publicación (MkDocs + GitBook)

- `mkdocs.yml` define `docs_dir: docs` y el `nav` en castellano.
- `docs/SUMMARY.md` debe ser **espejo exacto** del `nav` (títulos y rutas, mismo orden). `check_nav.py` lo verifica y falla si divergen.
- `not_in_nav: /SUMMARY.md` evita el aviso de página fuera de nav con `--strict`. No quitar.
- `gitbook-docs.yaml` declara **un** sitio con **un** espacio (`key: curso`, `content.directory: ./docs`). Los `key` son permanentes: no cambiarlos una vez sincronizado.
- `.gitbook.yaml` vive en `docs/` con `root: ./`, que es el directorio del espacio mapeado. No devolverlo a la raíz.
- Un archivo nuevo en `docs/` **siempre** entra en `nav` **y** en `SUMMARY.md`, o no se crea.

## 7. Git

- Rama única: **`master`** (es la rama por defecto y la que GitBook sincroniza). No crear `main`.
- Mensajes de commit en castellano, imperativos y sin punto final: `Contenido: módulos 06 y 07`, `Fix: enlace roto en anexos`.
- No se commitean `site/`, `.venv/` ni secretos. El `.gitignore` ya los cubre.
- **GitBook empuja commits propios** a `master` (`GITBOOK-SITE: Changes to …`). Antes de empujar, `git pull --rebase`; no reescribir ni revertir esos commits.
- `gitbook-docs.yaml` lo mantiene GitBook: puede quitar comentarios y reordenar claves. No pelearse con él.
- No reescribir historia ni forzar push sin permiso.

## 8. Seguridad y ética (bloqueante)

- Nada de instrucciones para atacar sistemas de terceros, eludir anti-cheats/EDR/DRM en producción o distribuir cheats.
- Lo ofensivo se practica **contra binarios propios**, en VM aislada, y se entrega **junto a la defensa** que lo neutraliza.
- No alojar muestras de malware ni enlaces de descarga: se citan por hash.
- Si una petición cruza esta línea, se rechaza y se ofrece la alternativa legal (mismo concepto, entorno propio, con parche o detección).

## 9. Checklist antes de dar algo por terminado

- [ ] `python scripts/check_nav.py` → OK
- [ ] Fences de código equilibrados (abrir/cerrar)
- [ ] Enlaces relativos correctos y sin rutas absolutas
- [ ] Página en `nav` y en `SUMMARY.md`
- [ ] Atribución y licencia si hay material adaptado
- [ ] Sin datos inventados; lo dudoso marcado `PENDIENTE DE VERIFICAR`
- [ ] Laboratorio ejecutable y legal
- [ ] Commit empujado a `master`

## 10. Estado actual y pendientes

- Contenido completo: **núcleo 00–13, taller T0, capstone, pistas P1–P7 y talleres T1–T3**.
- Traducciones publicadas: R24 (registros RISC-V, CC BY 4.0) y RP2350 cap. 8 (Apache-2.0). Pendiente el resto del Nivel 1.
- Pendientes de verificar: licencia de R08 (freeCodeCamp), licencia por curso de OST2 y precios orientativos de la pista P7.
- R06 (Jorgensen) confirmada como CC BY-NC-SA 4.0: traducible con atribución.
- El sitio **no se ha construido con `mkdocs build --strict`** en el contenedor de desarrollo (sin acceso a PyPI); sí se valida con `check_nav.py`. El workflow de GitHub Actions ejecuta el build real.

## Reglas de escritura (v2, walkthrough)

Toda página de concepto es un **walkthrough** sobre un binario que el lector ejecuta:

- Estructura obligatoria: `## Paso N — …` consecutivos (mínimo 5), cada uno con un bloque de comandos, `**Qué deberías ver.**` con la salida real en bloque `text`, lectura de esa salida, experimento y `**Checkpoint.**`.
- Secciones obligatorias: `## Ejercicios`, `## Respuestas a los checkpoints`, `## Para profundizar`, `## Fuentes`.
- Prohibido escribir «se explica en el módulo X», «como vimos», «en resumen» o equivalentes: si un término aparece, se define ahí mismo.
- Párrafos de 4 frases como máximo; una idea por párrafo; máximo 2 tablas y 2 avisos por página.
- Longitud: 1.800–3.500 palabras por página de concepto; 450–800 por portada de módulo.
- Las traducciones no viven en `docs/traducciones/`: se integran en la página del módulo con un bloque `> **Procedencia.**` al pie.
- Antes de cada commit de contenido: `python3 scripts/check_docs.py <páginas>` → `N OK · 0 con fallos`.
- Navegación: nunca editar `nav:` ni `SUMMARY.md` a mano; ejecutar `python3 scripts/sync_nav.py`.
