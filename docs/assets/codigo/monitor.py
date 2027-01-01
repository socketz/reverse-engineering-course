#!/usr/bin/env python3
"""Monitor user-mode: enumera procesos, hashea su ejecutable y emite eventos JSON."""
import hashlib, json, os, sys, time

def sha256(ruta):
    try:
        h = hashlib.sha256()
        with open(ruta, "rb") as f:
            for b in iter(lambda: f.read(65536), b""):
                h.update(b)
        return h.hexdigest()
    except OSError:
        return None

def eventos():
    for pid in sorted(os.listdir("/proc")):
        if not pid.isdigit():
            continue
        try:
            exe = os.readlink(f"/proc/{pid}/exe")
            comm = open(f"/proc/{pid}/comm").read().strip()
            ppid = None
            for l in open(f"/proc/{pid}/status"):
                if l.startswith("PPid:"):
                    ppid = int(l.split()[1])
                    break
        except OSError:
            continue
        yield {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "tipo": "process_start", "pid": int(pid), "ppid": ppid,
               "imagen": exe, "comm": comm, "sha256": sha256(exe)}

if __name__ == "__main__":
    n = 0
    for e in eventos():
        print(json.dumps(e, ensure_ascii=False))
        n += 1
        if n >= 6:
            break
    print(f"procesos_visibles={n}", file=sys.stderr)
