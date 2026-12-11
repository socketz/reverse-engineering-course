# Reverse Engineering en castellano

Curso gratuito y en abierto para formarse como **reverse engineer**, de los fundamentos de los binarios al kernel, el malware y el exploit development. Sin ataduras a un sector: sirve para seguridad de producto, análisis de malware, investigación de vulnerabilidades, respuesta a incidentes o integridad de sistemas.

[![Licencia: CC BY-NC-SA 4.0](https://img.shields.io/badge/contenido-CC%20BY--NC--SA%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-nc-sa/4.0/)
[![Código: MIT](https://img.shields.io/badge/c%C3%B3digo-MIT-blue.svg)](LICENSE-CODE)
[![Docs: MkDocs Material](https://img.shields.io/badge/docs-MkDocs%20Material-526CFE.svg)](https://squidfunk.github.io/mkdocs-material/)
[![GitBook compatible](https://img.shields.io/badge/GitBook-compatible-7B61FF.svg)](https://gitbook.com)
[![Python 3.12](https://img.shields.io/badge/python-3.12-3776AB.svg)](https://www.python.org/)

## Qué es

- **Núcleo de 362 h** en 17 bloques: binarios, x86/x64, ARM/AArch64, sistemas operativos, lenguajes, herramientas, reversing guiado, Android, assets, anti-cheat, ofuscación, criptografía, protocolos, kernel y malware con patch diffing.
- **Taller T0** de explotación de binarios propios (16 h) y **capstone** con rúbrica (40 h).
- **Siete pistas** de especialización en catálogo abierto: defensa/anti-cheat, exploit development, red team, plataformas, automatización e IA, ingeniería de seguridad y hardware.
- **Todo en castellano**, traduciendo lo que la licencia permite y resumiendo lo que no.
- **Todo legal por construcción**: VMs con snapshot, binarios propios, crackmes, CTF, juegos open source y parches públicos.

## Estado

| Parte | Estado |
|---|---|
| Auditoría de recursos (27) | ✅ |
| Diseño curricular | ✅ |
| Sitio y repositorio | ✅ |
| Contenido de módulos | ✅ núcleo, pistas y talleres |
| Traducciones | 🚧 2 páginas del Nivel 1 |

## Estructura del repositorio

```
reverse-engineering-course/
├── .github/workflows/deploy.yml   # build + publicación en GitHub Pages
├── gitbook-docs.yaml              # sitio GitBook: un espacio → ./docs
├── AGENTS.md                      # instrucciones para agentes LLM
├── CLAUDE.md                      # puntero a AGENTS.md para Claude Code
├── .gitignore
├── LICENSE                        # CC BY-NC-SA 4.0 (contenido)
├── LICENSE-CODE                   # MIT (código y scripts)
├── README.md
├── mkdocs.yml                     # sitio MkDocs Material + nav en castellano
├── requirements.txt
├── docs/
│   ├── .gitbook.yaml              # configuración del espacio (root: ./)
│   ├── SUMMARY.md                 # índice de GitBook (espejo del nav)
│   ├── index.md                   # portada
│   ├── como-usar.md
│   ├── ruta-de-aprendizaje.md
│   ├── 00-nivelacion/ … 13-malware-diffing/
│   ├── taller-t0/ · capstone/
│   ├── pistas/                    # p1 … p7
│   ├── talleres/                  # t1 … t3
│   ├── anexos/                    # glosario, licencias, ética, plantillas
│   ├── labs/                      # convenciones de laboratorio
│   └── assets/                    # imágenes, diagramas, descargas
└── scripts/
    └── check_nav.py               # nav ↔ SUMMARY + enlaces internos
```

## Servir en local

Requisitos: Python 3.10+ (probado con 3.12).

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

mkdocs serve                     # http://127.0.0.1:8000
mkdocs build --strict            # genera site/ y falla con cualquier aviso
```

Comprobación de navegación y enlaces (la misma que corre en CI):

```bash
python scripts/check_nav.py
```

## Publicar en GitHub Pages

1. Crea el repositorio en GitHub y sube el contenido:

   ```bash
   git init
   git add .
   git commit -m "Curso de reverse engineering: estructura inicial"
   git branch -M master
   git remote add origin git@github.com:USUARIO/reverse-engineering-course.git
   git push -u origin main
   ```

2. La rama por defecto es **`master`**; el workflow se dispara con cada push a ella (`workflow_dispatch` también permite lanzarlo a mano).
3. En GitHub: **Settings → Pages → Build and deployment → Source: GitHub Actions**.
4. La URL queda en `https://socketz.github.io/reverse-engineering-course/`. Si cambias de cuenta, actualiza `site_url`, `repo_url` y `edit_uri` en `mkdocs.yml`.

Alternativa manual, sin Actions:

```bash
mkdocs gh-deploy --clean        # publica en la rama gh-pages
```

> Las actions usan las versiones mayores estables documentadas: `checkout@v4`, `setup-python@v5`, `configure-pages@v5`, `upload-pages-artifact@v4`, `deploy-pages@v4`. `requirements.txt` no fija una versión exacta de `mkdocs-material` para que el despliegue no dependa de que una versión concreta siga publicada.

## Importar en GitBook.com

GitBook lee el repositorio directamente, sin duplicar contenido:

1. En GitBook, crea un espacio y elige **Git Sync → GitHub**.
2. Autoriza la app y selecciona este repositorio y la rama `main`.
3. GitBook detecta `gitbook-docs.yaml` (un espacio, `content.directory: ./docs`) y, dentro de `docs/`, `.gitbook.yaml` con `root: ./`, `index.md` como portada y `SUMMARY.md` como índice.
4. Comprueba que la navegación coincide: `SUMMARY.md` es espejo exacto del `nav` de `mkdocs.yml`.
5. Revisa el render: no hay HTML embebido ni admonitions de MkDocs; los avisos son citas (`>`), que GitBook muestra como blockquote.

Notas de compatibilidad:

- `not_in_nav` de `mkdocs.yml` es solo para MkDocs; GitBook ignora ese archivo.
- Los bloques de código y las tablas se renderizan en ambos.
- Si GitBook no encuentra `SUMMARY.md`, infiere la navegación de las carpetas: no es lo que queremos, así que el archivo debe existir siempre.

## Licencia

- **Contenido**: [CC BY-NC-SA 4.0](LICENSE). Se puede estudiar, copiar, adaptar y compartir sin venderlo, citando autoría y manteniendo la misma licencia.
- **Código y scripts**: [MIT](LICENSE-CODE).
- **Recursos de terceros**: conservan su licencia original. La lista completa, con qué se puede traducir y qué no, está en [`docs/anexos/fuentes-licencias.md`](docs/anexos/fuentes-licencias.md).

## Uso ético

Este curso **no** enseña a eludir anti-cheats, EDR o DRM en producción, ni a atacar sistemas ajenos. Todo lo ofensivo se practica contra binarios propios, en una VM aislada, y se entrega junto a la defensa que lo neutraliza.

Antes de ejecutar cualquier laboratorio: [`docs/anexos/uso-etico.md`](docs/anexos/uso-etico.md) y [`docs/anexos/marco-legal.md`](docs/anexos/marco-legal.md).

## Contribuir

- **Issues**: comando exacto, salida y versión de la herramienta.
- **Contenido**: respeta la [política de traducción](docs/anexos/politica-de-traduccion.md), el [glosario](docs/anexos/glosario.md) y la atribución de fuentes.
- **Nada de material con copyright**: si no se puede traducir, se cita y se resume.
