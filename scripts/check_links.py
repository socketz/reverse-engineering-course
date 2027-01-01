#!/usr/bin/env python3
"""Comprueba los enlaces externos del curso.

Uso:
    python3 scripts/check_links.py            # todos los http(s) de docs/
    python3 scripts/check_links.py --limit 20 # solo los primeros 20 (prueba rápida)

Salida: una línea por enlace con su estado y, al final, el recuento.
Sale con código 1 si hay enlaces rotos (4xx/5xx o sin respuesta).

No se ejecuta en CI por defecto: algunos dominios bloquean peticiones
automatizadas y el resultado sería inestable. Se lanza a mano antes de publicar.
"""
from __future__ import annotations

import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
LINK = re.compile(r"https?://[^\s)\]>\"']+")
UA = "Mozilla/5.0 (compatible; curso-reversing-linkcheck/1.0)"


FENCE = re.compile(r"^```.*?^```", re.S | re.M)
CODE = re.compile(r"`[^`]*`")


def sin_codigo(texto: str) -> str:
    """Quita bloques y fragmentos de codigo: ahi las URL no son enlaces."""
    texto = FENCE.sub("", texto)
    return CODE.sub("", texto)


def collect() -> list[str]:
    urls: set[str] = set()
    for md in DOCS.rglob("*.md"):
        for u in LINK.findall(sin_codigo(md.read_text(encoding="utf-8"))):
            u = u.rstrip(".,;:")
            if "\u2026" in u:  # marcador https://...
                continue
            urls.add(u)
    return sorted(urls)


def check(url: str) -> tuple[str, int | str]:
    req = urllib.request.Request(url, headers={"User-Agent": UA}, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=12) as r:
            return url, r.status
    except urllib.error.HTTPError as e:
        return url, e.code
    except Exception as e:  # noqa: BLE001
        return url, type(e).__name__


def main() -> int:
    urls = collect()
    if "--limit" in sys.argv:
        urls = urls[: int(sys.argv[sys.argv.index("--limit") + 1])]
    print(f"{len(urls)} enlaces externos")
    malos = 0
    with ThreadPoolExecutor(max_workers=8) as pool:
        for url, status in pool.map(check, urls):
            ok = isinstance(status, int) and status < 400
            if not ok:
                malos += 1
                print(f"FALLO {status}  {url}")
    print(f"{len(urls) - malos} OK · {malos} con fallos")
    return 1 if malos else 0


if __name__ == "__main__":
    raise SystemExit(main())
