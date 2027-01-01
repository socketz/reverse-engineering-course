#!/usr/bin/env python3
"""Genera el banco de checkpoints para el cuestionario interactivo.

Recorre docs/ y exporta cada <details class="checkpoint"> con su pregunta
(el <summary>) y su respuesta (el cuerpo). El resultado es
docs/assets/interactivo/preguntas.json.

Uso: python3 scripts/exportar_checkpoints.py
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
SALIDA = DOCS / "assets" / "interactivo" / "preguntas.json"

BLOQUE = re.compile(
    r'<details class="checkpoint">\s*\n<summary>Checkpoint:\s*(.*?)</summary>\s*\n(.*?)\n</details>',
    re.S,
)


def limpio(texto: str) -> str:
    texto = re.sub(r"<[^>]+>", "", texto)
    texto = html.unescape(texto)
    return re.sub(r"\s+", " ", texto).strip()


def main() -> int:
    paginas = []
    total = 0
    for p in sorted(DOCS.rglob("*.md")):
        t = p.read_text(encoding="utf-8")
        if 'details class="checkpoint"' not in t:
            continue
        rel = p.relative_to(DOCS).as_posix()
        titulo = t.splitlines()[0].lstrip("# ").strip()
        items = []
        for i, m in enumerate(BLOQUE.finditer(t), 1):
            items.append({
                "id": f"{rel}#{i}",
                "pregunta": limpio(m.group(1)),
                "respuesta": limpio(m.group(2)),
            })
        if not items:
            continue
        total += len(items)
        paginas.append({
            "id": rel[:-3].replace("/", "--"),
            "ruta": "/" + rel[:-3] + "/",
            "titulo": titulo,
            "items": items,
        })
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(
        json.dumps({"total": total, "paginas": paginas}, ensure_ascii=False, indent=1),
        encoding="utf-8",
    )
    print(f"paginas={len(paginas)} checkpoints={total} -> {SALIDA.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
