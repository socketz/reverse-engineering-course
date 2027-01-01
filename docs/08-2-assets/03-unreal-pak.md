# Unreal: el formato `.pak` y su índice al final

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 08.2/01, 08.2/02

```text
$ python3 extraer_pak.py juego.pak
Config/DefaultGame.ini offset=0 size=40
Content/Tabla.csv offset=40 size=39
$ python3 extraer_pak.py juego.pak Config/DefaultGame.ini
[Online]
Servidor=http://localhost:8080
$ python3 extraer_pak.py /workspace/tmp/malo.pak
magic incorrecto: 0x5a6f121e
```

Un `.pak` de Unreal guarda su índice al final del fichero, detrás de una estructura `FPakInfo` de 44 bytes. El pie dice dónde empieza el índice, cuánto mide y cuál es su SHA-1. Esta página valida el pie, comprueba el hash, lista las entradas y extrae una: el mismo recorrido que hace el motor, pero en Python y sobre un fichero propio.

## Qué vas a saber hacer

- Localizar y leer `FPakInfo` en los últimos 44 bytes.
- Validar la magia y el SHA-1 del índice.
- Recorrer las entradas del índice y comprobar sus rangos.
- Extraer una entrada por nombre.
- Explicar qué le falta al parser para un `.pak` real.

## Paso 1 — El pie `FPakInfo`

```bash
xxd juego.pak | tail -3
```

**Antes de ejecutarlo.** Los últimos 44 bytes son el pie. ¿Qué campos tiene?

**Qué deberías ver.**

```text
000000b0: 0800 0000 4f00 0000 0000 0000 5d00 0000  ....O.......]...
000000c0: 0000 0000 76ca e373 7574 0db8 b417 9859  ....v..sut.....Y
000000d0: 8a3d 0fe6 1397 7a21                      .=....z!
```

`e1 12 6f 5a` es la magia `0x5A6F12E1` en little-endian, seguida de la versión 8 (`08 00 00 00`), el offset del índice (`0x4f` = 79, dos enteros de 64 bits), el tamaño del índice (`0x5d` = 93) y 20 bytes de SHA-1. El orden es magia, versión, offset, tamaño, hash.

Ese pie se lee siempre desde el final mismo del fichero: `len(d) - 44`. No hace falta buscar la magia en el fichero, aunque siempre se puede comprobar que aparece ahí.

Ese `0x4f` y `0x5d` son la clave del formato: con ellos se sabe que el cuerpo ocupa 79 bytes, el índice 93 y el pie 44, y que la suma es 216, el tamaño del fichero. Si esa suma no cuadra, el `.pak` está truncado o tiene bytes de más.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos bytes ocupa `FPakInfo` y en qué orden están sus campos?</summary>

44 bytes: magia (4), versión (4), offset (8), tamaño (8) y SHA-1 (20).

</details>
## Paso 2 — Validar la magia

```bash
python3 - <<'EOF'
d = bytearray(open("juego.pak", "rb").read())
d[-44] ^= 0xff
open("/workspace/tmp/malo.pak", "wb").write(d)
EOF
python3 extraer_pak.py /workspace/tmp/malo.pak
```

**Antes de ejecutarlo.** Se cambia el primer byte del pie. ¿Qué hace el parser?

**Qué deberías ver.**

```text
magic incorrecto: 0x5a6f121e
```

El parser lee la magia, comprueba que no es `0x5A6F12E1` y sale con un mensaje que incluye el valor encontrado. Ese detalle de imprimir el valor encontrado es lo que permite distinguir a simple vista un fichero que no es un `.pak` de uno que está corrupto.

La magia es lo primero que se valida porque es lo más barato de comprobar: solo son cuatro bytes al final. Si no coincide, no tiene sentido leer el resto del pie.

Ese mismo mensaje aparecería también si el fichero no fuera un `.pak` en absoluto: el parser no distingue entre «no es un pak» y «es un pak con la magia rota», y no hace falta que lo haga. Lo importante es que no intenta interpretar el resto.

Ese orden de validaciones —magia, rangos, hash, entradas— va de lo más barato a lo más caro, y cada paso descarta lo que el siguiente no podría manejar.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué se valida la magia antes que el SHA-1?</summary>

Porque es lo más barato y descarta ficheros que no son &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.pak&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>
## Paso 3 — El SHA-1 del índice

```bash
python3 - <<'EOF'
d = bytearray(open("juego.pak", "rb").read())
d[85] ^= 0xff
open("/workspace/tmp/idx.pak", "wb").write(d)
EOF
python3 extraer_pak.py /workspace/tmp/idx.pak
```

**Antes de ejecutarlo.** Se cambia un byte dentro del índice. ¿El parser lo detecta?

**Qué deberías ver.**

```text
sha1 del indice no coincide
```

El índice se lee con `off` y `size`, se calcula su SHA-1 y se compara con los 20 bytes del pie. Al cambiar un byte, el hash cambia y el parser rechaza el fichero antes de interpretar el JSON.

Esa comprobación de integridad es la que impide que un índice manipulado pase por bueno. En un `.pak` real el hash es también SHA-1 y cubre el índice completo; si el motor lo valida, un `.pak` parcheado sin recalcular el hash no se carga.

Ese valor de hash SHA-1 es justo el que se recalcula al parchear un `.pak`: si se cambia una entrada del índice sin actualizar el SHA-1, el motor rechaza el paquete. Y si se cambia un byte del cuerpo, el hash del índice no cambia, porque el índice no cubre el cuerpo; cada entrada tiene su propio hash en un `.pak` real.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué cubre el SHA-1 del pie: el cuerpo, el índice o el fichero entero?</summary>

El índice.

</details>
## Paso 4 — Listar las entradas

```bash
python3 extraer_pak.py juego.pak
```

**Antes de ejecutarlo.** El índice es un JSON con rutas, offsets y tamaños. ¿Cuántas entradas hay y dónde empieza cada una?

**Qué deberías ver.**

```text
Config/DefaultGame.ini offset=0 size=40
Content/Tabla.csv offset=40 size=39
```

Dos entradas en el índice. La primera empieza en 0 y mide 40 bytes; la segunda empieza en 40 y mide 39. La suma, 79, es justo el offset del índice: el cuerpo está pegado al índice.

El parser comprueba que cada entrada cae antes del índice (`offset + size <= off`). Sin esa comprobación, un índice con un offset enorme haría que la extracción leyera fuera del cuerpo.

Ese recorrido de entradas es el que se usa para inventariar un `.pak`: rutas, tamaños y offsets. Con ese inventario se decide qué extraer: primero los `.ini` y `.csv`, después los assets grandes.

<details class="checkpoint">
<summary>Checkpoint: ¿Cómo se comprueba que una entrada no se sale del cuerpo?</summary>

Comprobando que &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;offset + size&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; no supera el offset del índice.

</details>
## Paso 5 — Extraer una entrada

```bash
python3 extraer_pak.py juego.pak Config/DefaultGame.ini
python3 extraer_pak.py juego.pak Content/Tabla.csv
```

**Antes de ejecutarlo.** La extracción busca el nombre en el índice y copia `size` bytes desde `offset`. ¿Qué contienen las dos entradas?

**Qué deberías ver.**

```text
[Online]
Servidor=http://localhost:8080
id,nombre,valor
1,espada,10
2,escudo,4
```

El `.ini` y el `.csv` salen tal cual se metieron en el contenedor. En un `.pak` real, la extracción es igual pero el índice no es JSON: es una estructura serializada con `FString` (longitud + bytes) para las rutas y un `FPakEntry` por archivo con offset, tamaño comprimido, tamaño sin comprimir, método de compresión y hash.

Con el índice real, el mismo par `offset`/`size` sirve para extraer cualquier entrada; lo único que cambia es cómo se lee el índice.

Ese `.ini` es el ejemplo de por qué la configuración es rentable: una URL de servidor en texto plano, sin desensamblar nada, y una tabla de balance que se puede leer con un editor. En un `.pak` real, la misma extracción da los `.ini` de configuración del proyecto y las tablas de datos.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos datos del `.ini` y el `.csv` son los más útiles en un análisis?</summary>

Una URL de servidor y una tabla de balance.

</details>
## Paso 6 — Qué le falta al parser para un `.pak` real

```bash
python3 -c "
d = open('juego.pak','rb').read()
print('cuerpo+indice+pie =', len(d))
print('pie =', 44, 'indice =', 93, 'cuerpo =', len(d) - 44 - 93)"
```

**Antes de ejecutarlo.** El parser del laboratorio usa JSON. ¿Qué habría que cambiar para un `.pak` de Unreal?

**Qué deberías ver.**

```text
cuerpo+indice+pie = 216
pie = 44 indice = 93 cuerpo = 79
```

Faltan tres cosas. Primera, leer el índice como estructura serializada: `FString` para cada ruta y `FPakEntry` con sus campos, en lugar de JSON. Segunda, soportar la compresión por entrada (zlib, LZ4) según el método declarado. Tercera, tener en cuenta la versión del pie: los campos de `FPakEntry` cambian entre versiones de Unreal, y una versión desconocida puede hacer fallar la lectura.

Ese es el mismo patrón que en Unity: el laboratorio reproduce la forma, y adaptar el parser a un formato real es cambiar la lectura del índice y añadir descompresión.

Ese cálculo de cuerpo, índice y pie es la primera comprobación básica de integridad: si `cuerpo + indice + pie` no es el tamaño del fichero, algo no cuadra. Y sirve para saber cuánto ocupa cada parte antes de intentar leerla.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué tres cosas faltan para abrir un `.pak` real?</summary>

Leer el índice serializado, descomprimir entradas y contemplar la versión.

</details>
## Lo que acabas de aprender

El `.pak` se lee desde el final: pie de 44 bytes con magia, versión, offset, tamaño y SHA-1 del índice. Validar magia y hash antes de interpretar el índice evita procesar datos corruptos o manipulados. El índice da la ruta, el offset y el tamaño de cada entrada; con esos datos se extrae cualquiera de ellas.

La diferencia con el laboratorio está en el formato del índice y en la compresión, no en el método. Un lector que haya hecho este recorrido con un `.pak` propio sabe qué buscar en uno real: el pie, el hash y las entradas.

## Cómo se corrige

La validación del pie se corrige mirando que el mensaje incluya el valor encontrado: `magic incorrecto: 0x5a6f121e` dice qué se leyó, no solo que falló. La del hash se corrige comprobando que el byte modificado está dentro del rango `[off, off+size)` y no en el cuerpo; si se cambia el cuerpo, el SHA-1 del índice no debe cambiar.

El ejercicio del offset fuera de rango se corrige añadiendo la comprobación de que cada entrada cae antes del índice, que es la que ya tiene el parser. Y el de añadir una entrada se corrige regenerando el `.pak` con `hacer_pak.py`, que recalcula el índice y el SHA-1.

## Ejercicios

1. Cambia el SHA-1 del pie por otro y comprueba el mensaje del parser.
2. Añade una entrada al `.pak` con `hacer_pak.py` y mira cómo cambian el índice y el SHA-1.
3. Escribe un índice con un offset fuera de rango y comprueba que el parser lo rechaza.

## Para profundizar

- [Arquitectura de un motor](01-arquitectura-de-motor.md) y [Unity y AssetBundle](02-unity-assetbundle.md).
- Documentación comunitaria del formato `.pak` de Unreal (verificar licencia de cada fuente).
- [Assets como superficie de ataque](05-assets-como-superficie.md).

## Fuentes

- Salidas capturadas con Python 3.13 y `xxd` sobre `labs/assets/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
