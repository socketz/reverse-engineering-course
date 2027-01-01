# Ejercicios del módulo 08.1: cinco cuentas sobre un APK

**Nivel:** intermedio · **Duración:** 2 h · **Prerrequisitos:** 08.1/01 a 08.1/05

```text
$ dexdump -f build/classes.dex | grep -E "file_size|method_ids_size|string_ids_size"
file_size           : 1356
string_ids_size     : 30
method_ids_size     : 11
$ strings -t x build/classes.dex | grep frida
    2b5 frida-server
$ python3 -c "import base64; print(base64.b64decode('47DEQpj8HBSa+/TImW+5JCeuQeRkm5NMpJWZG3hSuFU=').hex()[:16])"
e3b0c44298fc1c14
```

Un APK se mide, se cuenta y se decodifica de forma muy parecida a un ELF: cabecera del DEX, número de métodos, símbolos del `.so`, hashes de pinning y offsets de cadenas. Esta página resuelve cinco de esas cuentas sobre el APK de `labs/android/`.

## Qué vas a saber hacer

- Leer la cabecera de un DEX y sus contadores.
- Contar métodos y cadenas de un DEX.
- Localizar un símbolo JNI y su dirección.
- Decodificar un pin de certificate pinning.
- Calcular el offset de una cadena en el DEX.

## Paso 1 — La cabecera del DEX

```bash
dexdump -f build/classes.dex | head -16
```

**Antes de ejecutarlo.** Un DEX tiene una cabecera con magia, checksum y contadores. ¿Cuántos métodos y cadenas declara?

**Qué deberías ver.**

```text
Processing 'build/classes.dex'...
Opened 'build/classes.dex', DEX version '035'
DEX file header:
magic               : 'dex\n035\0'
checksum            : 5b7ba53b
signature           : 06c0...7a65
file_size           : 1356
header_size         : 112
string_ids_size     : 30
type_ids_size       : 10
proto_ids_size      : 8
field_ids_size      : 1
method_ids_size     : 11
```

La magia `dex\n035` dice la versión del formato del DEX; `checksum` es un Adler-32 del fichero y `signature` un SHA-1. `file_size` es 1356 bytes, `header_size` 112. Los contadores dan el tamaño de cada tabla: 30 cadenas, 10 tipos, 8 prototipos, 1 campo y 11 métodos.

Ese `checksum` y esa `signature` son lo que se recalcula al parchear un DEX: si se cambia un byte y no se actualiza, el runtime puede rechazar el fichero. `apktool b` lo hace por ti; un parche manual con `dd` no.

Ese `checksum` y esa `signature` son lo que se recalcula al parchear un DEX: si se cambia un byte y no se actualiza, el runtime puede rechazar el fichero. `apktool b` lo hace por ti; un parche manual con `dd` no, y ese es el primer fallo de un parche que «no arranca».

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos métodos y cuántas cadenas declara la cabecera?</summary>

Once métodos y treinta cadenas.

</details>
## Paso 2 — Contar métodos

```bash
dexdump -f build/classes.dex | grep -E "method_ids_size|field_ids_size"
dexdump -d build/classes.dex | grep -c "name          :"
```

**Antes de ejecutarlo.** `method_ids_size` es el número de métodos referenciados; el segundo comando cuenta nombres en el listado. ¿Coinciden?

**Qué deberías ver.**

```text
field_ids_size      : 1
method_ids_size     : 11
```

El segundo comando da 9, no 11: `dexdump -d` lista los métodos **definidos** en las clases del DEX, mientras que `method_ids_size` cuenta todos los métodos **referenciados**, incluidos los de librerías como `String.length` y `String.charAt`. Esa diferencia de dos es justo la de las llamadas a `String` que hace `valida`.

Esa diferencia entre «métodos referenciados» y «métodos definidos» importa en un APK real: un `method_ids_size` de 65.536 es el límite que obliga a usar varios `classes.dex`. Si un APK tiene `classes2.dex`, es por eso.

Esa diferencia entre «métodos referenciados» y «métodos definidos» importa en un APK real: un `method_ids_size` de 65.536 es el límite que obliga a usar varios `classes.dex`. Si un APK tiene `classes2.dex`, es por eso, y el análisis tiene que recorrer todos los ficheros, no solo el primero.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el número de nombres del listado no coincide con `method_ids_size`?</summary>

Porque &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;method_ids_size&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; cuenta referencias (incluidas las de &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;String&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;) y el listado solo definiciones.

</details>
## Paso 3 — El símbolo JNI

```bash
nm -D build/lib/arm64-v8a/libsuma.so | grep Java
```

**Antes de ejecutarlo.** El APK tiene dos métodos nativos. ¿Qué símbolos exporta el `.so` y en qué direcciones?

**Qué deberías ver.**

```text
00000000000002bc T Java_calc_Suma_mezcla
0000000000000294 T Java_calc_Suma_sumaNativo
```

Dos símbolos de texto en la tabla dinámica: `mezcla` en `0x2bc` y `sumaNativo` en `0x294`. La dirección es el offset dentro del `.so`; en el APK, el `.so` se carga en una base arbitraria (es un `DYN`), así que la dirección final es `base + offset`.

Ese offset es lo que se usa para poner un breakpoint en un dispositivo con `frida` (`Module.findBaseAddress("libsuma.so").add(0x2bc)`) o para leer el código con `objdump` sin cargar el APK.

Ese offset es lo que se usa para poner un breakpoint en un dispositivo con `frida` o para leer el código con `objdump` sin necesidad de cargar el APK. Y es también lo que cambia si se recompila el `.so`: un análisis con direcciones fijas se rompe con la primera recompilación.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dirección tiene `Java_calc_Suma_mezcla` en el `.so`?</summary>

<code>0x2bc</code>.

</details>
## Paso 4 — El pin decodificado

```bash
python3 -c "
import base64
b = base64.b64decode('47DEQpj8HBSa+/TImW+5JCeuQeRkm5NMpJWZG3hSuFU=')
print(len(b), b.hex())"
```

**Antes de ejecutarlo.** El `pin` del `network_security_config.xml` es un base64. ¿Cuántos bytes tiene al decodificarlo?

**Qué deberías ver.**

```text
32 e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
```

32 bytes: un SHA-256. El valor `e3b0c442...` es el hash de la cadena vacía, que es el que se usó en el laboratorio como pin de ejemplo. En un APK real, ese hash corresponde a la clave pública del servidor; se compara con el que se obtiene del certificado con `openssl x509 -pubkey` y `openssl pkey -pubin -outform der | openssl dgst -sha256 -binary | base64`.

Ese cálculo de 32 bytes es el que permite saber si un pin es el correcto o si la app está fijando una clave que no corresponde a su servidor.

Ese cálculo de 32 bytes es el que permite saber si un pin es el correcto o si la app está fijando una clave que no corresponde a su servidor. En un APK real, un pin que no coincide con el certificado del dominio es una app que no va a conectar, o un pin de reserva.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos bytes tiene el pin decodificado y qué algoritmo es?</summary>

32 bytes; SHA-256.

</details>
## Paso 5 — El offset de una cadena

```bash
strings -t x build/classes.dex | grep -E "frida|/system/xbin/su"
```

**Antes de ejecutarlo.** `strings -t x` da el offset en el fichero. ¿Dónde están las dos cadenas indicadoras?

**Qué deberías ver.**

```text
    1f1 /system/xbin/su
    2b5 frida-server
```

`0x1f1` y `0x2b5` son offsets de fichero, no direcciones virtuales: un DEX no se mapea como un ELF, se lee entero. Para pasar de offset a índice de cadena se usa la tabla `string_ids` de la cabecera; `dexdump` lo hace por ti.

Ese offset sirve para localizar la cadena en un editor hexadecimal y para comprobar que un parche no la ha movido. En un APK real, las cadenas indicadoras se buscan con `strings` y se confirman leyendo con calma el método que las referencia en el propio código smali del APK real.

Ese offset sirve para localizar la cadena en un editor hexadecimal y para comprobar que un parche no la ha movido. En un APK real, las cadenas indicadoras se buscan con `strings` y se confirman leyendo con calma el método que las referencia en el propio código smali del APK real.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué diferencia hay entre un offset de fichero en un DEX y una dirección virtual en un ELF?</summary>

Un offset de fichero se cuenta desde el inicio del fichero; una dirección virtual es la que usa el proceso al cargar el binario.

</details>
## Cómo se corrige

Las cinco cuentas se corrigen con la herramienta que las produce. La cabecera del DEX se lee con `dexdump -f` y se contrasta con `ls -l build/classes.dex`: `file_size` tiene que coincidir con el tamaño del fichero. Si no coincide, el DEX está truncado o se está mirando otro fichero. El número de métodos se contrasta contando los bloques `.method` del smali con `grep -c "^.method"`: debe dar el mismo 9 que el listado.

El símbolo JNI se contrasta con `objdump -d` en la dirección que da `nm`: si en `0x2bc` hay un prólogo de función y no basura, la dirección es correcta. El pin se contrasta decodificando el base64 y comprobando que son 32 bytes; si da otra longitud, el base64 está mal o el digest no es SHA-256. Y el offset de la cadena se contrasta con `dd` o con un editor hexadecimal: en el offset `0x2b5` tienen que estar los bytes de `frida-server`.

Ninguna de estas cuentas requiere un dispositivo. Todas se pueden hacer sobre el APK tal cual, y todas se equivocan de la misma forma cuando se hace a ojo: contando referencias como definiciones, o tomando un offset de fichero por una dirección. Por eso la comprobación es siempre con la herramienta y con el fichero delante, nunca con la memoria de lo que se hizo en la página anterior.

## Ejercicios propuestos

1. Cambia el pin por el SHA-256 de otra cadena, recompila y comprueba que `aapt2 dump xmltree` lo muestra.
2. Añade un método más a `Suma.smali` y mira cómo cambia `method_ids_size`.
3. Calcula el SHA-256 de la clave pública de un certificado propio con `openssl` y compáralo con el formato del pin.
4. Busca en `build/classes.dex` la cadena `ro.debuggable` y anota su offset.
5. Cuenta los métodos de `classes.dex` con `dexdump -f` y con `grep`; explica la diferencia.

## Soluciones

1. `python3 -c "import hashlib,base64; print(base64.b64encode(hashlib.sha256(b'otra').digest()).decode())"` y sustituir el texto del `<pin>`.
2. `method_ids_size` sube en uno (o más, si el método referencia otros).
3. `openssl x509 -in cert.pem -pubkey -noout | openssl pkey -pubin -outform der | openssl dgst -sha256 -binary | base64`.
4. `strings -t x build/classes.dex | grep ro.debuggable` da el offset.
5. `method_ids_size` cuenta referencias; `grep` cuenta apariciones en el listado, con duplicados.

## Lo que acabas de aprender

Un APK se mide como cualquier otro binario: cabecera con contadores, métodos definidos y referenciados, símbolos en el `.so`, hashes de pinning y offsets de cadenas. La diferencia principal con un ELF es que el DEX no se mapea en memoria como un segmento: sus offsets son siempre de fichero, y el runtime lo lee entero desde el principio hasta el final.

Con estas cinco cuentas, el módulo 08.1 queda cerrado en su parte estática: el APK se puede abrir, contar, decodificar y parchear sin dispositivo, y lo que necesita ejecución se queda identificado como tal. El lector que tenga un móvil propio o un emulador puede continuar con Frida y un dispositivo, que es el paso siguiente natural.

## Para profundizar

- [Anatomía de un APK](01-anatomia-apk.md), [DEX y smali](02-dex-y-smali.md) y [Protecciones](05-protecciones.md).
- Documentación de Android sobre el formato DEX.
- `dexdump(1)`, `aapt2(1)`, `openssl(1)`.

## Fuentes

- Salidas capturadas con dexdump, binutils, strings y Python 3.13 sobre `labs/android/`.
