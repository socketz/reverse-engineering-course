import socket
from protocolo import leer, trama

s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(("127.0.0.1", 50505))
s.listen(1)
print("servidor en 127.0.0.1:50505")
c, _ = s.accept()
while True:
    d = c.recv(1024)
    if not d:
        break
    ver, tipo, payload = leer(d)
    print("recibido", ver, tipo, payload)
    c.sendall(trama(2, b"ok:" + payload))
c.close()
