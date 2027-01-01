import socket, time
from protocolo import leer, trama

MAX_LEN = 64
TIPOS = {1}
CUOTA = 3          # tramas por segundo

def validar(d, estado):
    if len(d) < 7:
        return None, "trama corta"
    ver, tipo, payload = leer(d)
    if len(payload) > MAX_LEN:
        return None, "payload demasiado grande"
    if tipo not in TIPOS:
        return None, "tipo desconocido"
    ahora = time.time()
    estado["ventana"] = [x for x in estado["ventana"] if ahora - x < 1.0]
    if len(estado["ventana"]) >= CUOTA:
        return None, "cuota superada"
    estado["ventana"].append(ahora)
    return payload, None

def arrancar():
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("127.0.0.1", 50506))
    s.listen(1)
    c, _ = s.accept()
    estado = {"ventana": []}
    while True:
        d = c.recv(4096)
        if not d:
            break
        payload, err = validar(d, estado)
        if err:
            print("rechazado:", err, d.hex(" ")[:40])
            c.sendall(trama(2, b"error:" + err.encode()))
        else:
            print("aceptado:", payload)
            c.sendall(trama(2, b"ok:" + payload))
    c.close()

if __name__ == "__main__":
    arrancar()
