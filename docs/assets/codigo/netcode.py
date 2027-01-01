LATENCIA = 2  # ticks de retraso del cliente al servidor

class Servidor:
    def __init__(self, limite=None):
        self.tick = 0
        self.x = 0
        self.limite = limite
        self.entradas = {}          # tick -> dx aplicado

    def recibir(self, tick_cliente, dx):
        self.entradas[tick_cliente] = dx

    def avanzar(self):
        self.tick += 1
        dx = self.entradas.pop(self.tick - LATENCIA, 0)
        self.x += dx
        if self.limite is not None and self.x > self.limite:
            self.x = self.limite
        return self.tick, self.x

class Cliente:
    def __init__(self):
        self.x = 0
        self.prediccion = []        # (tick, dx) pendientes de confirmar

    def predecir(self, tick, dx):
        self.x += dx
        self.prediccion.append((tick, dx))
        return self.x

    def reconciliar(self, tick_srv, x_srv):
        # descarta las entradas ya aplicadas por el servidor
        self.prediccion = [(t, d) for t, d in self.prediccion if t > tick_srv - LATENCIA]
        x = x_srv
        for _, d in self.prediccion:
            x += d
        if x != self.x:
            print(f"  correccion tick={tick_srv}: cliente={self.x} servidor={x_srv} reaplicado={x}")
        self.x = x
        return x
