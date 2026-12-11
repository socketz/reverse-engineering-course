#!/usr/bin/env python3
"""Extractor mínimo de texto para PDFs con streams FlateDecode.
Suficiente para PDFs generados con LaTeX (texto en Tj/TJ con codificación estándar).
Uso: python3 pdftxt.py archivo.pdf
"""
import re
import sys
import zlib


def streams(data: bytes):
    for m in re.finditer(rb"stream\r?\n", data):
        start = m.end()
        end = data.find(b"endstream", start)
        if end == -1:
            continue
        raw = data[start:end]
        try:
            yield zlib.decompress(raw)
        except zlib.error:
            continue


def unescape(s: bytes) -> str:
    out = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == 0x5C and i + 1 < len(s):  # backslash
            n = s[i + 1]
            mapping = {0x6E: "\n", 0x72: "\r", 0x74: "\t", 0x28: "(", 0x29: ")", 0x5C: "\\"}
            if n in mapping:
                out.append(mapping[n]); i += 2; continue
            if 0x30 <= n <= 0x37:  # octal
                j = i + 1; val = 0; k = 0
                while j < len(s) and k < 3 and 0x30 <= s[j] <= 0x37:
                    val = val * 8 + (s[j] - 0x30); j += 1; k += 1
                out.append(chr(val)); i = j; continue
            i += 2; continue
        out.append(chr(c)); i += 1
    return "".join(out)


def text_from(content: bytes) -> str:
    parts = []
    # (texto) Tj   y   [(a) -100 (b)] TJ
    for m in re.finditer(rb"\((?:\\.|[^\\()])*\)\s*Tj|\[(?:[^\[\]]|\\.)*\]\s*TJ", content):
        chunk = m.group(0)
        if chunk.endswith(b"Tj"):
            s = chunk[: chunk.rfind(b")") + 1]
            parts.append(unescape(s[1:-1]))
        else:
            for sm in re.finditer(rb"\((?:\\.|[^\\()])*\)", chunk):
                parts.append(unescape(sm.group(0)[1:-1]))
        parts.append(" ")
    return "".join(parts)


def main() -> None:
    data = open(sys.argv[1], "rb").read()
    out = []
    for st in streams(data):
        if b"BT" in st and b"ET" in st:
            out.append(text_from(st))
    txt = "\n".join(out)
    txt = re.sub(r"[ \t]+", " ", txt)
    txt = re.sub(r"\n{3,}", "\n\n", txt)
    print(txt.strip())


if __name__ == "__main__":
    main()
