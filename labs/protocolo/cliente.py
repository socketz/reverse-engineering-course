import socket
from protocolo import trama, leer

c = socket.create_connection(("127.0.0.1", 50505))
c.sendall(trama(1, b"hola"))
r = c.recv(1024)
print("respuesta:", leer(r))
c.close()
