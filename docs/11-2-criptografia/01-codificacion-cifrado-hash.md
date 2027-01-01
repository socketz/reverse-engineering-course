# Codificación, cifrado y hash: tres cosas que se confunden

**Nivel:** avanzado · **Duración:** 3 h · **Prerrequisitos:** 11.1, 01/04, 05/02

```text
$ python3 -c "import base64; print(base64.b64encode(open('secreto.txt','rb').read()).decode())"
Y2xhdmU9UkVWRVJTSU5HLTIwMjcK
$ python3 xor.py secreto.txt secreto.xor
$ xxd secreto.xor | head -1
00000000: 3129 3724 206b 0000 0017 1705 1b0b 117f  1)7$ k..........
$ python3 xor.py secreto.xor
clave=REVERSING-2027
$ openssl enc -aes-256-cbc -K 0001...1e1f -iv 1011...1e1f -in secreto.txt -out secreto.aes
$ xxd secreto.aes | head -1
00000000: d1d2 f13a 12f2 c790 af39 2c69 fe46 0fc8  ...:.....9,i.F..
$ python3 -c "import hashlib; h=hashlib.sha256(open('secreto.txt','rb').read()); print(len(h.digest()), h.hexdigest()[:32])"
32 92dea769673a31e4da631bfdb4adcb22
```

La criptografía en reversing casi nunca se rompe: se reconoce por las huellas que deja en el binario y en el uso que se hace de ella en cada caso concreto que se analiza en el laboratorio de este módulo práctico de criptografía aplicada al reversing de verdad y con método constante y muy paciente en cada paso. Antes de reconocer hay que distinguir tres cosas que se confunden a menudo: codificar (base64, hex), cifrar (XOR, AES) y hashear (SHA-256). Esta página hace las tres sobre el mismo fichero y muestra cómo se ve cada resultado.

## Qué vas a saber hacer

- Distinguir codificación, cifrado y hash por sus propiedades.
- Codificar en base64 y en hexadecimal.
- Cifrar y descifrar con XOR de clave repetida.
- Cifrar con AES-CBC usando `openssl`.
- Medir un hash y explicar por qué no se descifra.

## Paso 1 — Codificación: base64 y hex

```bash
cd labs/cripto
python3 -c "import base64; print(base64.b64encode(open('secreto.txt','rb').read()).decode())"
python3 -c "print(open('secreto.txt','rb').read().hex())"
```

**Antes de ejecutarlo.** `secreto.txt` contiene `clave=REVERSING-2027`. ¿Qué produce base64 y qué produce hex?

**Qué deberías ver.**

```text
Y2xhdmU9UkVWRVJTSU5HLTIwMjcK
636c6176653d524556455253494e472d323032370a
```

Las dos son reversibles sin clave: base64 agrupa los bytes de 3 en 3 y los representa con 64 caracteres; hex usa dos dígitos por byte. Ninguna protege nada: se decodifican en un segundo.

En un binario, una cadena base64 larga es sospechosa de esconder algo, pero no es cifrado. Un `echo Y2xhdmU9... | base64 -d` lo confirma.

Ese `Y2xhdmU9...` se decodifica con `base64 -d` sin ningún secreto; el hex con `xxd -r -p`. Por eso, cuando en un binario aparece una cadena base64, la pregunta no es «¿qué clave la descifra?» sino «¿qué contiene?».

Ese `hex` usa dos dígitos por byte, así que el fichero de 22 bytes ocupa 44 caracteres; base64 usa 4 caracteres por cada 3 bytes, y por eso ocupa 32 con el relleno `=`.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué base64 y hex no son cifrado?</summary>

Porque se decodifican sin clave.

</details>
## Paso 2 — Cifrado XOR con clave repetida

```bash
python3 xor.py secreto.txt secreto.xor
xxd secreto.xor | head -2
python3 xor.py secreto.xor
```

**Antes de ejecutarlo.** `xor.py` aplica `b ^ clave[i % 3]` con la clave `REV`. ¿Qué se ve en el fichero cifrado?

**Qué deberías ver.**

```text
00000000: 3129 3724 206b 0000 0017 1705 1b0b 117f  1)7$ k..........
00000010: 7766 6072 5c                             wf`r\
clave=REVERSING-2027
```

El fichero cifrado no se lee, pero la operación es la misma para cifrar y descifrar: aplicar XOR otra vez con la misma clave devuelve el original. Eso es lo que hace que el XOR sea un cifrado simétrico trivial.

La debilidad está en la clave repetida: si se conoce o se adivina un trozo de texto plano, se recupera la clave. Y si el texto es largo, el análisis de frecuencias la rompe sin conocer nada.

Ese `xor.py` acepta un fichero de entrada y otro de salida; sin salida escribe por `stdout`. La clave `REV` se repite cada tres bytes, y por eso el patrón se repite también en el cifrado.

Ese `xxd` muestra el cifrado en hexadecimal; fijarse en que los bytes se repiten cada tres posiciones es la forma de detectar una clave repetida sin conocerla.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué la misma función sirve para cifrar y descifrar con XOR?</summary>

Porque XOR es su propia inversa.

</details>
## Paso 3 — Cifrado AES-CBC con `openssl`

```bash
openssl enc -aes-256-cbc \
  -K 000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f \
  -iv 101112131415161718191a1b1c1d1e1f \
  -in secreto.txt -out secreto.aes
xxd secreto.aes | head -2
openssl enc -d -aes-256-cbc \
  -K 000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f \
  -iv 101112131415161718191a1b1c1d1e1f -in secreto.aes
```

**Antes de ejecutarlo.** AES-CBC con clave de 32 bytes e IV de 16. ¿Cuánto ocupa el cifrado?

**Qué deberías ver.**

```text
00000000: d1d2 f13a 12f2 c790 af39 2c69 fe46 0fc8  ...:.....9,i.F..
00000010: 541e 8752 b283 181d 0193 034f 84b0 06ec  T..R.......O....
clave=REVERSING-2027
```

32 bytes: 22 de texto más relleno hasta el bloque de 16 (el padding PKCS#7 añade 10 bytes). El descifrado devuelve el original.

AES es un cifrado de verdad: sin la clave no se recupera el texto. Pero el fallo suele estar en el uso: clave embebida en el binario, IV fijo, modo ECB. Eso se ve en la página 03.

Ese `-K` es la clave en hexadecimal y `-iv` el vector de inicialización; los dos son de 32 y 16 bytes. En un uso real la clave no se pasa por línea de comandos, pero para el laboratorio es la forma de ver el cifrado.

Ese `secreto.aes` no lleva cabecera ni IV: con `-K` y `-iv` explícitos, OpenSSL escribe solo el cifrado. Si se usara `-pass` en su lugar, añadiría una cabecera `Salted__` con la sal.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos bytes ocupa el cifrado y por qué no coincide con el texto?</summary>

32 bytes; el relleno PKCS#7 completa el bloque de 16.

</details>
## Paso 4 — El hash

```bash
python3 -c "
import hashlib
d = open('secreto.txt','rb').read()
h = hashlib.sha256(d)
print(len(h.digest()), h.hexdigest()[:32])"
```

**Antes de ejecutarlo.** SHA-256 produce 32 bytes. ¿Se puede volver atrás?

**Qué deberías ver.**

```text
32 92dea769673a31e4da631bfdb4adcb22
```

32 bytes, siempre, independientemente del tamaño de la entrada. Y no se puede volver atrás: es una función unidireccional. Un hash no se «descifra»; se ataca por diccionario (probar candidatos) o por colisión (encontrar dos entradas con el mismo hash).

En un binario, un hash se usa para comparar contraseñas o para verificar integridad. Si se encuentra un hash de 32 bytes junto a una comparación, es SHA-256; si es de 16, MD5.

Ese `92dea769...` es el hash del fichero; si se cambia un byte del texto, el hash cambia por completo. Esa propiedad es la que se usa para verificar integridad: dos ficheros idénticos tienen el mismo hash.

Ese `len(h.digest())` devuelve 32 siempre; el `hexdigest()` son 64 caracteres hexadecimales. Un hash de 16 bytes es MD5, uno de 20 es SHA-1, uno de 32 es SHA-256: el tamaño ya dice mucho.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué un hash no se puede descifrar?</summary>

Porque es unidireccional.

</details>
## Paso 5 — Reconocer en un binario

```bash
python3 -c "
import glob
s = bytes.fromhex('637c777bf26b6fc5')
for p in glob.glob('/usr/lib/x86_64-linux-gnu/libcrypto.so*'):
    d = open(p,'rb').read()
    i = d.find(s)
    if i >= 0: print(p, hex(i))
"
python3 -c "
d = open('/usr/lib/x86_64-linux-gnu/libcrypto.so.3','rb').read()
print(hex(d.find(bytes.fromhex('6a09e667')[::-1])))"
```

**Antes de ejecutarlo.** La S-box de AES empieza por `63 7c 77 7b f2 6b 6f c5`. ¿Aparece en `libcrypto`?

**Qué deberías ver.**

```text
/usr/lib/x86_64-linux-gnu/libcrypto.so.3 0x47b800
/usr/lib/x86_64-linux-gnu/libcrypto.so 0x47b800
0x4187eb
```

La S-box aparece en `0x47b800` y las constantes de SHA-256 (`6a09e667` en orden invertido, porque se guardan como palabra de 32 bits) en `0x4187eb`. Ese es el método: buscar la constante, no memorizarla.

En un binario ofuscado, las constantes pueden estar cifradas o generadas en tiempo de ejecución; ahí el reconocimiento pasa por la estructura (un array de 256 bytes, un bucle de 64 rondas) y no por el valor.

Ese `0x47b800` es un offset de fichero, no una dirección virtual; en el proceso cargado sería la base de `libcrypto` más ese offset. Y `0x4187eb` es la constante de SHA-256 en orden little-endian.

Ese `find` en Python es la versión manual de `grep -abo`; sirve para buscar cualquier secuencia de bytes en un binario y localizar la constante y muy paciente en cada paso.

<details class="checkpoint">
<summary>Checkpoint: ¿En qué offset de `libcrypto.so.3` está la S-box de AES?</summary>

En &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0x47b800&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>
## Paso 6 — La tabla resumen

```bash
python3 -c "
filas = [('codificacion','si','no','base64, hex'),
         ('cifrado','si, con clave','si','XOR, AES'),
         ('hash','no','no','SHA-256, MD5')]
for a,b,c,d in filas: print(f'{a:14} reversible={b:14} clave={c:4} {d}')"
```

**Antes de ejecutarlo.** ¿Qué diferencia cada fila?

**Qué deberías ver.**

```text
codificacion   reversible=si             clave=no   base64, hex
cifrado        reversible=si, con clave  clave=si   XOR, AES
hash           reversible=no             clave=no   SHA-256, MD5
```

Codificación: reversible sin clave. Cifrado: reversible con clave. Hash: no reversible. Esa tabla decide qué se puede hacer con cada cosa: decodificar, descifrar o atacar por diccionario.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué fila es reversible sin clave y cuál no es reversible?</summary>

Codificación es reversible sin clave; hash no es reversible.

</details>
## Lo que acabas de aprender

Codificar no es cifrar y cifrar no es hashear. Base64 y hex se decodifican sin clave; XOR y AES se descifran con clave; SHA-256 no se descifra. Y en un binario, cada algoritmo deja constantes: la S-box de AES, las palabras de SHA-256, las tablas de CRC.

Reconocer es buscar la constante y comprobar la estructura, no memorizar valores de memoria.

## Cómo se corrige

Cada paso se corrige comprobando que el resultado se puede invertir: base64 y hex con su decodificador, XOR con la misma clave, AES con `-d` y el hash comparando dos ficheros idénticos y dos distintos.

Si el descifrado no devuelve el original, el fallo suele estar en la clave, en el IV o en el modo. Y si el hash no coincide, el fichero ha cambiado o se está hasheando otra cosa.

## Ejercicios

1. Codifica `secreto.txt` en base32 y comprueba que se decodifica.
2. Cambia la clave de `xor.py` a `CLAVE` y descifra con la clave vieja: ¿qué sale?
3. Busca la constante `67452301` en `libcrypto.so.3` en los dos órdenes de bytes.

## Para profundizar

- [Constantes y firmas](02-constantes-y-firmas.md) y [Claves embebidas y modos](03-claves-embebidas-y-modos.md).
- [Cripto en malware y protección](04-cripto-en-malware-y-proteccion.md).
- `openssl-enc(1)`, `openssl-dgst(1)` y documentación de AES.

## Fuentes

- Salidas capturadas con OpenSSL 3.5.7, Python 3.13 y `xxd` sobre `labs/cripto/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
