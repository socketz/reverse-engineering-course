#!/usr/bin/env python3
"""Extrae la clave embebida del binario y descifra un fichero AES-128-CBC."""
import re, subprocess, sys

datos = open("binario", "rb").read()
m = re.search(rb"clave-[0-9a-z!-]{10}", datos)
clave = m.group(0).decode()
iv = "0123456789abcdef"
print("clave extraida:", clave)
subprocess.run(["openssl", "enc", "-d", "-aes-128-cbc",
                "-K", clave.encode().hex(), "-iv", iv.encode().hex(),
                "-in", sys.argv[1]], check=True)
