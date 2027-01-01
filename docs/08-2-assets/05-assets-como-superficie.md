# Assets como superficie de ataque: fuzzear tu parser

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 08.2/01 a 08.2/04

```text
$ python3 fuzz.py parse_bundle_vuln.py
parser=parse_bundle_vuln.py casos=500 con_traceback=22
  caso 37: struct.error: unpack_from requires a buffer of at least 14 bytes for unpacking 10 bytes at offset 4 (actual buffer size is 9)
$ python3 fuzz.py parse_bundle.py
parser=parse_bundle.py casos=500 con_traceback=0
```

Un parser de assets recibe datos que el propio analista no controla: mods, descargas, servidores. Si no valida longitudes y offsets, un fichero malformado lo rompe. Esta página fuzzea el parser del laboratorio, encuentra 22 casos que lo rompen, aplica la corrección y comprueba que los 22 desaparecen. Es el mismo ciclo que se hace con un parser en C++, pero en Python y sobre bytes propios.

## Qué vas a saber hacer

- Explicar por qué un parser de assets es superficie de ataque.
- Escribir un fuzzer por mutación y clasificar los resultados.
- Distinguir un traceback de un error controlado.
- Corregir un parser con validaciones de longitud y rango.
- Enumerar los fallos clásicos y las reglas de validación.

## Paso 1 — Por qué el parser es superficie de ataque

```bash
python3 -c "print('el parser lee datos que el atacante controla: mods, descargas, servidores')"
```

**Antes de ejecutarlo.** ¿Quién decide el contenido de un asset que descarga un juego?

**Qué deberías ver.**

```text
el parser lee datos que el atacante controla: mods, descargas, servidores
```

El motor no solo lee sus propios ficheros: también lee mods del usuario, paquetes descargados y, a veces, datos que llegan de un servidor. Todo eso pasa por un parser escrito en C++ que reserva memoria y copia según los tamaños que declara el fichero. Si esos tamaños no se validan, el parser es la puerta de entrada.

Los fallos clásicos son cinco: longitud no validada (desbordamiento en heap o pila), desbordamiento de entero al multiplicar (reserva pequeña, copia grande), offset fuera de rango (lectura arbitraria), deserialización insegura (código o scripts) y recursión sin límite (agotamiento de pila).

Esa lista de fallos es la misma que se estudia en las páginas de 10 para binarios, aplicada a un formato de datos: el parser es código que procesa entrada no confiable, y por eso se le aplican las mismas reglas.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué un parser de assets es más peligroso que un lector de configuración?</summary>

Porque los tamaños que declara el fichero deciden cuánta memoria se reserva y cuánto se copia.

</details>
## Paso 2 — El fuzzer por mutación

```bash
sed -n '1,18p' fuzz.py
```

**Antes de ejecutarlo.** El fuzzer muta bytes al azar y ejecuta el parser. ¿Cómo clasifica el resultado?

**Qué deberías ver.**

```text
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
```

El fuzzer copia el bundle de laboratorio, cambia de uno a cuatro bytes al azar, guarda el caso y ejecuta el parser. Si la salida de error contiene `Traceback`, lo cuenta como fallo. La semilla es fija (`random.seed(1)`) para que el resultado sea siempre reproducible: los mismos 500 casos cada vez.

Ese fuzzer es deliberadamente tonto: no entiende el formato en absoluto, solo muta bytes al azar sin criterio. Y aun así encuentra fallos, porque los parsers suelen confiar en los contadores del fichero.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué condición cuenta el fuzzer como fallo y por qué la semilla es fija?</summary>

Un &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;Traceback&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; en la salida de error; la semilla fija hace reproducible el conjunto de casos.

</details>
## Paso 3 — El parser vulnerable

```bash
python3 fuzz.py parse_bundle_vuln.py
```

**Antes de ejecutarlo.** `parse_bundle_vuln.py` es la primera versión del parser, sin la validación del número de bloques. ¿Cuántos casos lo rompen?

**Qué deberías ver.**

```text
parser=parse_bundle_vuln.py casos=500 con_traceback=22
  caso 37: struct.error: unpack_from requires a buffer of at least 14 bytes for unpacking 10 bytes at offset 4 (actual buffer size is 9)
  caso 56: struct.error: unpack_from requires a buffer of at least 34 bytes for unpacking 10 bytes at offset 24 (actual buffer size is 24)
  caso 66: struct.error: unpack_from requires a buffer of at least 34 bytes for unpacking 10 bytes at offset 24 (actual buffer size is 24)
```

22 de los 500 casos acaban en un `struct.error`: el contador de bloques dice que hay más bloques de los que caben en el índice, y el parser intenta leer una entrada que no existe. En Python es una excepción; en C++ sería una lectura fuera del búfer, que es un fallo de memoria explotable.

Los tres casos que se muestran aquí son representativos del resto: el offset 4 es donde empieza la primera entrada y el offset 24 donde empieza la segunda. El contador inflado hace que el parser pida una entrada más allá del final.

Ese resultado es la prueba directa de que el parser confiaba ciegamente en el contador de bloques que venía escrito en la cabecera del propio fichero de entrada sin comprobar absolutamente nada de nada: no comprobaba que el contador cupiera en el índice. En C++ ese mismo fallo sería una lectura fuera de rango, y con suerte un `SIGSEGV`; con mala suerte, una dirección de memoria controlada por el atacante.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué campo del fichero provoca el fallo y qué hace el parser con él?</summary>

El contador de bloques; el parser lo usa para recorrer el índice sin comprobar que cabe.

</details>
## Paso 4 — La corrección

```bash
grep -n -A3 "numero de bloques" parse_bundle.py
python3 fuzz.py parse_bundle.py
```

**Antes de ejecutarlo.** La corrección añade dos comprobaciones antes del bucle. ¿Cuáles?

**Qué deberías ver.**

```text
    if n > 1024 or 4 + 10 * n > len(info):
        sys.exit(f"numero de bloques invalido: {n}")
parser=parse_bundle.py casos=500 con_traceback=0
```

Dos comprobaciones sencillas: que el número de bloques no supera un límite razonable (1024) y que el espacio que ocupan (`4 + 10 * n`) cabe en el índice. Con eso, los 22 casos pasan a ser errores controlados con mensaje, y el fuzzer da cero tracebacks.

Ese es el ciclo completo de trabajo: fuzzear, encontrar, corregir y volver a fuzzear. La corrección no es un parche para un caso concreto, sino una validación general que cubre todos los contadores inflados posibles.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos comprobaciones se añaden y cuántos tracebacks quedan?</summary>

<code>n &gt; 1024</code> y <code>4 + 10 * n &gt; len(info)</code>; quedan cero tracebacks.

</details>
## Paso 5 — El `.pak`, que ya estaba validado

```bash
python3 - <<'EOF'
import random, subprocess, sys
base = open("juego.pak", "rb").read()
random.seed(2)
crashes = 0
for i in range(300):
    b = bytearray(base)
    for _ in range(random.randint(1, 4)):
        b[random.randrange(len(b))] = random.randrange(256)
    open("/workspace/tmp/caso.pak", "wb").write(b)
    r = subprocess.run([sys.executable, "extraer_pak.py", "/workspace/tmp/caso.pak"],
                       capture_output=True, text=True)
    if "Traceback" in r.stderr:
        crashes += 1
print("casos=300 con_traceback=", crashes)
EOF
```

**Antes de ejecutarlo.** El parser del `.pak` ya validaba magia, rangos y SHA-1. ¿Cuántos casos lo rompen?

**Qué deberías ver.**

```text
casos=300 con_traceback= 0
```

Cero. El parser del `.pak` se escribió con las validaciones desde el principio: magia, rango del índice, SHA-1 y rango de cada entrada. El fuzzer no encuentra nada porque no hay nada que encontrar en esas 300 mutaciones.

Eso no prueba que sea seguro: solo prueba que aguanta este tipo de mutaciones aleatorias. Un fuzzer con conocimiento del formato (que sepa dónde están los campos) encontraría más.

Ese cero es un buen resultado, aunque no constituye una garantía absoluta: el fuzzer solo ha probado mutaciones aleatorias de uno a cuatro bytes. Un fuzzer que entienda el formato, o que use un corpus de ficheros reales, encontraría más caminos.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el parser del `.pak` no falla con las mutaciones?</summary>

Porque valida magia, rangos y SHA-1 antes de leer.

</details>
## Paso 6 — Reglas de validación y ética

```bash
python3 -c "
reglas = ['longitud <= tamano del fichero', 'offset + longitud <= limite',
          'contador <= maximo', 'sin recursion sin limite', 'sin deserializacion insegura']
for r in reglas: print('-', r)"
```

**Antes de ejecutarlo.** ¿Qué reglas aplica un parser seguro antes de reservar o copiar?

**Qué deberías ver.**

```text
- longitud <= tamano del fichero
- offset + longitud <= limite
- contador <= maximo
- sin recursion sin limite
- sin deserializacion insegura
```

Cinco reglas prácticas. La primera y la segunda son las que han aparecido en esta página: toda longitud se compara con el tamaño del fichero y todo par offset+longitud se compara con el límite de su región. La tercera limita contadores antes de reservar. La cuarta pone un tope a la recursión. La quinta evita formatos que ejecutan código al deserializar.

Y la ética de siempre: se fuzzea el parser propio, nunca el de un juego ajeno. Encontrar un fallo en un software de terceros y publicarlo sin avisar es otra cosa; aquí el objetivo es que el lector sepa escribir parsers que no se rompan.

Esa lista de reglas se puede convertir fácilmente en una checklist de revisión: por cada campo que se lee, preguntar si se compara con el tamaño; por cada reserva, si el tamaño puede desbordarse; por cada bucle, si el contador tiene tope.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos reglas han aparecido en el fuzzing de esta página?</summary>

Longitud contra tamaño del fichero y offset+longitud contra el límite.

</details>
## Lo que acabas de aprender

Un parser de assets es superficie de ataque porque lee datos que el atacante controla. El fuzzer por mutación encuentra fallos baratos: 22 de 500 casos rompían el parser sin validación. La corrección es validar contadores, longitudes y rangos antes de leer o reservar, y volver a fuzzear para confirmar.

El `.pak` ya validado da cero fallos, lo que no significa que sea seguro, sino que aguanta estas mutaciones aleatorias concretas.

## Ejercicios

1. Cambia la semilla del fuzzer y mira si aparecen casos distintos.
2. Añade una validación de que `size` coincide con el tamaño del fichero y vuelve a fuzzear.
3. Escribe un fuzzer para `parse_metadata.py` y corrige lo que encuentre.

## Para profundizar

- [Unity y AssetBundle](02-unity-assetbundle.md) y [Unreal `.pak`](03-unreal-pak.md).
- [IL2CPP y metadatos](04-il2cpp-metadatos.md).
- Documentación de AFL++ y libFuzzer (verificar licencia de cada fuente).

## Fuentes

- Salidas capturadas con Python 3.13 sobre `labs/assets/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
