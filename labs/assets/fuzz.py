#!/usr/bin/env python3
"""Muta bundle.unity3d y clasifica el resultado del parser."""
import random, subprocess, sys

parser = sys.argv[1] if len(sys.argv) > 1 else "parse_bundle.py"
base = open("bundle.unity3d", "rb").read()
random.seed(1)
crashes = []
for i in range(500):
    b = bytearray(base)
    for _ in range(random.randint(1, 4)):
        b[random.randrange(len(b))] = random.randrange(256)
    open("/workspace/tmp/caso", "wb").write(b)
    r = subprocess.run([sys.executable, parser, "/workspace/tmp/caso"],
                       capture_output=True, text=True)
    if "Traceback" in r.stderr:
        crashes.append((i, r.stderr.strip().splitlines()[-1]))
print(f"parser={parser} casos=500 con_traceback={len(crashes)}")
for i, e in crashes[:3]:
    print(f"  caso {i}: {e}")
