#!/usr/bin/env python3
"""Genera docs/SUMMARY.md y el bloque nav de mkdocs.yml desde el árbol de docs/.

Jerarquía de tres niveles:
    grupo (Núcleo, Anexos…)
      módulo (02 · Arquitectura x86/x64)
        páginas (01 · Registros y flags)

MkDocs usa `navigation.indexes`: el primer hijo de un módulo es su index.md, así
que el título del módulo abre la portada. GitBook usa la lista anidada de
SUMMARY.md.

Uso: python3 scripts/sync_nav.py
Sale con código 1 si algún Markdown no tiene H1.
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
]

# (nivel, título, ruta) ; nivel 1 = grupo, 2 = módulo, 3 = página
Entry = tuple[int, str, str]


def h1(path: Path) -> str:
    for line in path.read_text(encoding="utf-8").splitlines()[:5]:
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


def short(title: str) -> str:
    """Título corto para el menú: lo que va antes de los dos puntos."""
    head = title.split(":")[0].strip()
    return head if 0 < len(head) <= 60 else title[:60].rstrip()


def module_title(d: Path) -> str:
    fixed = {"capstone": "Capstone", "taller-t0": "Taller T0"}
    if d.name in fixed:
        return fixed[d.name]
    index = d / "index.md"
    if index.exists():
        name = re.sub(r"^\d{2}(\.\d)?\s*[—–-]\s*", "", h1(index)).strip()
    else:
        name = d.name.replace("-", " ").capitalize()
    return name


def pages_of(d: Path) -> list[Path]:
    index = d / "index.md"
    out = [index] if index.exists() else []
    return out + [p for p in sorted(d.glob("*.md")) if p != index and p.name != "SUMMARY.md"]


def page_label(p: Path, module: bool) -> str:
    m = re.match(r"^(\d{2})-", p.name)
    num = f"{m.group(1)} · " if m else ""
    return num + short(h1(p))


def build() -> list[Entry]:
    entries: list[Entry] = []
    for path, label in TOP:
        if path.exists():
            entries.append((0, label, path.relative_to(DOCS).as_posix()))

    for group, names in GROUPS:
        group_entries: list[Entry] = []
        for name in names:
            d = DOCS / name
            if not d.is_dir():
                continue
            if name in MODULES and (d / "index.md").exists():
                tag = module_tag(name)
                idx = (d / "index.md").relative_to(DOCS).as_posix()
                title = module_title(d)
                label = title if title.startswith(tag) else f"{tag} · {title}"
                group_entries.append((2, label, idx))
                for p in pages_of(d):
                    child = "Portada" if p.name == "index.md" else page_label(p, True)
                    group_entries.append((3, child, p.relative_to(DOCS).as_posix()))
                continue

            # Índice del grupo primero (si existe).
            loose = sorted(d.glob("*.md"),
                           key=lambda x: (x.name not in {"index.md", "README.md"}, x.name))
            for p in loose:
                label = "Índice" if p.name in {"index.md", "README.md"} else short(h1(p))
                group_entries.append((2, label, p.relative_to(DOCS).as_posix()))

            # Subdirectorios: con index.md son módulos; sin él, páginas sueltas.
            for sub in sorted(x for x in d.iterdir() if x.is_dir()):
                if (sub / "index.md").exists():
                    idx = (sub / "index.md").relative_to(DOCS).as_posix()
                    group_entries.append((2, module_title(sub), idx))
                    for p in pages_of(sub):
                        child = "Portada" if p.name == "index.md" else page_label(p, False)
                        group_entries.append((3, child, p.relative_to(DOCS).as_posix()))
                else:
                    for p in sorted(sub.rglob("*.md")):
                        group_entries.append((2, short(h1(p)), p.relative_to(DOCS).as_posix()))
        if group_entries:
            entries.append((1, group, ""))
            entries.extend(group_entries)
    return entries


def emit_summary(entries: list[Entry]) -> str:
    out = ["# Summary", ""]
    module_index = ""
    for level, title, path in entries:
        if level == 0:
            module_index = ""
            out += [f"* [{title}]({path})", ""]
        elif level == 1:
            module_index = ""
            out += [f"## {title}", ""]
        elif level == 2:
            module_index = path
            out.append(f"* [{title}]({path})")
        elif path != module_index:
            out.append(f"  * [{title}]({path})")
    return "\n".join(out).rstrip() + "\n"


def emit_nav(entries: list[Entry]) -> list[str]:
    lines = ["nav:"]
    for i, (level, title, path) in enumerate(entries):
        nxt = entries[i + 1][0] if i + 1 < len(entries) else 0
        if level == 0:
            lines.append(f'  - "{title}": {path}')
        elif level == 1:
            lines.append(f'  - "{title}":')
        elif level == 2:
            if nxt == 3:  # módulo con páginas: sección
                lines.append(f'      - "{title}":')
            else:         # página suelta del grupo: enlace
                lines.append(f'      - "{title}": {path}')
        else:
            lines.append(f'          - "{title}": {path}')
    return lines


def main() -> int:
    missing = [
        p for p in DOCS.rglob("*.md")
        if p.name != "SUMMARY.md" and not any(l.startswith("# ") for l in
                                              p.read_text(encoding="utf-8").splitlines()[:5])
    ]
    if missing:
        for p in missing:
            print(f"sin H1: {p.relative_to(ROOT)}")
        return 1

    entries = build()
    SUMMARY.write_text(emit_summary(entries), encoding="utf-8")

    mk = MKDOCS.read_text(encoding="utf-8")
    if "# >>> nav" not in mk or "# <<< nav" not in mk:
        print("mkdocs.yml no tiene los marcadores '# >>> nav' / '# <<< nav'")
        return 1
    block = "# >>> nav\n" + "\n".join(emit_nav(entries)) + "\n# <<< nav"
    mk = re.sub(r"# >>> nav.*?# <<< nav", block, mk, flags=re.S)
    MKDOCS.write_text(mk, encoding="utf-8")

    pages = len({path for _, _, path in entries if path})
    modules = sum(1 for i, (lvl, _, _) in enumerate(entries)
                  if lvl == 2 and i + 1 < len(entries) and entries[i + 1][0] == 3)
    print(f"nav: {pages} páginas · {modules} módulos · SUMMARY: {pages} enlaces")
    return 0


if __name__ == "__main__":
    sys.exit(main())
