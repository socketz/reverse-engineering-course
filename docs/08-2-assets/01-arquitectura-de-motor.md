# Arquitectura de un motor: dónde vive cada dato

**Nivel:** intermedio · **Duración:** 2 h · **Prerrequisitos:** 01, 05, 06

```text
$ python3 hacer_bundle.py bundle.unity3d
escrito bundle.unity3d: 145 bytes, 2 bloques
$ python3 parse_bundle.py bundle.unity3d
version=6 unity=5.x.x rev=2021.3.0f1 size=145 flags=0x0
blocksInfo=24/24 bloques=2
  bloque 0: sin_comprimir=46 comprimido=46 flags=0x0
  bloque 1: sin_comprimir=38 comprimido=38 flags=0x0
```

Un juego tiene dos mitades: el código que ejecuta y los datos que consume. El código se analiza como cualquier binario; los datos viven en contenedores con formato propio, y a veces contienen la configuración más rentable del análisis. Esta página monta el laboratorio de assets: dos contenedores propios, un `.unity3d` y un `.pak`, y los primeros comandos para mirarlos.

## Qué vas a saber hacer

- Explicar la división entre código, datos y configuración en un motor.
- Generar dos contenedores de laboratorio reproducibles.
- Leer una cabecera con `xxd` y localizar sus campos.
- Distinguir lo que es formato real de lo que es simplificación del laboratorio.
- Justificar por qué la configuración es el primer sitio donde realmente conviene mirar siempre primero de todo ello primero.

## El laboratorio

`labs/assets/` contiene seis scripts en Python: dos generadores (`hacer_bundle.py`, `hacer_pak.py`), dos parsers (`parse_bundle.py`, `parse_pak.py`) y un fuzzer (`fuzz.py`), más un arnés de prueba. No hace falta Unity ni Unreal: los contenedores se construyen byte a byte.

```bash
cd labs/assets
python3 hacer_bundle.py bundle.unity3d
python3 hacer_pak.py juego.pak
ls -l bundle.unity3d juego.pak
```

Salida:

```text
escrito bundle.unity3d: 145 bytes, 2 bloques
escrito juego.pak: cuerpo=79 indice=93 en 79
-rw-r--r-- 1 root root 145 bundle.unity3d
-rw-r--r-- 1 root root 216 juego.pak
```

## Paso 1 — Código, datos y configuración

**Antes de ejecutarlo.** En un motor, ¿dónde buscarías el balance de un arma, una URL de servidor y la función que aplica el daño?

**Qué deberías ver.** No hay salida: es una pregunta de diseño. La respuesta orienta todo el módulo.

```text
bucle principal:
  input -> update (tick fijo) -> render
                 |
                 +-- escena: entidades, componentes
                 +-- recursos: mallas, texturas, audio, tablas
                 +-- configuracion: balance, rutas, URLs
```

El daño se aplica en el código, es decir, en el ejecutable o en las DLL y los `.so`. El balance, la URL y las rutas están en los datos. Y la configuración —`.ini`, `.json`, `.csv`— es la parte más rentable: se lee sin desensamblar, se cambia sin recompilar y a veces revela endpoints internos.

Ese reparto entre lógica y datos no es exclusivo de los juegos: cualquier aplicación con recursos externos tiene la misma forma. Lo que cambia es el formato del contenedor.

Ese reparto entre lógica y datos no es exclusivo de los juegos: cualquier aplicación con recursos externos tiene la misma forma. Lo que cambia es el formato del contenedor, y por eso el método —localizar el contenedor, leer su índice, extraer la configuración— se repite en todos los motores.

<details class="checkpoint">
<summary>Checkpoint: ¿En cuál de las tres capas está el balance de un arma y por qué es rentable?</summary>

En los datos; se lee y se cambia sin descompilar.

</details>
## Paso 2 — La cabecera del bundle, byte a byte

```bash
xxd bundle.unity3d | head -4
```

**Antes de ejecutarlo.** El fichero empieza por `UnityFS`. ¿Qué viene después de la magia?

**Qué deberías ver.**

```text
00000000: 556e 6974 7946 5300 0000 0006 352e 782e  UnityFS.....5.x.
00000010: 7800 3230 3231 2e33 2e30 6631 0000 0000  x.2021.3.0f1....
00000020: 0000 0000 9100 0000 1800 0000 1800 0000  ................
00000030: 0000 0000 0200 0000 2e00 0000 2e00 0000  ................
```

`55 6e 69 74 79 46 53 00` es `UnityFS\0`. Después, `00 00 00 06` es la versión 6 en big-endian. En `0x0c` empieza `5.x.x\0` y en `0x12` `2021.3.0f1\0`: dos cadenas terminadas en cero. En `0x1d` está el tamaño total (`0x91` = 145) como entero de 64 bits, seguido de `0x18` (24) dos veces —tamaño comprimido y sin comprimir del índice de bloques— y `flags = 0`.

Ese orden exacto —magia, versión, dos cadenas, tamaño y tres enteros— es la cabecera de un `UnityFS` real. Lo que cambia en un bundle comercial real es que `flags` no es cero y el índice de bloques va comprimido (LZ4 o LZMA).

<details class="checkpoint">
<summary>Checkpoint: ¿En qué offset empieza la versión y cuántos bytes ocupa?</summary>

En el offset &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0x08&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;; ocupa 4 bytes.

</details>
## Paso 3 — El índice de bloques

```bash
python3 parse_bundle.py bundle.unity3d
```

**Antes de ejecutarlo.** Tras la cabecera hay un índice con el número de bloques y, por cada uno, tamaños y flags. ¿Cuántos bloques declara?

**Qué deberías ver.**

```text
version=6 unity=5.x.x rev=2021.3.0f1 size=145 flags=0x0
blocksInfo=24/24 bloques=2
  bloque 0: sin_comprimir=46 comprimido=46 flags=0x0
  bloque 1: sin_comprimir=38 comprimido=38 flags=0x0
```

Dos bloques, de 46 y 38 bytes, con tamaño comprimido igual al sin comprimir porque `flags = 0`. El índice de bloques ocupa 24 bytes en total: 4 del contador y 10 por bloque (dos enteros de 32 bits y un `flags` de 16).

Esa es la estructura que se repite en casi todos los contenedores de assets: cabecera, índice y cuerpo. Con el índice se sabe dónde empieza cada bloque y cuánto ocupa sin necesidad de recorrer el fichero entero de principio a fin.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos bytes ocupa cada entrada del índice y por qué?</summary>

10 bytes: dos enteros de 32 bits y un &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;flags&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; de 16.

</details>
## Paso 4 — El `.pak` y su pie

```bash
xxd juego.pak | tail -3
```

**Antes de ejecutarlo.** El `.pak` guarda su índice al final, con una estructura `FPakInfo` de 44 bytes. ¿Qué hay en esos últimos bytes?

**Qué deberías ver.**

```text
000000b0: 0800 0000 4f00 0000 0000 0000 5d00 0000  ....O.......]...
000000c0: 0000 0000 76ca e373 7574 0db8 b417 9859  ....v..sut.....Y
000000d0: 8a3d 0fe6 1397 7a21                      .=....z!
```

Los últimos 44 bytes son `FPakInfo`: magia `0x5A6F12E1` (`e1 12 6f 5a` en little-endian), versión 8, offset del índice (`0x4f` = 79), tamaño del índice (`0x5d` = 93) y un SHA-1 de 20 bytes. El índice está antes del pie, no después.

Que el índice vaya al final es una decisión de diseño: el motor puede añadir archivos al final del `.pak` sin reescribir el cuerpo, y el pie siempre está en los últimos 44 bytes.

Ese pie de 44 bytes es también el punto de entrada de cualquier análisis: si un fichero termina en `e1 12 6f 5a`, es un `.pak`, y los dos enteros que siguen dicen dónde está el índice. Sin ese pie, habría que buscar la estructura a ciegas.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el índice de un `.pak` está al final y no al principio?</summary>

Porque el motor puede añadir entradas al final sin reescribir el cuerpo.

</details>
## Paso 5 — La configuración dentro del contenedor

```bash
python3 parse_pak.py juego.pak
python3 -c "
d=open('juego.pak','rb').read()
print(d[:79].decode())"
```

**Antes de ejecutarlo.** El `.pak` contiene un `.ini` y un `.csv`. ¿Qué dice el `.ini`?

**Qué deberías ver.**

```text
version=8 indice_en=79 tam=93 sha1_ok=True
  Config/DefaultGame.ini offset=0 size=40
  Content/Tabla.csv offset=40 size=39
[Online]
Servidor=http://localhost:8080
id,nombre,valor
1,espada,10
2,escudo,4
```

El `.ini` tiene una sección `[Online]` con una URL y el `.csv` una tabla de tres columnas. En un juego real, esa URL sería un endpoint interno y la tabla el balance. Nada de eso está en el código: está en datos que se leen con un parser de 20 líneas.

Ese es precisamente el motivo principal por el que la configuración es lo primero que se mira en un juego: no requiere desensamblar, y un cambio de valor se prueba en segundos.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos datos rentables aparecen en el `.ini` y el `.csv` del laboratorio?</summary>

Una URL de servidor y una tabla de balance.

</details>
## Paso 6 — Lo que es real y lo que es del laboratorio

```bash
python3 -c "
import struct
d=open('bundle.unity3d','rb').read()
print('magia', d[:8])
print('version', struct.unpack_from('>I', d, 8)[0])
print('flags', struct.unpack_from('>I', d, len(d)-4)[0] if False else 'ver parser')"
```

**Antes de ejecutarlo.** ¿Qué partes de estos ficheros se corresponden con el formato real y cuáles son una simplificación?

**Qué deberías ver.**

```text
magia b'UnityFS\x00'
version 6
flags ver parser
```

La cabecera del bundle es la real: magia, versión, dos cadenas, tamaño y los tres enteros. El cuerpo es una simplificación: los bloques no van comprimidos y el índice de bloques es un contador seguido de entradas fijas, en lugar del formato con `flags` y compresión LZ4/LZMA de Unity. El `.pak` es igual: el pie `FPakInfo` es el real, pero el índice es JSON en claro en vez de la estructura serializada de Unreal.

Decirlo así importa mucho: un parser escrito solo contra el laboratorio no abre ningún bundle comercial real. Lo que se aprende es la forma —cabecera, índice, cuerpo, pie— y el método para leerla; adaptarlo a un formato real es cambiar el parser del índice, no el enfoque.

Esa honestidad sobre el laboratorio es parte del método: se aprende la forma con bytes propios y se advierte de que el parser no es universal. Un lector que luego abra un bundle comercial tendrá que leer su versión y sus flags antes de tocar nada.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos partes del bundle son reales y qué parte está simplificada?</summary>

Reales: la cabecera del bundle y el pie del &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.pak&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;; simplificados: el índice y el cuerpo.

</details>
## Lo que acabas de aprender

Un motor separa código, datos y configuración. Los datos viven en contenedores con cabecera, índice y cuerpo; el índice puede estar al principio (UnityFS) o al final (`.pak`). La configuración en claro dentro del contenedor es el punto más rentable del análisis.

El laboratorio reproduce la forma de esos contenedores con generadores propios y ficheros pequeños, de modo que el parser se escribe contra bytes conocidos y se puede romper a voluntad en la página de fuzzing, sin depender de un juego instalado.

## Ejercicios

1. Cambia el texto del bundle en `hacer_bundle.py` y comprueba que el tamaño total cambia.
2. Añade un tercer bloque al bundle y mira cómo cambia `blocksInfo`.
3. Añade una entrada al `.pak` y comprueba que el índice y el SHA-1 se recalculan.

## Para profundizar

- [Unity y AssetBundle](02-unity-assetbundle.md) y [Unreal `.pak`](03-unreal-pak.md).
- [Assets como superficie de ataque](05-assets-como-superficie.md).
- Documentación comunitaria de formatos Unity y Unreal (verificar licencia de cada fuente).

## Fuentes

- Salidas capturadas con Python 3.13 y `xxd` sobre `labs/assets/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
