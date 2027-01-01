# Unity y AssetBundle: cabecera, bloques y extracción

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 08.2/01, 01

```text
$ python3 extraer_bundle.py bundle.unity3d | head -2
bytes=84 sha256=1f4c2b2816c38613
hola desde el bundle
$ head -c 60 bundle.unity3d > /workspace/tmp/trunc.unity3d
$ python3 extraer_bundle.py /workspace/tmp/trunc.unity3d
blocksInfo fuera de rango
```

Un `AssetBundle` de Unity es un contenedor `UnityFS`: cabecera, índice de bloques y cuerpo. Con el índice se sabe cuántos bloques hay, cuánto ocupa cada uno y si va comprimido. Esta página extrae el contenido del bundle del laboratorio, comprueba el resultado con un hash y mira qué habría que añadir para abrir uno real.

## Qué vas a saber hacer

- Leer los campos de la cabecera `UnityFS` y su orden.
- Interpretar el campo `flags` y distinguir compresión de disposición.
- Extraer los bloques y verificar el contenido con SHA-256.
- Provocar y leer un error controlado con un fichero truncado.
- Explicar qué le falta al parser para un bundle comercial.

## Paso 1 — La cabecera, campo a campo

```bash
python3 parse_bundle.py bundle.unity3d
```

**Antes de ejecutarlo.** El parser lee magia, versión, dos cadenas y cuatro números. ¿Qué valor tiene cada uno?

**Qué deberías ver.**

```text
version=6 unity=5.x.x rev=2021.3.0f1 size=145 flags=0x0
blocksInfo=24/24 bloques=2
  bloque 0: sin_comprimir=46 comprimido=46 flags=0x0
  bloque 1: sin_comprimir=38 comprimido=38 flags=0x0
```

La versión del formato es 6, la versión de Unity que lo generó es `5.x.x` y la revisión `2021.3.0f1`. `size` es el tamaño total del fichero (145 bytes), `blocksInfo` son los tamaños comprimido y sin comprimir del índice (24 y 24, porque no va comprimido) y `flags = 0`.

En un bundle real, `size` sirve para detectar ficheros truncados: si el tamaño declarado no coincide con el del fichero, algo falta. Y `blocksInfo` dice cuántos bytes hay que leer para obtener el índice.

Ese orden de campos es fijo en la versión 6: magia de 8 bytes, versión de 4, dos cadenas terminadas en cero y veinte bytes de enteros. Por eso el offset del índice se puede calcular a mano: 8 + 4 + 6 + 11 + 20 = 49. Si la versión de Unity tuviera otro tamaño de cabecera, el cálculo cambiaría y habría que leerla del propio fichero.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué significa que <code>blocksInfo</code> tenga el mismo valor comprimido y sin comprimir?</summary>

Que el índice de bloques no está comprimido.

</details>

## Paso 2 — El campo `flags`

```bash
python3 -c "
flags = 0
print('compresion:', flags & 0x3f)
print('blocksInfo al final:', bool(flags & 0x80))
print('info combinada:', bool(flags & 0x40))"
```

**Antes de ejecutarlo.** En el formato real, `flags` es una máscara de bits. ¿Qué bits usa?

**Qué deberías ver.**

```text
compresion: 0
blocksInfo al final: False
info combinada: False
```

Los bits bajos (`0x3f`) indican el algoritmo de compresión: 0 es sin compresión, 1 es LZMA, 2 y 3 son LZ4 y LZ4HC. El bit `0x80` dice que el índice de bloques está al final del fichero en lugar de detrás de la cabecera; el bit `0x40` que la información de bloques y la de directorio van juntas. En el laboratorio todos son cero: índice detrás de la cabecera y sin comprimir.

Ese campo es lo primero que hay que mirar en un bundle real: si los bits bajos no son cero, el parser necesita descomprimir antes de leer el índice.

Ese campo es también el que explica por qué un parser de laboratorio no abre un bundle comercial: con `flags = 0x03` los bloques van en LZ4 y el índice puede estar comprimido, así que leer los bytes tal cual da basura. Antes de escribir una sola línea de extracción hay que mirar `flags`.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué algoritmo indica el valor 0 en los bits bajos de <code>flags</code>?</summary>

Sin compresión.

</details>

## Paso 3 — Extraer los bloques

```bash
python3 extraer_bundle.py bundle.unity3d | head -3
```

**Antes de ejecutarlo.** Los datos empiezan justo después del índice. ¿Cuántos bytes salen y qué contienen?

**Qué deberías ver.**

```text
bytes=84 sha256=1f4c2b2816c38613
hola desde el bundle
hola desde el bundle
```

84 bytes de datos en total: 46 del primer bloque y 38 del segundo. El SHA-256 truncado a 16 hex sirve para comprobar que la extracción es reproducible: si se cambia el texto de origen, cambia el hash. Y el contenido es texto legible, porque el generador metió una cadena repetida.

El cálculo del offset es la parte que importa: los datos empiezan en `cabecera + blocksInfo`, y cada bloque se toma con su tamaño sin comprimir. Si un bloque declarara un tamaño mayor que el fichero, el parser tendría que rechazarlo antes de leer.

Ese cálculo de offsets es el mismo que se hace en un ELF con las secciones: una base más un desplazamiento. La diferencia es que aquí el índice está en el propio fichero y se lee antes que los datos, de modo que el parser puede reservar el espacio justo y comprobar que cabe.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos bytes se extraen y de qué dos bloques vienen?</summary>

84 bytes de datos en total: 46 del primer bloque y 38 del segundo.

</details>

## Paso 4 — Un fichero truncado

```bash
head -c 60 bundle.unity3d > /workspace/tmp/trunc.unity3d
python3 extraer_bundle.py /workspace/tmp/trunc.unity3d
echo "exit=$?"
```

**Antes de ejecutarlo.** El fichero cortado a 60 bytes no contiene el índice completo. ¿Qué hace el parser?

**Qué deberías ver.**

```text
blocksInfo fuera de rango
exit=1
```

El parser comprueba `o + cbis > len(d)` antes de leer el índice y sale con un mensaje, sin traceback. Esa comprobación de rango es la que faltaba en la primera versión del parser de la página 01 y la que el fuzzer de la página 05 encontró: sin ella, un contador de bloques inflado provoca un `struct.error` no controlado.

Un error controlado es también un resultado válido del parser: dice exactamente qué se esperaba y qué había en el fichero. Un traceback es siempre un fallo del parser, no del fichero de entrada.

Ese mismo patrón es el que se aplica en el fuzzer de la página 05: se mutan bytes al azar y se cuenta cuántos casos acaban en traceback. Cada traceback es una validación que falta; cada mensaje controlado es una validación que ya está.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el parser comprueba el rango antes de leer el índice?</summary>

Porque un índice que se sale del fichero provocaría una excepción no controlada.

</details>

## Paso 5 — Qué le falta al parser para un bundle real

```bash
python3 -c "
import struct
d = open('bundle.unity3d','rb').read()
print('bloques:', struct.unpack_from('>I', d, 49)[0])"
```

**Antes de ejecutarlo.** El parser del laboratorio no descomprime ni lee el directorio de assets. ¿Qué habría que añadir?

**Qué deberías ver.**

```text
bloques: 2
```

Faltan tres cosas. Primera, descomprimir el índice de bloques cuando `flags & 0x3f` no es cero: LZ4 o LZMA según el valor. Segunda, descomprimir cada bloque de datos con el algoritmo que indica su propio `flags`. Tercera, leer el directorio de assets, que en un bundle real es una estructura serializada con nombres, tipos y offsets de cada recurso.

Con esas tres piezas, el parser pasa de leer un formato de laboratorio a leer un bundle de Unity. Y sin ellas, lo que se tiene es un lector de cabeceras, que ya sirve para clasificar ficheros y detectar truncados.

Esa lista es también el plan de trabajo para un bundle real: primero se lee la cabecera y se comprueba la versión, después se descomprime el índice, luego se descomprimen los bloques y por último se interpreta el directorio. Cada paso se puede probar por separado con ficheros de laboratorio como los de esta página.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué tres piezas faltan para abrir un bundle real?</summary>

Descomprimir el índice, descomprimir los bloques y leer el directorio de assets.

</details>

## Paso 6 — Ética y alcance

```bash
python3 -c "print('solo builds propios o juegos open source')"
```

**Antes de ejecutarlo.** ¿Sobre qué bundles se practica esto?

**Qué deberías ver.**

```text
solo builds propios o juegos open source
```

Se analizan builds propios (un proyecto Unity compilado por ti) o juegos open source como SuperTuxKart. Extraer y redistribuir assets de un juego comercial no es parte del curso: es material con copyright. Y modificar assets en un juego multijugador en línea es cheating, no modding.

Esa frontera se decide antes de abrir el fichero, no después. El laboratorio existe para que la práctica se haga sobre bytes propios.

Esa regla es la misma que en el resto del curso: solo se analiza lo propio, lo libre o lo autorizado por escrito. Un bundle de un juego comercial se puede abrir para estudiar el formato si la ley local lo permite, pero no se redistribuyen sus assets ni se publican parches para jugar en línea.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos fuentes de bundles son legales para practicar?</summary>

Builds propios y juegos open source.

</details>

## Lo que acabas de aprender

Un `UnityFS` se lee en tres pasos: cabecera, índice de bloques y cuerpo. El campo `flags` dice si hay compresión y dónde está el índice; el índice da tamaños y offsets; el cuerpo son los datos. Un parser que valida rangos antes de leer convierte ficheros rotos en mensajes, no en tracebacks.

Para un bundle real faltan la descompresión (LZ4/LZMA) y el directorio de assets. Con eso, el mismo enfoque sirve para inspeccionar builds propios.

## Cómo se corrige

La extracción se corrige comparando el SHA-256 con el que se obtiene de los datos de origen: si `hacer_bundle.py` genera el texto y la extracción da el mismo hash, el parser lee lo que debe. Si el hash no coincide, el fallo está en el cálculo del offset de los datos o en el tamaño de los bloques.

El error del fichero truncado se corrige mirando que el mensaje sea explícito y que el código de salida no sea cero. Un parser que devuelve un traceback ante un fichero cortado no está validando; uno que devuelve «blocksInfo fuera de rango» sí. Y el ejercicio del bloque imposible se corrige añadiendo la comprobación de que la suma de los tamaños de los bloques no supera el tamaño del fichero.

## Ejercicios

1. Cambia el texto de `hacer_bundle.py` y comprueba que el SHA-256 de la extracción cambia.
2. Añade al parser la comprobación de que `size` coincide con el tamaño del fichero.
3. Genera un bundle con un bloque de tamaño imposible y mira qué hace el parser.

## Para profundizar

- [Arquitectura de un motor](01-arquitectura-de-motor.md) y [Unreal `.pak`](03-unreal-pak.md).
- Documentación comunitaria del formato UnityFS (verificar licencia de cada fuente).
- Proyectos open source como SuperTuxKart para practicar con builds propios.

## Fuentes

- Salidas capturadas con Python 3.13 sobre `labs/assets/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
