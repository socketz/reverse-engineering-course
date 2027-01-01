# Capas de red, predicción y reconciliación

**Nivel:** avanzado · **Duración:** 3 h · **Prerrequisitos:** 11.3/01, 11.3/02

```text
$ python3 - <<'EOF'
from netcode import Servidor, Cliente
s, c = Servidor(limite=2), Cliente()
for t in range(1, 7):
    dx = 1 if t <= 3 else 0
    pred = c.predecir(t, dx)
    s.recibir(t, dx)
    st, sx = s.avanzar()
    print(f"tick={t} dx={dx} pred={pred} srv_x={sx}")
    c.reconciliar(st, sx)
print("final cliente", c.x, "servidor", s.x)
EOF
tick=1 dx=1 pred=1 srv_x=0
tick=2 dx=1 pred=2 srv_x=0
tick=3 dx=1 pred=3 srv_x=1
tick=4 dx=0 pred=3 srv_x=2
tick=5 dx=0 pred=3 srv_x=2
  correccion tick=5: cliente=3 servidor=2 reaplicado=2
tick=6 dx=0 pred=2 srv_x=2
final cliente 2 servidor 2
```

Un juego en red no espera al servidor para moverse: el cliente **predice** y el servidor **corrige** cuando llega la verdad. Entre medias hay capas —TLS, trama, protobuf— que hay que saber abrir por orden. Esta página construye un servidor autoritativo mínimo, un cliente que predice y un caso en el que la corrección salta.

## Qué vas a saber hacer

- Explicar autoridad del servidor y predicción del cliente.
- Leer un bucle de ticks con entradas diferidas.
- Distinguir reconciliación silenciosa de corrección visible.
- Nombrar las capas de una captura y en qué orden se abren.
- Explicar por qué el servidor no puede confiar en la posición del cliente.

## Paso 1 — El bucle autoritativo

```bash
cd labs/protocolo
sed -n '1,22p' netcode.py
```

**Antes de ejecutarlo.** ¿Quién decide la posición y con qué retraso se aplican las entradas?

**Qué deberías ver.**

```text
LATENCIA = 2  # ticks de retraso del cliente al servidor

class Servidor:
    def __init__(self, limite=None):
        self.tick = 0
        self.x = 0
        self.limite = limite
        self.entradas = {}          # tick -> dx aplicado
```

El servidor guarda `tick`, `x` y un diccionario de entradas por tick. En `avanzar()` sube el tick y aplica la entrada de `tick - LATENCIA`: la orden del cliente llega dos ticks tarde. El servidor no recibe posiciones; recibe `dx`.

Esa es la **autoridad del servidor**: el estado lo cambia él, y solo él, aplicando las órdenes que le llegan.

Ese diccionario `entradas` es lo que en un servidor real sería un buffer de órdenes por tick; el retraso `LATENCIA` simula el viaje de la red y hace visible la predicción en el cliente.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué recibe el servidor del cliente: una posición o una orden?</summary>

Una orden (&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;dx&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;), no una posición.

</details>
## Paso 2 — El cliente predice

```bash
python3 -c "
from netcode import Cliente
c = Cliente()
for t in (1, 2, 3):
    print('tick', t, 'pred', c.predecir(t, 1))"
```

**Antes de ejecutarlo.** El cliente aplica su propia orden en el acto. ¿Qué posición cree tener mientras el servidor aún no ha visto nada?

**Qué deberías ver.**

```text
tick 1 pred 1
tick 2 pred 2
tick 3 pred 3
```

El cliente va por delante: en el tick 3 cree estar en 3, mientras el servidor (paso 1 de la página) está en 1. Esa ventaja es la **predicción**: el jugador ve respuesta inmediata aunque la red tarde.

Las órdenes predichas se guardan en `self.prediccion` para poder reaplicarlas cuando llegue confirmación del servidor.

Esa lista `self.prediccion` crece mientras no llega la confirmación; si el servidor no responde, el cliente sigue prediciendo hasta que un límite de órdenes pendientes o un timeout corta.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el cliente aplica la orden antes de que responda el servidor?</summary>

Para que la respuesta sea inmediata sin esperar al servidor.

</details>
## Paso 3 — Reconciliación y corrección

```bash
python3 - <<'EOF'
from netcode import Servidor, Cliente
s, c = Servidor(limite=2), Cliente()
for t in range(1, 7):
    dx = 1 if t <= 3 else 0
    pred = c.predecir(t, dx)
    s.recibir(t, dx)
    st, sx = s.avanzar()
    print(f"tick={t} dx={dx} pred={pred} srv_x={sx}")
    c.reconciliar(st, sx)
print("final cliente", c.x, "servidor", s.x)
EOF
```

**Antes de ejecutarlo.** El servidor tiene `limite=2`: no deja pasar de 2. El cliente predice 3. ¿Cuándo aparece la corrección?

**Qué deberías ver.**

```text
tick=1 dx=1 pred=1 srv_x=0
tick=2 dx=1 pred=2 srv_x=0
tick=3 dx=1 pred=3 srv_x=1
tick=4 dx=0 pred=3 srv_x=2
tick=5 dx=0 pred=3 srv_x=2
  correccion tick=5: cliente=3 servidor=2 reaplicado=2
tick=6 dx=0 pred=2 srv_x=2
final cliente 2 servidor 2
```

Hasta el tick 4 la reconciliación es silenciosa: el cliente reaplica sus órdenes pendientes sobre la posición del servidor y le sale el mismo número. En el tick 5 el servidor confirma `2` porque su límite frenó el movimiento; el cliente se cree en `3` y salta `correccion tick=5: cliente=3 servidor=2 reaplicado=2`.

Esa línea es el momento en que el jugador «vuelve» a la posición real. En un juego se corrige con interpolación para que no se note; en el análisis, se registra para detectar anomalías.

Ese `reaplicado=2` es la posición que el cliente tendrá tras corregir y reaplicar lo pendiente; aquí no hay ya nada pendiente de red, así que coincide con la del servidor.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué en el tick 5 hay corrección y en el 4 no?</summary>

Porque el servidor aplicó su límite de posición y confirmó 2, mientras el cliente había predicho 3.

</details>
## Paso 4 — Se verifica con la fórmula

```bash
python3 -c "
from netcode import Servidor, Cliente, LATENCIA
s, c = Servidor(), Cliente()
for t in (1, 2, 3):
    c.predecir(t, 1)
    s.recibir(t, 1)
for t in range(1, 6):
    st, sx = s.avanzar()
    c.reconciliar(st, sx)
print('cliente', c.x, 'servidor', s.x, 'latencia', LATENCIA)"
```

**Antes de ejecutarlo.** Sin límite, el cliente y el servidor deben acabar igual. ¿Eso prueba algo?

**Qué deberías ver.**

```text
cliente 3 servidor 3 latencia 2
```

Coinciden y no ha habido corrección. Con tres órdenes hacen falta cinco ticks para que el servidor las aplique todas, porque cada una llega dos ticks tarde. Eso confirma que la reconciliación está bien: el cliente descarta las órdenes ya aplicadas (`t > tick_srv - LATENCIA`), parte de la posición del servidor y reaplica solo las pendientes.

Si el cliente descartara de más, se quedaría atrás; si descartara de menos, reaplicaría órdenes ya aplicadas y se adelantaría. En los dos casos la divergencia se ve como correcciones continuas.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué órdenes descarta el cliente al reconciliar?</summary>

Las que el servidor ya ha aplicado (&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;t &amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;= tick_srv - LATENCIA&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;).

</details>
## Paso 5 — Capas de una captura

```bash
python3 -c "
capas = ['enlace: Ethernet/Wi-Fi', 'transporte: TCP/UDP', 'cifrado: TLS (opcional)',
         'trama: PR + version + tipo + longitud', 'mensaje: protobuf o FlatBuffers']
for i, x in enumerate(capas, 1): print(i, x)"
```

**Antes de ejecutarlo.** ¿En qué orden se abren las capas al analizar una captura?

**Qué deberías ver.**

```text
1 enlace: Ethernet/Wi-Fi
2 transporte: TCP/UDP
3 cifrado: TLS (opcional)
4 trama: PR + version + tipo + longitud
5 mensaje: protobuf o FlatBuffers
```

Se abre de fuera hacia dentro. Primero se separa el transporte; si hay TLS, el contenido es opaco y solo se pueden analizar longitudes, temporización y tamaños. Si no hay cifrado, se aplica el framing de 11.3/01 y después el parser de 11.3/02.

Ese orden es la primera pregunta que se hace ante una captura que no se entiende: **¿estoy mirando una capa cifrada y creyendo que es un formato?** Un payload de TLS no hay que parsearlo, hay que describirlo.

Ese orden de capas se aplica también a la inversa cuando se construye un protocolo propio: el mensaje se serializa, la trama añade cabecera y longitud, y el transporte se encarga del resto. Cada capa ignora lo que hay dentro de la anterior.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué se puede ver de una capa TLS y qué no?</summary>

Lo de fuera (longitudes, temporización, tamaños); no el contenido.

</details>
## Paso 6 — Si el servidor confía en el cliente

```bash
python3 -c "
print('servidor confia en el cliente: x=999')
print('servidor con autoridad: aplica dx=1 por tick, x=2 con limite')"
```

**Antes de ejecutarlo.** Imagina que el servidor aceptara la posición que le manda el cliente. ¿Qué podría hacer un cliente modificado?

**Qué deberías ver.**

```text
servidor confia en el cliente: x=999
servidor con autoridad: aplica dx=1 por tick, x=2 con limite
```

Si el servidor acepta `x=999`, un cliente modificado teletransporta. Si solo acepta órdenes y aplica sus propias reglas (velocidad máxima, límite del mapa), el teletransporte no funciona. Es la misma lección que en 11.3/01: el cliente no es de fiar.

Además del límite de posición, un servidor de juego valida la velocidad máxima por tick, el número de órdenes por segundo y la coherencia temporal.

Esa diferencia entre recibir una posición y recibir una orden es la que separa un juego vulnerable del teletransporte de uno sano, y también la que decide si un «trainer» de cliente funciona: si el servidor valida, el trainer local no engaña a nadie.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué valida el servidor si no confía en la posición del cliente?</summary>

Velocidad máxima, límite de posición, órdenes por segundo y coherencia temporal.

</details>
## Lo que acabas de aprender

El servidor tiene la autoridad y aplica órdenes a su ritmo; el cliente predice para no esperar y reconcilia con la posición real reaplicando las órdenes pendientes. Cuando la predicción se separa de la verdad por una regla del servidor, aparece la corrección y el cliente retrocede.

Y antes de tocar el mensaje hay que saber con certeza en qué capa se está: TLS, trama o protobuf. Analizar una capa cifrada como si fuera un formato es el error clásico.

## Cómo se corrige

El bucle se comprueba con la latencia a cero: entonces cliente y servidor deben coincidir sin correcciones. Si con latencia cero ya aparecen correcciones, la reconciliación descarta o reaplica de más.

Si las correcciones salen justo cuando se mueve el jugador, suele faltar una orden pendiente o sobrar una ya aplicada; con el límite en 2 se fuerza el caso y se puede seguir el tick exacto.

## Ejercicios

1. Sube `LATENCIA` a 4 y anota en qué tick salta la corrección.
2. Añade al servidor un límite de dos órdenes por tick y comprueba qué pasa.
3. Cambia el cliente para que descarte todas las órdenes y observa la deriva.

## Para profundizar

- [Framing de un protocolo binario](01-framing.md) y [protobuf y FlatBuffers](02-protobuf-flatbuffers.md).
- [Claves embebidas y modos](../11-2-criptografia/03-claves-embebidas-y-modos.md).

## Fuentes

- Salidas capturadas con Python 3.13 sobre `labs/protocolo/netcode.py`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
