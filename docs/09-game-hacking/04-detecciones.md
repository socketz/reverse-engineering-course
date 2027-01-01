# Detecciones: integridad, rango y validación en servidor

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 09/03, 04/05

```text
$ python3 integridad.py objetivo b28c439752ed88431d345f2292ed0b09f5fc602789d20904e9cbcdb98aff6fe6
.text offset=0x1090 size=0x1e0
sha256=b28c439752ed88431d345f2292ed0b09f5fc602789d20904e9cbcdb98aff6fe6
OK
$ python3 servidor.py
{'salud': 100, 'municion': 30} -> ACEPTADO
{'salud': 999, 'municion': 30} -> RECHAZADO: salud fuera de rango
{'salud': 80, 'municion': 999} -> RECHAZADO: municion fuera de rango
```

Cada técnica ofensiva de este módulo tiene su detección. Esta página construye tres, una por familia: integridad del código (hash de `.text`), comprobación de rango en el cliente y validación en el servidor. Y muestra el límite de la primera: el trainer de la página 03 no tocó `.text`, así que el hash sigue dando `OK`.

## Qué vas a saber hacer

- Calcular el hash de una sección ejecutable y compararlo con el esperado.
- Explicar qué detecta la integridad de código y qué no.
- Simular una validación de rango en el cliente y en el servidor.
- Medir el coste de cada detección.
- Estimar falsos positivos.

## Paso 1 — Las tres familias

```bash
python3 -c "
familias = [('integridad de codigo', 'hash de .text'),
            ('rango en cliente', 'salud 0..100'),
            ('validacion en servidor', 'rechaza estados imposibles')]
for f, d in familias: print(f'{f:26} {d}')"
```

**Antes de ejecutarlo.** ¿Qué señal produce cada familia?

**Qué deberías ver.**

```text
integridad de codigo      hash de .text
rango en cliente          salud 0..100
validacion en servidor    rechaza estados imposibles
```

La integridad de código detecta bytes modificados en las secciones ejecutables del binario. El rango en cliente detecta valores imposibles en el propio proceso. La validación en servidor detecta estados que el cliente no debería poder producir.

Las tres son baratas y complementarias: la primera ve parches, la segunda ve escrituras en memoria, la tercera ve cualquier cosa que el cliente envíe.

Esa división en tres familias es la que usa cualquier anti-cheat real, aunque en la práctica tenga bastantes más capas y señales: una parte mira el código, otra mira los datos y otra mira lo que llega al servidor. Y cada familia tiene un coste distinto y un tipo de falso positivo distinto.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué detecta cada una de las tres familias?</summary>

Integridad: parches; rango: valores imposibles; servidor: estados imposibles.

</details>
## Paso 2 — El hash de `.text`

```bash
python3 integridad.py objetivo b28c439752ed88431d345f2292ed0b09f5fc602789d20904e9cbcdb98aff6fe6
```

**Antes de ejecutarlo.** `integridad.py` localiza `.text` con `readelf -SW`, lee esos bytes y calcula su SHA-256. ¿Coincide con el esperado?

**Qué deberías ver.**

```text
.text offset=0x1090 size=0x1e0
sha256=b28c439752ed88431d345f2292ed0b09f5fc602789d20904e9cbcdb98aff6fe6
OK
```

La sección `.text` empieza en el offset `0x1090` y mide `0x1e0` bytes (480). El hash coincide con el esperado, así que el código no ha cambiado.

Ese hash se calcula siempre sobre el fichero en disco, no sobre la memoria del proceso: si un atacante parchea el binario en disco, cambia; si escribe en memoria, no.

Ese detalle de fichero contra memoria es la clave de todo el paso 6 y conviene tenerlo presente desde aquí: un hash calculado sobre el fichero no ve nada de lo que pase en la memoria del proceso en ejecución. Para ver eso haría falta leer `/proc/<pid>/mem` y comparar, que es mucho más caro.

<details class="checkpoint">
<summary>Checkpoint: ¿Sobre qué se calcula el hash: el fichero o la memoria del proceso?</summary>

Sobre el fichero, no sobre la memoria.

</details>
## Paso 3 — Un parche en `.text`

```bash
cp objetivo /workspace/tmp/objetivo_parcheado
printf '\x90' | dd of=/workspace/tmp/objetivo_parcheado bs=1 seek=$((0x1100)) conv=notrunc 2>/dev/null
python3 integridad.py /workspace/tmp/objetivo_parcheado b28c439752ed88431d345f2292ed0b09f5fc602789d20904e9cbcdb98aff6fe6
```

**Antes de ejecutarlo.** Se cambia un byte dentro de `.text` por un `nop`. ¿Qué dice el hash?

**Qué deberías ver.**

```text
.text offset=0x1090 size=0x1e0
sha256=a4390bc70c534c58de29f3813c92b5f5a871fef8a20afa6d5213c818ae2345b6
ALTERADO
```

Un byte distinto cambia el hash por completo: `a4390b…` en lugar de `b28c43…`. La detección es binaria: o coincide o no.

Ese es el mecanismo de un anti-cheat de integridad: guarda el hash esperado de `.text` (o de todo el fichero) y lo compara al arrancar o cada cierto tiempo. Un parche de un byte, como el `je` → `nop` de 07/01, se detecta.

Ese `ALTERADO` es la única salida posible que da el script cuando el hash no coincide en absoluto con el valor esperado por el analista del binario original de referencia del laboratorio completo de este módulo práctico del curso entero de reversing libre y gratuito en castellano actual de hoy en día mismo: no hay un «casi» ni un porcentaje de parecido. La comparación es exacta y el resultado es binario, lo que simplifica mucho la lógica del detector. Y el mensaje incluye el hash calculado, que es lo que permite comparar a mano con el esperado. Un anti-cheat que compare hashes puede además guardar el esperado fuera del alcance del usuario (en el servidor, o firmado), porque si está en el mismo equipo el atacante puede cambiarlo también.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuánto cambia el hash al modificar un solo byte?</summary>

Cambia por completo: de &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;b28c43…&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; a &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;a4390b…&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>
## Paso 4 — El rango en cliente y servidor

```bash
python3 servidor.py
```

**Antes de ejecutarlo.** El servidor simulado recibe tres estados. ¿Cuáles acepta?

**Qué deberías ver.**

```text
{'salud': 100, 'municion': 30} -> ACEPTADO
{'salud': 999, 'municion': 30} -> RECHAZADO: salud fuera de rango
{'salud': 80, 'municion': 999} -> RECHAZADO: municion fuera de rango
```

Solo el estado coherente pasa. El 999 de salud y el 999 de munición se rechazan por rango. Esa misma comprobación se puede hacer en el cliente (un `clamp` antes de enviar) y en el servidor (antes de aceptar).

La diferencia es de autoridad: si el cliente hace el `clamp`, el atacante puede saltárselo; si lo hace el servidor, no. Por eso la validación en servidor es la única que no depende de la buena voluntad del cliente.

Ese estado coherente es el único que un cliente legítimo puede producir jamás en condiciones normales; los otros dos son imposibles por construcción. Por eso la validación de rango es tan barata: no hay que entender el juego, solo comprobar que los números están donde deben. sirve para que el juego no se rompa con valores raros, pero no es una defensa contra un atacante que escribe directamente en memoria. La validación en servidor sí lo es, porque el atacante no controla el servidor.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué la validación en servidor es más fuerte que el `clamp` en cliente?</summary>

Porque el cliente puede saltarse su propia comprobación; el servidor no.

</details>
## Paso 5 — El coste

```bash
python3 -c "
import time, hashlib
t = time.perf_counter()
d = open('objetivo','rb').read()[0x1090:0x1090+0x1e0]
hashlib.sha256(d).hexdigest()
print(f'hash .text: {(time.perf_counter()-t)*1000:.2f} ms')"
```

**Antes de ejecutarlo.** ¿Cuánto tarda el hash de 480 bytes?

**Qué deberías ver.**

```text
hash .text: 7.54 ms
```

7,54 ms incluye abrir el fichero y arrancar Python; el hash en sí es microscópico. En un juego real, hashear `.text` cada 30 s cuesta menos de un milisegundo y no se nota.

El coste de la validación de rango es aún menor: dos comparaciones. Y el de la validación en servidor es el de la infraestructura, que ya existe y que se amortiza entre todos los jugadores.

Ese `7.54 ms` es sobre todo el tiempo de arrancar Python y abrir el fichero; el hash de los 480 bytes en sí es una fracción mínima de ese tiempo. En un juego escrito en C++ el coste sería aún menor, porque no habría intérprete que arrancar. el hash de 480 bytes es una fracción mínima. En un juego real, el coste de hashear `.text` cada 30 s es del orden de un milisegundo, y el de comparar rangos es de nanosegundos.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el coste del hash de `.text` es despreciable en un juego?</summary>

Porque &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.text&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; es pequeño y el hash es lineal; hacerlo cada 30 s no se nota.

</details>
## Paso 6 — El límite: el trainer no toca `.text`

```bash
python3 integridad.py objetivo b28c439752ed88431d345f2292ed0b09f5fc602789d20904e9cbcdb98aff6fe6
```

**Antes de ejecutarlo.** El trainer de la página 03 escribió 999 en `salud`, que está en `.data`. ¿El hash de `.text` lo detecta?

**Qué deberías ver.**

```text
.text offset=0x1090 size=0x1e0
sha256=b28c439752ed88431d345f2292ed0b09f5fc602789d20904e9cbcdb98aff6fe6
OK
```

No. El hash sigue siendo `OK` porque `.text` no ha cambiado: el trainer escribió en `.data`, en memoria. La integridad de código detecta parches, no escrituras de datos.

Para detectar el trainer hacen falta las otras dos: el rango (999 > 100) o el servidor (rechaza el estado). Esa es la lección principal de la página: cada detección cubre una parte concreta del problema y ninguna lo cubre todo por sí sola.

Ese resultado es la demostración práctica de que las detecciones no son intercambiables entre sí y de que hacen falta varias a la vez: la integridad de código no ve escrituras de datos, y el rango no ve parches de código. Un anti-cheat completo necesita las dos, más la validación en servidor.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el hash de `.text` no detecta el trainer?</summary>

Porque el trainer escribe en &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.data&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; en memoria y &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.text&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; no cambia.

</details>
## Lo que acabas de aprender

Tres detecciones, tres señales distintas: el hash de `.text` ve parches en disco; el rango ve valores imposibles en memoria; el servidor ve estados que el cliente no debería poder producir nunca. Cada una tiene un coste bajo y un límite claro.

La conclusión práctica es que la detección más fuerte es la que no depende del cliente: validar en servidor. Las otras dos son baratas y complementarias, pero se pueden saltar con relativa facilidad.

## Cómo se corrige

El hash se corrige comprobando que el offset y el tamaño de `.text` son los que da `readelf`: si el script leyera otra sección, el hash no coincidiría ni con el binario original. El parche se corrige verificando que el byte modificado está dentro de `.text` y que el hash cambia; si no cambia, el `dd` escribió fuera de la sección.

La validación de rango se corrige con casos límite: 0, 100, 101 y -1. Y el ejercicio de coherencia se corrige añadiendo una regla que cruce dos campos, como «salud 999 sin poción usada», que es lo que hace un anti-cheat de servidor de verdad.

## Ejercicios

1. Calcula el hash de `.data` en vez de `.text` y comprueba que el trainer no lo cambia en disco.
2. Añade al servidor una comprobación de coherencia (salud 999 sin poción) y mira cómo la rechaza.
3. Mide el tiempo de 1000 comprobaciones de rango y compáralo con el hash.

## Para profundizar

- [Trainer](03-trainer-lectura-escritura.md) y [Estado en memoria](02-estado-en-memoria.md).
- [La frontera](01-frontera-legal.md).
- Documentación de Yama y de `/proc` para las señales del proceso.

## Fuentes

- Salidas capturadas con Python 3.13, binutils y GCC 14.2.0 sobre `labs/gamehack/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
