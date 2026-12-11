#!/usr/bin/env python3
"""Comprueba la coherencia de la navegación y los enlaces internos.

- `mkdocs.yml` y `docs/SUMMARY.md` los genera `scripts/sync_nav.py` a partir del
  árbol; aquí se verifica que cubren las mismas páginas, en el mismo orden, y
  que ningún Markdown se queda fuera.
- Comprueba también que los enlaces relativos existen y que los ficheros de
  configuración de GitBook están donde deben.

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

NAV_ITEM = re.compile(r'^\s*- "(.*)":\s*(\S*)\s*$')
SUMMARY_ITEM = re.compile(r"^\s*\*\s*\[(.*?)\]\((.*?)\)\s*$")
MD_LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")

errors: list[str] = []


def dedupe(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for x in items:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out


def parse_nav() -> list[str]:
    paths: list[str] = []
    in_nav = False
    for raw in MKDOCS.read_text(encoding="utf-8").splitlines():
        if raw.strip() == "nav:":
            in_nav = True
            continue
        if in_nav:
            if raw and not raw.startswith(" "):
                break
            m = NAV_ITEM.match(raw)
            if m and m.group(2):
                paths.append(m.group(2))
    return dedupe(paths)


def parse_summary() -> list[str]:
    paths: list[str] = []
    for raw in SUMMARY.read_text(encoding="utf-8").splitlines():
        m = SUMMARY_ITEM.match(raw)
        if m:
            paths.append(m.group(2).strip())
    return dedupe(paths)


def check_links() -> None:
    for md in sorted(DOCS.rglob("*.md")):
        for link in MD_LINK.findall(md.read_text(encoding="utf-8")):
            if link.startswith(("http://", "https://", "mailto:", "#", "tel:")):
                continue
            target = link.split("#", 1)[0]
            if not target:
                continue
            resolved = (md.parent / target).resolve()
            if target.endswith("/"):
                resolved = resolved / "index.md"
            if not resolved.exists():
                errors.append(f"enlace roto en {md.relative_to(DOCS)}: {link}")


def main() -> int:
    if not MKDOCS.exists() or not SUMMARY.exists():
        print("Falta mkdocs.yml o docs/SUMMARY.md")
        return 1

    nav = parse_nav()
    summary = parse_summary()

    if nav != summary:
        errors.append("nav y SUMMARY cubren páginas distintas o en distinto orden")
        for i, (a, b) in enumerate(zip(nav, summary)):
            if a != b:
                errors.append(f"  posición {i}: nav={a} summary={b}")
                break
        if len(nav) != len(summary):
            errors.append(f"  nav tiene {len(nav)} páginas y SUMMARY {len(summary)}")

    listed = set(nav)
    on_disk = {
        p.relative_to(DOCS).as_posix()
        for p in DOCS.rglob("*.md") if p.name != "SUMMARY.md"
    }
    for missing in sorted(on_disk - listed):
        errors.append(f"página fuera de la navegación: {missing}")
    for extra in sorted(listed - on_disk):
        errors.append(f"la navegación apunta a un fichero inexistente: {extra}")

    check_links()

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

    site_cfg = ROOT / "gitbook-docs.yaml"
    if not site_cfg.exists():
        errors.append("no existe gitbook-docs.yaml")
    elif "directory: ./docs" not in site_cfg.read_text(encoding="utf-8"):
        errors.append("gitbook-docs.yaml no mapea ./docs")

    for e in errors:
        print(f"ERROR: {e}")

    print(f"nav: {len(nav)} páginas · {len(on_disk)} ficheros Markdown")
    if errors:
        print(f"FALLO: {len(errors)} problema(s)")
        return 1
    print("OK: navegación sincronizada y enlaces internos correctos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
