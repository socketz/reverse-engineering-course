#!/usr/bin/env python3
"""Convierte el Markdown dentro de los checkpoints a HTML.

GitBook renderiza <details> de forma nativa, pero MkDocs (python-markdown)
no procesa Markdown dentro de HTML sin md_in_html y en la práctica lo escapa.
Para que la respuesta se vea igual en los dos sitios, se escribe ya en HTML.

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
    r"(<details class=\"checkpoint\">\n<summary>[^\n]*</summary>\n\n)(.*?)(\n\n</details>)",
    re.S,
)


def inline(texto: str) -> str:
    # enlaces antes que nada
    texto = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>',
        texto,
    )
    trozos = re.split(r"(`[^`]+`)", texto)
    salida = []
    for i, t in enumerate(trozos):
        if t.startswith("`") and t.endswith("`"):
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
        if cuerpo.startswith("<"):
            return m.group(0)
        return m.group(1) + inline(cuerpo) + m.group(3)

    return BLOQUE.sub(repl, texto)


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
    print(f"paginas con respuestas en HTML: {cambiados}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
