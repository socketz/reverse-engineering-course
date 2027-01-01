# Canal encubierto por tiempo

**Nivel:** avanzado · **Duración:** 3 h · **Prerrequisitos:** 11.3/01, 11.3/03

```text
$ python3 - <<'EOF'
from canal import bits_de, texto_de, emisor, receptor, histograma
b = bits_de("ok")
t = emisor(b)
print("bits:", b, "envios:", len(t))
r = receptor(t)
print("recibido:", r, texto_de(r))
print("hist:", histograma(t))
EOF
bits: 0110111101101011 envios: 17
recibido: 0110111101101011 ok
hist: {0.02: 5, 0.08: 11}
```

Un canal encubierto no esconde el mensaje en el contenido: lo esconde en el **tiempo**, en los silencios y en los retardos entre mensajes. Aquí un 0 tarda 20 ms y un 1 tarda 80 ms, y el receptor lo lee midiendo intervalos. Es un laboratorio propio que no sale de `127.0.0.1` y que no necesita red real; la parte interesante no es esconder el mensaje, sino cómo se detecta y cómo se corta. El laboratorio entero son 50 líneas de Python.

## Qué vas a saber hacer

- Explicar qué es un canal encubierto de temporización.
- Construir un emisor y un receptor que codifican bits en intervalos.
- Medir la tolerancia al ruido (jitter).
- Detectar el canal con un histograma bimodal.
- Nombrar las defensas: normalizar tiempos y limitar el ancho de banda del canal.

Un canal de temporización no necesita ningún campo reservado, ningún bit libre ni un protocolo que lo permita: usa el propio reloj del sistema como soporte. Por eso sobrevive a los filtros que solo miran bytes y por eso se combate mirando tiempos.

## Paso 1 — Los bits del mensaje

```bash
cd labs/protocolo
python3 -c "
from canal import bits_de, texto_de
b = bits_de('ok')
print(b, len(b))
print(texto_de(b))"
```

**Antes de ejecutarlo.** `ok` son dos bytes ASCII. ¿Cuántos bits salen?

**Qué deberías ver.**

```text
0110111101101011 16
ok
```

Dieciséis bits: cada byte en binario de ocho, en el orden en que se escriben. El receptor no necesita saber que es texto: solo reconstruye bits y los agrupa de ocho en ocho.

Esa conversión es la misma de cualquier canal digital; lo que cambia es cómo se transportan los bits.

Ese empaquetado en bytes es el único punto en que el mensaje tiene aspecto de texto; en cuanto se convierte a bits, el canal solo transporta ceros y unos y el significado queda fuera del problema, en el receptor.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos bits tiene el mensaje y cómo se agrupan?</summary>

Dieciséis bits; se agrupan de ocho en ocho.

</details>

## Paso 2 — El emisor marca los tiempos

```bash
python3 -c "
from canal import bits_de, emisor
t = emisor(bits_de('ok'))
print(len(t), [round(x, 3) for x in t[:4]])
print('deltas', [round(t[i+1]-t[i], 3) for i in range(3)])"
```

**Antes de ejecutarlo.** El emisor espera `CORTO` o `LARGO` según el bit. ¿Cuántos instantes devuelve y cuánto mide el primer intervalo?

**Qué deberías ver.**

```text
17 [0.0, 0.02, 0.1, 0.18]
deltas [0.02, 0.08, 0.08]
```

Diecisiete instantes para dieciséis bits: hay uno por cada bit más el instante final que cierra el último intervalo. Los deltas son `0.02` para el 0 y `0.08` para el 1.

Ese último instante es el que permite medir el último bit; sin él, el receptor pierde el bit 16 y obtiene 15.

Ese instante final es una decisión de diseño que se olvida con facilidad: los emisores que solo registran el envío de cada trama no permiten medir el último intervalo, y el receptor pierde el último bit.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué hay 17 instantes para 16 bits?</summary>

Porque el último bit necesita un instante posterior para poder medir su intervalo.

</details>

## Paso 3 — El receptor decodifica

```bash
python3 -c "
from canal import bits_de, emisor, receptor, texto_de
b = bits_de('ok')
print(receptor(emisor(b)), texto_de(receptor(emisor(b))))"
```

**Antes de ejecutarlo.** El receptor compara cada delta con `UMBRAL = 0.05`. ¿Qué reconstruye?

**Qué deberías ver.**

```text
0110111101101011 ok
```

El receptor no ve el contenido: solo ve cuándo llega cada trama y decide 0 o 1 según haya pasado más o menos de 50 ms. Con los 16 bits reconstruye `ok`.

Ese es el canal entero: dos símbolos temporales, un umbral y ningún byte de más. Y su capacidad se calcula igual que la de cualquier canal: bits por intervalo multiplicados por los intervalos por segundo: aquí, con intervalos de 20 y 80 ms, como mucho unos 16 bits por segundo. No hay módulo de cifrado ni campo oculto que inspeccionar.

Ese umbral puede calibrarse con el propio tráfico: se miden los intervalos de un mensaje conocido y se coloca el corte entre las dos duraciones observadas, no en un número arbitrario elegido a ojo.

<details class="checkpoint">
<summary>Checkpoint: ¿Cómo decide el receptor si un intervalo es 0 o 1?</summary>

Compara cada delta con el umbral: si es mayor, 1; si no, 0.

</details>

## Paso 4 — El jitter

```bash
python3 -c "
from canal import bits_de, emisor, receptor
b = bits_de('ok')
for j in (0.0, 0.01, 0.02, 0.04):
    print(j, receptor(emisor(b, jitter=j, semilla=7)))"
```

**Antes de ejecutarlo.** El emisor añade ruido de ±jitter a cada espera. ¿Hasta qué valor se sigue decodificando bien?

**Qué deberías ver.**

```text
0.0 0110111101101011
0.01 0110111101101011
0.02 0110111101101011
0.04 0110111101110111
```

Con jitter de 0, 0.01 y 0.02 el mensaje sale intacto; con 0.04 aparecen errores (`0111` donde había `1011`). El margen está en la mitad de la diferencia: `UMBRAL` a 0.05 deja 30 ms de holgura a cada lado.

Esa tolerancia es lo que hace el canal viable: el receptor no necesita relojes perfectos, solo un umbral en medio de dos duraciones muy distintas y algo de margen.

Ese margen de error se puede ampliar separando más las duraciones o disminuyendo la velocidad; las dos cosas que un detector nota, porque el ancho de banda del canal baja.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el canal aguanta algo de jitter y con cuánto empieza a fallar?</summary>

Porque el umbral queda en el centro; falla cuando el ruido supera la mitad de la diferencia.

</details>

El canal se puede mejorar, y se suele: usar tres o cuatro duraciones, símbolos de más de un bit, o codificar en las agujas (del inglés *needle*).

En un canal real el ruido no es simétrico: la red agrupa paquetes, los sistemas operativos añaden retardos y las colas varían con la carga. Un jitter de 0.04 en el laboratorio representa una red cargada, y por eso los canales prácticos usan duraciones separadas por factores de diez o más.

## Paso 5 — Detección por histograma

```bash
python3 -c "
from canal import bits_de, emisor, histograma
h = histograma(emisor(bits_de('ok')))
print(h)
print('pico corto', min(h), 'pico largo', max(h))"
```

**Antes de ejecutarlo.** Un tráfico normal tiene intervalos repartidos; este canal tiene dos duraciones fijas. ¿Qué forma tiene el histograma?

**Qué deberías ver.**

```text
{0.02: 5, 0.08: 11}
pico corto 0.02 pico largo 0.08
```

Dos picos: cinco intervalos de 20 ms y once de 80 ms. Esa distribución bimodal es la huella del canal. Un analista que mira los tiempos de una captura sin leer el contenido puede verla.

El experimento que se hace en un caso real: medir los intervalos entre paquetes o entre mensajes del protocolo, dibujar el histograma y buscar dos modas separadas.

Ese histograma se construye con los intervalos de una captura sin conocer el protocolo: dos picos estrechos son suficientes para sospechar y abrir la investigación, aunque el contenido esté cifrado de extremo a extremo.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué forma tiene el histograma de un canal de dos duraciones y por qué?</summary>

Bimodal, con dos modas en las duraciones de los símbolos.

</details>

## Paso 6 — Defensas

```bash
python3 -c "
print('normalizar: enviar a intervalo constante (padding temporal)')
print('limitar: cuota de mensajes por segundo')
print('medir: alertar con histograma bimodal o entropia de intervalos')
print('no confiar en el campo: si el canal esta en el tiempo, validar el tiempo')"
```

**Antes de ejecutarlo.** Si el canal está en los tiempos, ¿qué defensa lo mata?

**Qué deberías ver.**

```text
normalizar: enviar a intervalo constante (padding temporal)
limitar: cuota de mensajes por segundo
medir: alertar con histograma bimodal o entropia de intervalos
no confiar en el campo: si el canal esta en el tiempo, validar el tiempo
```

Normalizar los tiempos (enviar cada mensaje a un intervalo constante o añadir retardos aleatorios controlados) elimina la modulación. Limitar la cuota reduce el ancho de banda del canal. Y medir el histograma permite detectarlo aunque no se sepa qué transporta.

La defensa no es criptográfica: es de forma de tráfico. Cifrar el contenido no afecta al canal de tiempo, porque el tiempo no se cifra; solo se puede normalizar, limitar o detectar.

Esa forma de tráfico es la que se normaliza en un sistema que no quiere canales: mensajes a intervalo constante, retardos aleatorios o cuota estricta de envíos por cliente, con lo que el ancho de banda disponible para el canal se vuelve ridículo, sin tocar un solo byte del protocolo.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué cifrar el contenido no elimina este canal?</summary>

Porque el canal no está en el contenido del mensaje, sino en cuándo llega.

</details>

## Lo que acabas de aprender

Un canal encubierto de temporización codifica bits en los intervalos entre mensajes: 20 ms para un 0, 80 ms para un 1 y un umbral en 50 ms. El receptor reconstruye sin ver el contenido, y el canal aguanta jitter hasta la mitad del margen.

Se detecta con un histograma bimodal y se combate normalizando tiempos, limitando la cuota de envíos y midiendo la distribución de intervalos.

## Cómo se corrige

El canal se prueba con un mensaje de longitud par y otro impar, y con jitter creciente: se anota el primer valor en que el decodificado difiere del original. Ese número es la tolerancia real del diseño.

El detector se prueba con tráfico sin canal (intervalos aleatorios) y con canal; el histograma del primero es ancho y el del segundo tiene dos picos. Si el detector no distingue los dos casos, el umbral está mal elegido.

## Ejercicios

1. Cambia `CORTO` y `LARGO` a 10 y 50 ms y busca el nuevo jitter de fallo.
2. Codifica `hola` y comprueba que el histograma crece en número de intervalos.
3. Escribe un detector que avise si el histograma tiene dos picos separados.

## Para profundizar

- [Framing de un protocolo binario](01-framing.md) y [capas y netcode](03-capas-y-netcode.md).
- [Cripto en malware y protección](../11-2-criptografia/04-cripto-en-malware-y-proteccion.md).

## Fuentes

- Salidas capturadas con Python 3.13 sobre `labs/protocolo/canal.py`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
