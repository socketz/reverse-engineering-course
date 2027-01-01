#!/usr/bin/env python3
"""Valida las páginas del curso.

Tres modos según la ruta:
  * portada (index.md): 450+ palabras, 3+ secciones, sin muletillas.
  * página de concepto: 1.800+ palabras, 5+ pasos consecutivos, cada paso con
    salida esperada y checkpoint, secciones obligatorias, párrafos de <= 4 frases.
  * referencia (anexos/, labs/, traducciones/) y stubs: solo comprobaciones básicas.

Uso:
    python3 scripts/check_docs.py [ruta.md ...]

Sin argumentos revisa todo docs/. Sale con 1 si algo falla.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

FORBIDDEN = [
    "se profundiza en el módulo", "se explica en el módulo", "se trata en el módulo",
    "en el módulo", "como vimos", "en resumen", "es importante destacar",
    "cabe mencionar", "a continuación veremos", "proporciona una visión general",
]
REQUIRED = ("## Ejercicios", "## Para profundizar", "## Fuentes")


def sentences(text: str) -> int:
    return len(re.findall(r"[.!?](?:\s|$)", text))


TOP = {"index.md", "como-usar.md", "ruta-de-aprendizaje.md"}


def is_reference(path: Path) -> bool:
    try:
        rel = path.resolve().relative_to(DOCS.resolve()).as_posix()
    except ValueError:
        rel = path.as_posix()
    if rel in TOP:
        return True
    return rel.startswith(("anexos/", "labs/", "traducciones/", "pistas/", "talleres/"))


def check(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    low = text.lower()
    errs: list[str] = []

    if "<!-- stub -->" in text:
        has_h1 = any(l.startswith("# ") for l in text.splitlines())
        if not has_h1 or "](" not in text:
            errs.append("stub sin H1 o sin enlace")
        return errs

    if not text.startswith("# "):
        errs.append("no empieza por H1")
    if text.count("```") % 2:
        errs.append("bloque de código sin cerrar")
    if "<div" in low or "<span" in low:
        errs.append("HTML embebido")
    if "!!!" in text:
        errs.append("admonition de MkDocs (GitBook no la renderiza)")
    if len(re.findall(r"^> \*\*Aviso", text, re.M)) > 2:
        errs.append("más de 2 avisos en la página")

    words = len(re.findall(r"\w+", text))
    is_index = path.name == "index.md"

    if is_reference(path):
        try:
            rel = path.resolve().relative_to(DOCS.resolve()).as_posix()
        except ValueError:
            rel = path.as_posix()
        if rel.startswith("anexos/plantillas/"):
            floor = 40
        elif rel in TOP:
            floor = 400
        else:
            floor = 150
        if words < floor:
            errs.append(f"{words} palabras, mínimo {floor} en referencia")
        return errs

    if is_index:
        if words < 450:
            errs.append(f"{words} palabras, mínimo 450 en portada")
        if len(re.findall(r"^## ", text, re.M)) < 3:
            errs.append("portada con menos de 3 secciones")
        return errs

    if words < 1800:
        errs.append(f"{words} palabras, mínimo 1800")
    if not re.search(r"^\*\*Nivel:\*\*", text, re.M):
        errs.append("falta la línea **Nivel:** … **Duración:** … **Prerrequisitos:** …")

    for bad in FORBIDDEN:
        if bad in low:
            errs.append(f"referencia diferida o muletilla: «{bad}»")
    for req in REQUIRED:
        if req not in text:
            errs.append(f"falta «{req}»")

    pasos = re.findall(r"^## Paso (\d+) — .+$", text, re.M)
    if len(pasos) < 5:
        errs.append(f"{len(pasos)} pasos, mínimo 5")
    if pasos and pasos != [str(i) for i in range(1, len(pasos) + 1)]:
        errs.append(f"pasos no consecutivos: {pasos}")
    for n, block in enumerate(re.split(r"^## Paso \d+ — ", text, flags=re.M)[1:], 1):
        if "```text" not in block:
            errs.append(f"paso {n}: falta la salida en bloque ```text")
        if "**Qué deberías ver.**" not in block:
            errs.append(f"paso {n}: falta «**Qué deberías ver.**»")
        if '<details class="checkpoint">' not in block:
            errs.append(f"paso {n}: falta el checkpoint desplegable")
        if "**Checkpoint.**" in text:
            errs.append("queda algún «**Checkpoint.**» sin convertir")

    in_code = False
    for par in re.split(r"\n\s*\n", text):
        if par.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code or par.lstrip().startswith(("#", "|", ">", "-", "*", "1.")):
            continue
        if sentences(par) > 4:
            errs.append(f"párrafo de {sentences(par)} frases: «{par.strip()[:50]}…»")
    return errs


def main() -> int:
    targets: list[Path] = []
    for a in sys.argv[1:]:
        pa = Path(a)
        targets.extend(sorted(pa.rglob("*.md")) if pa.is_dir() else [pa])
    if not targets:
        targets = sorted(DOCS.rglob("*.md"))
    targets = [p for p in targets if p.name != "SUMMARY.md"]
    bad = 0
    for p in targets:
        errs = check(p)
        if errs:
            bad += 1
            print(f"FALLO {p}")
            for e in errs:
                print(f"  - {e}")
    print(f"{len(targets) - bad} OK · {bad} con fallos")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
