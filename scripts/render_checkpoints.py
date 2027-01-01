#!/usr/bin/env python3
"""Normaliza el HTML de los checkpoints (idempotente).

GitBook renderiza <details> de forma nativa, pero MkDocs (python-markdown)
escapa el Markdown que haya dentro de un bloque HTML. Por eso la respuesta se
escribe ya en HTML (<code>, <strong>, <a>).

El script acepta el cuerpo tal como esté (Markdown, HTML o HTML escapado
varias veces), lo devuelve a Markdown y lo vuelve a escribir en HTML una sola
vez. Asi se puede ejecutar tantas veces como haga falta sin acumular &amp;.

Uso: python3 scripts/render_checkpoints.py [--dry]
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

BLOQUE = re.compile(
    r'(<details class="checkpoint">\n<summary>[^\n]*</summary>\n\n)(.*?)(\n\n</details>)',
    re.S,
)


def desescapar(texto: str) -> str:
    """Deshace tantas capas de escape como haya (hasta 12)."""
    for _ in range(12):
        nuevo = html.unescape(texto)
        if nuevo == texto:
            break
        texto = nuevo
    return texto


def a_markdown(texto: str) -> str:
    """Devuelve las etiquetas que genera este script a su Markdown original."""
    texto = re.sub(r"<code[^>]*>(.*?)</code>", lambda m: "`" + html.unescape(m.group(1)) + "`", texto, flags=re.S)
    texto = re.sub(r'<a href="([^"]+)">(.*?)</a>', r"[\2](\1)", texto, flags=re.S)
    texto = re.sub(r"<strong>(.*?)</strong>", r"**\1**", texto, flags=re.S)
    texto = re.sub(r"<em>(.*?)</em>", r"*\1*", texto, flags=re.S)
    return html.unescape(texto)


def inline(md: str) -> str:
    md = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>',
        md,
    )
    trozos = re.split(r"(`[^`]+`)", md)
    salida = []
    for t in trozos:
        if t.startswith("`") and t.endswith("`") and len(t) > 1:
            salida.append("<code>" + html.escape(t[1:-1]) + "</code>")
        else:
            t = html.escape(t)
            t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
            t = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", t)
            salida.append(t)
    return "".join(salida)


def procesar(texto: str) -> str:
    def repl(m: re.Match) -> str:
        cuerpo = m.group(2).strip()
        return m.group(1) + inline(a_markdown(desescapar(cuerpo))) + m.group(3)

    texto = BLOQUE.sub(repl, texto)

    def sumario(m: re.Match) -> str:
        cuerpo = re.sub(
            r"`([^`]+)`",
            lambda k: "<code>" + html.escape(k.group(1)) + "</code>",
            m.group(1),
        )
        return "<summary>" + cuerpo + "</summary>"

    texto = re.sub(r"<summary>(.*?)</summary>", sumario, texto)
    return re.sub(r"</details>\n(?=## )", "</details>\n\n", texto)


def main() -> int:
    dry = "--dry" in sys.argv
    cambiados = 0
    for p in sorted(DOCS.rglob("*.md")):
        t = p.read_text(encoding="utf-8")
        if 'details class="checkpoint"' not in t:
            continue
        nuevo = procesar(t)
        if nuevo != t:
            cambiados += 1
            if not dry:
                p.write_text(nuevo, encoding="utf-8")
    print(f"paginas normalizadas: {cambiados}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
