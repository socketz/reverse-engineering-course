#!/usr/bin/env python3
"""Comprueba coherencia entre mkdocs.yml y docs/SUMMARY.md, y que los enlaces
internos existan. Sin dependencias externas: se ejecuta en CI antes del build.

Uso: python scripts/check_nav.py
Sale con código 1 si hay cualquier problema.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
MKDOCS = ROOT / "mkdocs.yml"
SUMMARY = DOCS / "SUMMARY.md"

NAV_ITEM = re.compile(r'^(\s*)- "(.*)":\s*(\S*)\s*$')
SUMMARY_ITEM = re.compile(r"^\s*\*\s*\[(.*?)\]\((.*?)\)\s*$")
MD_LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")

errors: list[str] = []
warnings: list[str] = []


def parse_nav() -> list[tuple[str, str]]:
    items: list[tuple[str, str]] = []
    in_nav = False
    for raw in MKDOCS.read_text(encoding="utf-8").splitlines():
        if raw.strip() == "nav:":
            in_nav = True
            continue
        if in_nav:
            if raw and not raw.startswith(" "):
                break  # siguiente clave de primer nivel
            m = NAV_ITEM.match(raw)
            if m:
                if m.group(3):
                    items.append((m.group(2), m.group(3)))
                else:
                    items.append((m.group(2), ""))  # sección
    return items


def parse_summary() -> list[tuple[str, str]]:
    items: list[tuple[str, str]] = []
    for raw in SUMMARY.read_text(encoding="utf-8").splitlines():
        if raw.startswith("## "):
            items.append((raw[3:].strip(), ""))
            continue
        m = SUMMARY_ITEM.match(raw)
        if m:
            items.append((m.group(1).strip(), m.group(2).strip()))
    return items


def check_nav_files(items: list[tuple[str, str]]) -> None:
    for title, path in items:
        if not path:
            continue
        target = DOCS / path
        if not target.exists():
            errors.append(f"nav/SUMMARY apunta a un archivo inexistente: {path} ({title})")


def check_links() -> None:
    for md in sorted(DOCS.rglob("*.md")):
        text = md.read_text(encoding="utf-8")
        for link in MD_LINK.findall(text):
            if link.startswith(("http://", "https://", "mailto:", "#", "tel:")):
                continue
            target = link.split("#", 1)[0]
            if not target:
                continue
            resolved = (md.parent / target).resolve()
            if target.endswith("/"):
                resolved = resolved / "index.md"
            if not resolved.exists():
                rel = md.relative_to(DOCS)
                errors.append(f"enlace roto en {rel}: {link}")


def main() -> int:
    if not MKDOCS.exists() or not SUMMARY.exists():
        print("Falta mkdocs.yml o docs/SUMMARY.md")
        return 1

    nav = parse_nav()
    summary = parse_summary()

    if nav != summary:
        errors.append("mkdocs.yml (nav) y docs/SUMMARY.md no coinciden")
        max_len = max(len(nav), len(summary))
        for i in range(max_len):
            a = nav[i] if i < len(nav) else None
            b = summary[i] if i < len(summary) else None
            if a != b:
                errors.append(f"  posición {i}: nav={a} summary={b}")

    check_nav_files(nav)
    check_links()

    # comprobación de .gitbook.yaml: vive en el directorio del espacio (docs/)
    gb = DOCS / ".gitbook.yaml"
    if not gb.exists():
        errors.append("no existe docs/.gitbook.yaml")
    else:
        gb_text = gb.read_text(encoding="utf-8")
        if not re.search(r"^root:\s*\./\s*$", gb_text, re.M):
            errors.append("docs/.gitbook.yaml debe declarar root: ./")
        for key in ("readme: index.md", "summary: SUMMARY.md"):
            if key not in gb_text:
                errors.append(f"docs/.gitbook.yaml no contiene {key}")

    # coherencia con el mapeo de sitio de GitBook
    site_cfg = ROOT / "gitbook-docs.yaml"
    if not site_cfg.exists():
        errors.append("no existe gitbook-docs.yaml")
    else:
        sc = site_cfg.read_text(encoding="utf-8")
        if "directory: ./docs" not in sc:
            errors.append("gitbook-docs.yaml no mapea ./docs")

    for w in warnings:
        print(f"AVISO: {w}")
    for e in errors:
        print(f"ERROR: {e}")

    total = sum(1 for _, p in nav if p)
    print(f"nav: {total} páginas · enlaces comprobados en {len(list(DOCS.rglob('*.md')))} archivos")
    if errors:
        print(f"FALLO: {len(errors)} problema(s)")
        return 1
    print("OK: navegación sincronizada y enlaces internos correctos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
