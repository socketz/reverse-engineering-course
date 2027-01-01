#!/usr/bin/env python3
"""Convierte los checkpoints al formato desplegable con la respuesta al lado.

Antes:
    **Checkpoint.** ¿Pregunta?

    ## Respuestas a los checkpoints

    1. Respuesta.

Después:
    <details class="checkpoint">
    <summary>Checkpoint: ¿Pregunta?</summary>

    Respuesta.

    </details>

Así la respuesta se revela en GitBook (bloque Expandable) y en MkDocs
(`<details>`), sin tener que saltar al final de la página.

Uso: python3 scripts/convertir_checkpoints.py [--dry] [ruta.md ...]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

HEAD = "## Respuestas a los checkpoints"
END = re.compile(r"^## ", re.M)


def respuestas(seccion: str) -> list[str]:
    cuerpo = seccion.split("\n", 1)[1]
    salida: list[str] = []
    actual: list[str] = []
    for line in cuerpo.splitlines():
        if re.match(r"^\d+\. ", line):
            if actual:
                salida.append(" ".join(actual).strip())
            actual = [line.split(". ", 1)[1]]
        elif line.strip():
            actual.append(line.strip())
    if actual:
        salida.append(" ".join(actual).strip())
    return salida


def convertir(text: str) -> tuple[str, str | None]:
    m = re.search(r"^" + re.escape(HEAD) + r"\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m:
        return text, None
    ans = respuestas(text[m.start():m.end()])
    pregs = re.findall(r"^\*\*Checkpoint\.\*\*\s*(.+)$", text[:m.start()], re.M)
    if len(ans) != len(pregs):
        return text, f"{len(pregs)} checkpoints y {len(ans)} respuestas"
    it = iter(ans)

    def repl(mo: re.Match) -> str:
        return (
            '<details class="checkpoint">\n'
            f"<summary>Checkpoint: {mo.group(1).strip().removesuffix('**').strip()}</summary>\n\n"
            f"{next(it)}\n\n"
            "</details>"
        )

    pre, post = text[:m.start()], text[m.end():]
    nuevo = re.sub(r"^\*\*Checkpoint\.\*\*\s*(.+)$", repl, pre, flags=re.M)
    nuevo = nuevo.rstrip("\n") + "\n\n" + post.lstrip("\n")
    nuevo = re.sub(r"\n{3,}", "\n\n", nuevo)
    return nuevo, None


def main() -> int:
    args = [a for a in sys.argv[1:] if a != "--dry"]
    dry = "--dry" in sys.argv
    rutas: list[Path] = []
    for a in args:
        p = Path(a)
        rutas.extend(sorted(p.rglob("*.md")) if p.is_dir() else [p])
    if not rutas:
        rutas = sorted(DOCS.rglob("*.md"))
    malos = 0
    for p in rutas:
        t = p.read_text(encoding="utf-8")
        if HEAD not in t:
            continue
        nuevo, err = convertir(t)
        if err:
            print(f"SALTADO {p}: {err}")
            malos += 1
            continue
        if nuevo != t and not dry:
            p.write_text(nuevo, encoding="utf-8")
    print("conversion terminada", "(dry)" if dry else "", f"· saltados {malos}")
    return 1 if malos else 0


if __name__ == "__main__":
    raise SystemExit(main())
