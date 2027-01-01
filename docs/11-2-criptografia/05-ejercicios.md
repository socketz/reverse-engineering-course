# Ejercicios del módulo 11.2: cinco cuentas sobre criptografía

**Nivel:** avanzado · **Duración:** 2 h · **Prerrequisitos:** 11.2/01 a 11.2/04

```text
$ python3 firmas.py /usr/lib/x86_64-linux-gnu/libcrypto.so.3 | head -1
AES S-box      0x47b800 0x47b900 0x47ba00
$ python3 -c "import base64; print(base64.b64encode(open('secreto.txt','rb').read()).decode())"
Y2xhdmU9UkVWRVJTSU5HLTIwMjcK
$ xxd repetido.ecb | head -2
00000000: 2090 14ef 085e add2 0cdd a243 fd35 10cb   ....^.....C.5..
00000010: 2090 14ef 085e add2 0cdd a243 fd35 10cb   ....^.....C.5..
$ strings -n 8 binario | grep clave
clave-16-bytes!!
usando clave y iv fijos
$ ./cadenas
clave=REVERSING-2027
```

Cerrar el módulo es hacer cuentas con todo lo construido en las cuatro páginas anteriores que forman el módulo de criptografía aplicada al reversing de verdad y sin más adornos de ningún tipo posible: la S-box en `libcrypto`, la codificación de un texto, los bloques repetidos de ECB, la clave extraída de un binario y la recuperación de una cadena cifrada. Cinco cuentas, todas con salida real.

## Qué vas a saber hacer

- Localizar la S-box de AES en un binario.
- Calcular base64 y hex de un texto.
- Detectar ECB por bloques repetidos.
- Extraer una clave embebida con `strings`.
- Recuperar una cadena cifrada con clave derivada.

## Paso 1 — La S-box en `libcrypto`

```bash
cd labs/cripto
python3 firmas.py /usr/lib/x86_64-linux-gnu/libcrypto.so.3 | head -1
```

**Antes de ejecutarlo.** La S-box de AES empieza por `63 7c 77 7b f2 6b 6f c5`. ¿En qué offsets aparece?

**Qué deberías ver.**

```text
AES S-box      0x47b800 0x47b900 0x47ba00
```

Tres veces, en tres implementaciones distintas de AES dentro de la biblioteca. El primer byte `0x63` y los siguientes forman la S-box completa de 256 bytes.

Ese es el método de reconocimiento: buscar la constante. Si la biblioteca tiene tres copias, es porque hay código optimizado para distintas plataformas.

Ese `0x47b800` se puede comprobar con `grep -abo` sobre el binario: la misma dirección. Tener dos formas de medir la misma constante es la garantía de que el script no se equivoca.

Esa S-box completa ocupa 256 bytes; el script solo busca los primeros 8 y por eso encuentra las copias aunque estén en implementaciones distintas. Con la tabla entera habría una sola coincidencia por copia.

Esa dirección es un offset de fichero; en el proceso cargado sería la base de `libcrypto` más ese offset, que cambia con ASLR.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántas veces aparece la S-box y en qué offsets?</summary>

Tres veces: &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0x47b800&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0x47b900&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0x47ba00&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>
Una cadena base64 en un binario se reconoce por su alfabeto (`A-Z`, `a-z`, `0-9`, `+`, `/`, `=`) y por longitudes múltiplo de 4; si al decodificarla sale texto, ya está resuelta. Esa comprobación se hace en un segundo y evita confundir codificación con cifrado.

## Paso 2 — Base64 y hex

```bash
python3 -c "import base64; print(base64.b64encode(open('secreto.txt','rb').read()).decode())"
python3 -c "print(open('secreto.txt','rb').read().hex())"
```

**Antes de ejecutarlo.** `secreto.txt` tiene 22 bytes. ¿Cuánto ocupa en base64 y en hex?

**Qué deberías ver.**

```text
Y2xhdmU9UkVWRVJTSU5HLTIwMjcK
636c6176653d524556455253494e472d323032370a
```

32 caracteres en base64 (22 bytes → 32 con relleno) y 44 en hex (dos por byte). Ninguna de las dos es cifrado: se decodifican sin clave.

Esa cuenta sirve para distinguir una cadena codificada de una cifrada: si el texto se recupera con `base64 -d` o `xxd -r -p`, es codificación.

Ese cálculo de tamaños se hace con una división: base64 toma bloques de 3 bytes y los convierte en 4 caracteres; hex convierte cada byte en dos. Por eso 22 bytes dan 32 y 44.

Esas dos codificaciones son las que aparecen en binarios como cadenas raras; si una cadena se decodifica con base64 y da texto legible, ya se ha resuelto esa parte del análisis sin tocar criptografía.

Ese `hex` de 44 caracteres incluye el `0a` final del salto de línea; si se quitara el salto, serían 42. Esa cuenta sirve para no confundir el tamaño del texto con el del terminador.

Esa base64 se decodifica con `echo ... | base64 -d`; el hex, con `xxd -r -p`. Si el resultado es texto legible, era codificación, no cifrado.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos caracteres ocupa cada codificación y por qué?</summary>

32 en base64 y 44 en hex; base64 usa 4 caracteres por 3 bytes y hex dos por byte.

</details>
## Paso 3 — Bloques repetidos en ECB

```bash
xxd repetido.ecb | head -2
```

**Antes de ejecutarlo.** `repetido.txt` son dos bloques iguales cifrados con AES-128-ECB. ¿Qué se ve?

**Qué deberías ver.**

```text
00000000: 2090 14ef 085e add2 0cdd a243 fd35 10cb   ....^.....C.5..
00000010: 2090 14ef 085e add2 0cdd a243 fd35 10cb   ....^.....C.5..
```

Los dos bloques son idénticos. En ECB, cada bloque se cifra por separado, así que bloques iguales dan cifrados iguales y el patrón se filtra.

Esa es la cuenta que delata ECB en un fichero cifrado: contar bloques repetidos. Si hay muchos, el modo es ECB o el cifrado es determinista.

Ese `xxd` muestra los dos bloques alineados; contar cuántos bloques se repiten es una cuenta rápida que se puede automatizar en Python con un `Counter` de bloques de 16 bytes.

Ese patrón de bloques repetidos es lo que se busca en una imagen cifrada: las zonas de color uniforme se ven como bloques iguales y la silueta se adivina.

Esa cuenta se puede hacer con un script de diez líneas: leer el fichero en bloques de 16 bytes, contar con `collections.Counter` y mirar si algún bloque se repite más de una vez. Si se repite, ECB o cifrado determinista.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué delata ECB en un cifrado y por qué?</summary>

Que los bloques iguales producen cifrados iguales.

</details>
## Paso 4 — La clave embebida

```bash
strings -n 8 binario | grep clave
```

**Antes de ejecutarlo.** `binario` declara `const char clave[]` y `const char iv[]`. ¿Qué cadenas aparecen?

**Qué deberías ver.**

```text
clave-16-bytes!!
usando clave y iv fijos
```

La clave y el IV están en claro en `.rodata`. `strings` los encuentra sin desensamblar. Es el fallo más común: la clave está en el cliente.

Esa cuenta es trivial y por eso duele: no hace falta ningún análisis para recuperar la clave.

Ese `strings -n 8` muestra cualquier cadena de 8 o más caracteres; la clave tiene 16 y el IV 16, así que aparecen los dos. Con `-n 4` aparecerían más, incluidas rutas del cargador.

Esa cuenta es la razón por la que no se debe cifrar en el cliente con una clave embebida: el cliente puede leer su propia clave, y cualquier atacante también.

Esa clave de 16 bytes corresponde a AES-128; si la clave tuviera 32 sería AES-256 y el ataque sería el mismo: leerla con `strings`. El tamaño de la clave no cambia el fallo.

Esa clave y ese IV están en `binario.c` como `const char`; si el compilador los hubiera puesto en una instrucción `mov` inmediata, `strings` no los vería y habría que mirar el desensamblado.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué la clave se ve con `strings`?</summary>

Porque está en &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.rodata&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; en claro y &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;strings&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; muestra imprimibles.

</details>
## Paso 5 — La cadena cifrada

```bash
./cadenas
strings -n 6 cadenas | grep -c "clave="
```

**Antes de ejecutarlo.** `cadenas` cifra la cadena con una clave derivada (`k = k*31+7`). ¿Qué imprime y qué se ve en el binario?

**Qué deberías ver.**

```text
clave=REVERSING-2027
0
```

El programa imprime la cadena, pero `strings` no la encuentra: está cifrada y solo existe en claro en memoria. Recuperarla requiere reconstruir el bucle (pasos 2 a 5 de 11.2/04).

Esa es la diferencia entre una clave embebida y una cadena cifrada: la primera se lee con `strings`; la segunda exige entender el algoritmo.

Ese `0` es la comprobación de que el cifrado funciona; si apareciera la cadena, el array estaría en claro. Para recuperarla se reconstruye el bucle, como en 11.2/04.

Esa diferencia de esfuerzo —leer con `strings` frente a reconstruir un bucle— es la que separa una clave mal protegida de una ofuscación real.

Esa cadena cifrada de 20 bytes se recupera con el script del paso 4 de 11.2/04; el resultado está en el propio módulo para comparar y comprobar que se ha entendido el algoritmo.

Esa diferencia entre 20 bytes cifrados y 20 bytes de texto es exactamente la misma longitud: el cifrado no comprime, solo cambia los bytes.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `strings` no encuentra la cadena de `cadenas`?</summary>

Porque está cifrada con la clave derivada.

</details>
## Cómo se corrige

Las cinco cuentas se corrigen con la herramienta que las produce: `firmas.py` para la S-box, `base64`/`hex` para la codificación, `xxd` para los bloques, `strings` para la clave y `objdump` para el bucle de `cadenas`.

Si una cuenta no cuadra, el error suele estar en la sección leída, en el modo de cifrado o en la semilla. Por eso cada paso incluye la salida literal: se compara con la propia y no con la memoria de lo que se hizo antes.

## Ejercicios propuestos

1. Busca la S-box de AES en otro binario del sistema y anota el offset.
2. Codifica `secreto.txt` en base32 y comprueba que se decodifica.
3. Cifra `repetido.txt` con CBC e IV aleatorio dos veces y compara los bloques.
4. Cambia la clave de `binario.c` y comprueba que `descifrar.py` falla.
5. Cambia la semilla de `cadenas.c` a `0x42` y recupera la cadena con el script.

## Soluciones

1. `firmas.py` sobre otro binario da otro offset o `-` si no usa AES.
2. `base64.b32encode(d)`, que se decodifica con `b32decode`.
3. Con IV aleatorio, los dos cifrados son distintos y no hay bloques repetidos.
4. Si la clave cambia, `descifrar.py` no la encuentra o descifra basura.
5. Con semilla `0x42` el script con `0x37` da bytes ilegibles; hay que leer la nueva semilla.

## Lo que acabas de aprender

El módulo 11.2 deja cinco cuentas: una S-box en `0x47b800`, 32 caracteres en base64, dos bloques ECB iguales, una clave `clave-16-bytes!!` visible con `strings` y una cadena que solo se recupera reconstruyendo el bucle.

Y la idea que las une: la criptografía casi nunca se rompe, se reconoce por sus constantes y se evalúa por el uso que se le da. Clave embebida, IV fijo, ECB y clave derivada son la misma lección repetida: el fallo no está en AES, está en cómo se usa AES.

## Para profundizar

- [Codificación, cifrado y hash](01-codificacion-cifrado-hash.md), [Constantes y firmas](02-constantes-y-firmas.md), [Claves embebidas](03-claves-embebidas-y-modos.md) y [Cadenas cifradas](04-cripto-en-malware-y-proteccion.md).
- Documentación de AES, base64 y `openssl enc`.

## Fuentes

- Salidas capturadas con OpenSSL 3.5.7, GCC 14.2.0, binutils y Python 3.13 sobre `labs/cripto/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
