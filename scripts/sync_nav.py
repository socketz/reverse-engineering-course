#!/usr/bin/env python3
"""Genera docs/SUMMARY.md y el bloque nav de mkdocs.yml desde el árbol de docs/.

Una sola fuente de verdad: los ficheros. Ambos índices se emiten de la misma
lista, así que no pueden divergir. Uso:

    python3 scripts/sync_nav.py

Sale con código 1 si algún Markdown no empieza por H1.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
MKDOCS = ROOT / "mkdocs.yml"
SUMMARY = DOCS / "SUMMARY.md"

TOP = [
    (DOCS / "index.md", "Inicio"),
    (DOCS / "como-usar.md", "Cómo usar el curso"),
    (DOCS / "ruta-de-aprendizaje.md", "Ruta de aprendizaje"),
]

MODULES = [
    "00-nivelacion", "01-binarios", "02-x86-64", "03-arm-aarch64",
    "04-sistemas-operativos", "05-lenguajes", "06-herramientas",
    "07-reversing-guiado", "08-1-android", "08-2-assets", "09-game-hacking",
    "10-integridad", "11-1-ofuscacion", "11-2-criptografia", "11-3-protocolos",
    "12-kernel", "13-malware-diffing", "taller-t0", "capstone",
]

GROUPS = [
    ("Núcleo", MODULES),
    ("Laboratorio", ["labs"]),
    ("Pistas de especialización", ["pistas"]),
    ("Talleres", ["talleres"]),
    ("Anexos", ["anexos"]),
    ("Traducciones", ["traducciones"]),
    ("Otros", None),
]


def h1(path: Path) -> str:
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    raise SystemExit(f"sin H1: {path.relative_to(ROOT)}")


def module_tag(dirname: str) -> str:
    if dirname == "capstone":
        return "Capstone"
    if dirname == "taller-t0":
        return "T0"
    m = re.match(r"(\d{2})-(\d)", dirname)
    if m:
        return f"{m.group(1)}.{m.group(2)}"
    m = re.match(r"(\d{2})", dirname)
    return m.group(1) if m else dirname


def strip_number(title: str) -> str:
    return re.sub(r"^\d{2}(\.\d)?\s*[—–-]\s*", "", title).strip()


def emit(entries: list[tuple[int, str, str]]) -> str:
    """entries: (nivel, título, ruta o ''). Devuelve SUMMARY.md."""
    out = ["# Summary", ""]
    for level, title, path in entries:
        if level == 0:
            out.append(f"* [{title}]({path})")
            out.append("")
        elif level == 1:
            out.append(f"## {title}")
            out.append("")
        else:
            out.append(f"* [{title}]({path})")
    return "\n".join(out).rstrip() + "\n"


def emit_nav(entries: list[tuple[int, str, str]]) -> list[str]:
    lines = ["nav:"]
    for level, title, path in entries:
        if level == 0:
            lines.append(f'  - "{title}": {path}')
        elif level == 1:
            lines.append(f'  - "{title}":')
        else:
            lines.append(f'      - "{title}": {path}')
    return lines


def build() -> list[tuple[int, str, str]]:
    entries: list[tuple[int, str, str]] = []
    for path, label in TOP:
        if path.exists():
            entries.append((0, label, path.relative_to(DOCS).as_posix()))

    for group, dirs in GROUPS:
        base = DOCS if dirs is None else DOCS
        names = dirs if dirs is not None else [
            d.name for d in sorted(DOCS.iterdir())
            if d.is_dir() and d.name not in {m for _, ms in GROUPS if ms for m in ms}
            and not d.name.startswith(".") and d.name != "assets"
        ]
        names = [n for n in names if (base / n).is_dir()]
        if not names:
            continue
        group_entries: list[tuple[int, str, str]] = []
        for name in names:
            d = base / name
            tag = module_tag(name) if dirs is not None else name
            index = d / "index.md"
            pages = [p for p in sorted(d.rglob("*.md")) if p != index]
            if index.exists():
                title = strip_number(h1(index))
                group_entries.append((2, f"{tag} · {title}", index.relative_to(DOCS).as_posix()))
            for p in pages:
                group_entries.append((2, f"{tag} · {h1(p)}", p.relative_to(DOCS).as_posix()))
        if group_entries:
            entries.append((1, group, ""))
            entries.extend(group_entries)
    return entries


def main() -> int:
    missing = [
        p for p in DOCS.rglob("*.md")
        if p.name != "SUMMARY.md"
        and not any(l.startswith("# ") for l in p.read_text(encoding="utf-8").splitlines()[:5])
    ]
    if missing:
        for p in missing:
            print(f"sin H1: {p.relative_to(ROOT)}")
        return 1

    entries = build()
    SUMMARY.write_text(emit(entries), encoding="utf-8")

    mk = MKDOCS.read_text(encoding="utf-8")
    if "# >>> nav" not in mk or "# <<< nav" not in mk:
        print("mkdocs.yml no tiene los marcadores '# >>> nav' / '# <<< nav'")
        return 1
    block = "# >>> nav\n" + "\n".join(emit_nav(entries)) + "\n# <<< nav"
    mk = re.sub(r"# >>> nav.*?# <<< nav", block, mk, flags=re.S)
    MKDOCS.write_text(mk, encoding="utf-8")

    pages = sum(1 for lvl, _, path in entries if path)
    print(f"nav: {pages} páginas · SUMMARY: {pages} entradas · grupos: {sum(1 for l, _, _ in entries if l == 1)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
