# Claves embebidas, IV fijo y ECB: cómo se rompe el uso

**Nivel:** avanzado · **Duración:** 3 h · **Prerrequisitos:** 11.2/01, 11.2/02, 07

```text
$ strings -n 8 binario | grep -E "clave|0123"
clave-16-bytes!!
0123456789abcdef
$ xxd repetido.ecb
00000000: 2090 14ef 085e add2 0cdd a243 fd35 10cb   ....^.....C.5..
00000010: 2090 14ef 085e add2 0cdd a243 fd35 10cb   ....^.....C.5..
$ xxd repetido.cbc
00000000: 2090 14ef 085e add2 0cdd a243 fd35 10cb   ....^.....C.5..
00000010: 4ab7 85f9 0f42 60f0 4274 103d 6c0d c752  J....B`.Bt.=l..R
$ python3 descifrar.py secreto_fijo.aes
clave=REVERSING-2027
```

La criptografía no se rompe: casi siempre se usa mal, y ahí es donde está el fallo que se puede aprovechar con muy poco esfuerzo por parte del analista que lo examina un rato con calma y sin prisa alguna, paso a paso. Esta página junta los tres fallos más comunes —clave embebida en el binario, IV fijo y modo ECB— en un laboratorio propio, y muestra que recuperar el texto no requiere criptoanálisis: basta con leer la clave con `strings` y descifrar.

## Qué vas a saber hacer

- Encontrar una clave embebida en un binario.
- Explicar por qué ECB filtra patrones.
- Explicar por qué un IV fijo es un fallo.
- Extraer la clave y descifrar con `openssl`.
- Enunciar las defensas: IV aleatorio, AEAD y derivación de clave.

## Paso 1 — La clave en el binario

```bash
cd labs/cripto
gcc -O0 -o binario binario.c
strings -n 8 binario | grep -E "clave|0123"
```

**Antes de ejecutarlo.** `binario.c` declara `const char clave[]` y `const char iv[]`. ¿Aparecen en el ejecutable?

**Qué deberías ver.**

```text
clave-16-bytes!!
0123456789abcdef
```

La clave y el IV están en `.rodata`, en claro, tal como se escribieron. `strings` los encuentra sin desensamblar nada.

Ese es el fallo más común: la clave está en el cliente. Si el cliente cifra o descifra, la clave viaja con él, y el atacante la tiene.

Ese `const char` hace que la cadena acabe en `.rodata` con su terminador; si el compilador la hubiera optimizado, podría estar en una instrucción `mov` inmediata, pero `-O0` la deja tal cual.

Ese `strings -n 8` muestra cadenas de al menos 8 caracteres; la clave (`clave-16-bytes!!`) y el IV (`0123456789abcdef`) pasan el filtro. Con `-n 4` aparecerían más cadenas, pero estas ya se ven.

<details class="checkpoint">
<summary>Checkpoint: ¿Dónde están la clave y el IV en `binario` y por qué se ven con `strings`?</summary>

En &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.rodata&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, en claro; &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;strings&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; muestra cualquier cadena imprimible.

</details>
## Paso 2 — ECB filtra patrones

```bash
python3 -c "
b = b'BLOQUE-REPETIDO!'
open('repetido.txt','wb').write(b*2)"
K=$(printf 'clave-16-bytes!!' | xxd -p -c 32)
openssl enc -aes-128-ecb -K $K -nopad -in repetido.txt -out repetido.ecb
xxd repetido.ecb
```

**Antes de ejecutarlo.** El texto son dos bloques de 16 bytes idénticos. En ECB, cada bloque se cifra por separado. ¿Qué se ve?

**Qué deberías ver.**

```text
00000000: 2090 14ef 085e add2 0cdd a243 fd35 10cb   ....^.....C.5..
00000010: 2090 14ef 085e add2 0cdd a243 fd35 10cb   ....^.....C.5..
```

Dos bloques de cifrado idénticos. En ECB, los bloques iguales producen el mismo cifrado, y eso revela la estructura del texto: en una imagen, se ven los contornos; en un texto, se ven los bloques repetidos.

Ese es el motivo por el que ECB no se usa para datos largos. No hace falta la clave para saber que los dos bloques son iguales.

Ese `-nopad` evita el relleno PKCS#7, para que el texto de 32 bytes dé exactamente dos bloques y se vea el patrón sin ruido.

Ese `xxd` muestra el cifrado en hexadecimal; si se comparan las dos líneas, son iguales byte a byte. Ese es el patrón que ECB filtra incluso sin conocer la clave.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué los dos bloques de `repetido.ecb` son idénticos?</summary>

Porque ECB cifra cada bloque de forma independiente.

</details>
Ese patrón es el que hace que ECB sea reconocible incluso sin la clave: en una imagen cifrada con ECB se siguen viendo las siluetas, porque las zonas de color uniforme producen muchos bloques iguales y el cifrado los reproduce uno al lado del otro. En un texto, los bloques de relleno o las cabeceras repetidas hacen lo mismo.

## Paso 3 — CBC rompe el patrón

```bash
openssl enc -aes-128-cbc -K $K -iv 00000000000000000000000000000000 \
  -nopad -in repetido.txt -out repetido.cbc
xxd repetido.cbc
```

**Antes de ejecutarlo.** En CBC, cada bloque se cifra con el anterior como IV. ¿Qué pasa con los dos bloques iguales?

**Qué deberías ver.**

```text
00000000: 2090 14ef 085e add2 0cdd a243 fd35 10cb   ....^.....C.5..
00000010: 4ab7 85f9 0f42 60f0 4274 103d 6c0d c752  J....B`.Bt.=l..R
```

El primero coincide con ECB (mismo IV cero), el segundo ya no: se cifra con el bloque anterior como entrada. El patrón desaparece.

CBC es mejor que ECB, pero un IV fijo sigue siendo un fallo: si dos mensajes empiezan igual, sus primeros bloques coinciden, y un atacante puede saber si dos mensajes son iguales.

Ese primer bloque coincide con ECB porque el IV es cero en los dos casos: `E(bloque1 XOR 0) = E(bloque1)`. El segundo ya no, porque entra `bloque1` como IV.

Ese IV de ceros es el que hace que el primer bloque coincida con ECB; con un IV aleatorio, los dos bloques serían distintos.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el segundo bloque de CBC es distinto del primero?</summary>

Porque el segundo bloque usa el primero como IV.

</details>
## Paso 4 — Un IV fijo

```bash
openssl enc -aes-128-cbc -K $K -iv $(printf '0123456789abcdef' | xxd -p -c 32) \
  -in secreto.txt -out a.aes
openssl enc -aes-128-cbc -K $K -iv $(printf '0123456789abcdef' | xxd -p -c 32) \
  -in secreto.txt -out b.aes
cmp a.aes b.aes && echo IGUALES
```

**Antes de ejecutarlo.** Se cifra dos veces el mismo fichero con el mismo IV. ¿Qué sale?

**Qué deberías ver.**

```text
IGUALES
```

Los dos cifrados son idénticos. Con IV fijo, el cifrado es determinista: el mismo texto con la misma clave da siempre el mismo resultado. Eso permite al atacante saber si dos mensajes son iguales, y en un protocolo puede ser un fallo grave.

Un IV debe ser aleatorio y distinto por mensaje; en CBC no es secreto, pero sí debe ser único.

Ese `cmp` sin salida y el `IGUALES` son la prueba: dos cifrados del mismo texto con el mismo IV son byte a byte iguales. Con IV aleatorio, `cmp` daría diferencias.

Ese `cmp` compara los dos cifrados; si son iguales, el IV fijo hace que el cifrado sea determinista. Esa propiedad se usa a menudo en sistemas mal diseñados para «comparar tokens» sin darse cuenta.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué permite un IV fijo que no permite un IV aleatorio?</summary>

Que el mismo texto dé siempre el mismo cifrado y que se filtren patrones.

</details>
## Paso 5 — Extraer y descifrar

```bash
python3 descifrar.py secreto_fijo.aes
```

**Antes de ejecutarlo.** `descifrar.py` busca `clave-...` en `binario`, construye la clave y descifra con `openssl`. ¿Funciona?

**Qué deberías ver.**

```text
clave=REVERSING-2027
```

El script ha leído la clave del binario con una expresión regular, ha usado el IV fijo y ha recuperado el texto. No hay criptoanálisis: hay una clave mal protegida.

En un caso real, el script se escribiría para un binario concreto, buscando la cadena por su posición o por su uso (la función que llama a `EVP_*`), no por una expresión fija.

Ese `subprocess.run` llama a `openssl enc -d` con la clave y el IV en hexadecimal; el script no implementa AES, solo lo invoca. Para el laboratorio es suficiente; en un análisis real se usaría una biblioteca.

Ese script tiene una expresión regular concreta para esta clave; en un binario real se buscaría la cadena por su longitud o se leería de `.rodata` con `objdump -s -j .rodata`.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué hace `descifrar.py` y por qué funciona?</summary>

Lee la clave del binario y descifra con &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;openssl&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>
## Paso 6 — Las defensas

```bash
python3 -c "
defensas = ['IV aleatorio por mensaje', 'AEAD (AES-GCM) con tag',
            'clave derivada (HKDF/PBKDF2), no embebida', 'rotacion de claves']
for d in defensas: print('-', d)"
```

**Antes de ejecutarlo.** ¿Cómo se usa bien AES?

**Qué deberías ver.**

```text
- IV aleatorio por mensaje
- AEAD (AES-GCM) con tag
- clave derivada (HKDF/PBKDF2), no embebida
- rotacion de claves
```

Un IV aleatorio por mensaje elimina el determinismo. AEAD (AES-GCM) añade autenticación: si el cifrado se manipula, el tag falla. La clave derivada (HKDF, PBKDF2) evita usar contraseñas directas. Y la rotación de claves limita el daño de una fuga.

Si la clave está en el cliente, ninguna de esas defensas sirve por sí sola: el cliente puede leer su propia clave. La defensa de fondo es que el cliente no sea autoridad.

Esa lista de defensas se prueba con el mismo laboratorio: cambiar el IV a `os.urandom(16)` y repetir el cifrado dos veces; usar `openssl enc -aes-256-gcm` no es posible con `enc` en todas las versiones, pero con `cryptography` o `openssl` pkeyutl se puede.

Esa rotación de claves se hace por tiempo o por número de mensajes; una clave que dura años acaba filtrada en algún sitio.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué un IV aleatorio y AEAD son defensas contra los fallos de esta página?</summary>

El IV aleatorio quita el determinismo; AEAD detecta manipulación.

</details>
## Lo que acabas de aprender

Los tres fallos —clave embebida, IV fijo y ECB— no rompen AES: rompen su uso. La clave se lee con `strings`, ECB repite bloques, un IV fijo hace el cifrado determinista. Y el descifrado se automatiza con un script de veinte líneas.

Las defensas son IV aleatorio, AEAD, derivación de clave y, sobre todo, no poner nunca la clave en el cliente.

## Cómo se corrige

La clave embebida se corrige sacándola del cliente: el cliente no debe poder descifrar lo que no le corresponde. Si tiene que hacerlo, la clave se deriva de un secreto del usuario y se protege con el sistema.

El modo se corrige usando AEAD (AES-GCM) con IV aleatorio por mensaje; el IV se guarda junto al cifrado. Y el IV fijo se corrige generando 16 bytes aleatorios con `os.urandom(16)` por cada cifrado y guardándolo junto al cifrado.

## Ejercicios

1. Cifra `repetido.txt` con AES-128-CBC e IV aleatorio dos veces y compara.
2. Busca la clave en `binario` con `grep -abo` y anota su offset.
3. Cambia `descifrar.py` para que use el IV encontrado en el binario, no uno fijo.

## Para profundizar

- [Codificación, cifrado y hash](01-codificacion-cifrado-hash.md) y [Constantes y firmas](02-constantes-y-firmas.md).
- [Cripto en malware y protección](04-cripto-en-malware-y-proteccion.md).
- Documentación de AES-GCM y de `openssl enc`.

## Fuentes

- Salidas capturadas con OpenSSL 3.5.7, GCC 14.2.0 y Python 3.13 sobre `labs/cripto/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
