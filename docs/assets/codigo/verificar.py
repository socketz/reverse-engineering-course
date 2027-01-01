#!/usr/bin/env python3
"""Descifra payload.h y compara el sha256 con victima."""
import hashlib, re, sys

src = open("payload.h").read()
vals = [int(x, 16) for x in re.findall(r"0x([0-9a-fA-F]{2})", src)]
dec = bytes(b ^ 0x5a for b in vals)
h_dec = hashlib.sha256(dec).hexdigest()
h_orig = hashlib.sha256(open("victima", "rb").read()).hexdigest()
print(f"payload_len={len(vals)} descifrado={len(dec)}")
print(f"sha256_descifrado={h_dec}")
print(f"sha256_victima   ={h_orig}")
print("COINCIDE" if h_dec == h_orig else "NO COINCIDE")
