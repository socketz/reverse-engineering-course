import socket
from protocolo import trama

c = socket.create_connection(("127.0.0.1", 50506))
pruebas = [
    ("tipo desconocido", trama(99, b"x")),
    ("payload enorme",   trama(1, b"A" * 100)),
    ("trama corta",      b"PR\x01"),
]
for nombre, d in pruebas:
    c.sendall(d)
    try:
        r = c.recv(1024)
        print(nombre, "->", r[:40])
    except Exception as e:
        print(nombre, "->", e)

for i in range(5):
    c.sendall(trama(1, b"a"))
    r = c.recv(1024)
    print("cuota", i + 1, "->", r[:36])
c.close()
