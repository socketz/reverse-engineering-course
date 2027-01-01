#!/usr/bin/env python3
import hashlib, subprocess, sys, re

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True).stdout

def triaje(path):
    data = open(path, "rb").read()
    print(f"archivo : {path}")
    print(f"tamano  : {len(data)}")
    print(f"sha256  : {hashlib.sha256(data).hexdigest()[:16]}")
    h = run(["readelf", "-h", path])
    for k in ("Type", "Machine", "Entry point"):
        m = re.search(rf"{k}[^:]*:\s*(\S.*)", h)
        if m: print(f"{k.lower():8}: {m.group(1).strip()}")
    d = run(["readelf", "-d", path])
    print("bind_now:", int("BIND_NOW" in d))
    syms = run(["nm", "-D", path])
    print("imports :", ", ".join(sorted({l.split()[-1].split("@")[0] for l in syms.splitlines() if " U " in l}))[:80])
    cadenas = [s for s in run(["strings", "-n", "6", path]).splitlines() if " " in s or "%" in s]
    for s in cadenas[:4]:
        print("cadena  :", s[:60])

if __name__ == "__main__":
    triaje(sys.argv[1])
