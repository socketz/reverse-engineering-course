# Taxonomía y huellas: comprimido, ofuscado y cifrado no son lo mismo

**Nivel:** avanzado · **Duración:** 3 h · **Prerrequisitos:** 07, 10, 01/04

```text
$ ./victima
clave=REVERSING-2027
$ ./packer
clave=REVERSING-2027
$ strings -n 8 packer | grep -c "REVERSING"
0
$ python3 entropia.py victima
.text    off=0x1050 size=0x109 entropia=5.12
.rodata  off=0x2000 size=0x19 entropia=4.21
$ python3 entropia.py packer
.text    off=0x1090 size=0x1d9 entropia=5.42
.rodata  off=0x2000 size=0x3e90 entropia=1.49
```

Un binario empaquetado no es un binario imposible: es un binario con una capa delante. Esta página construye esa capa —un `packer` propio que cifra un `victima` con XOR y lo ejecuta desde memoria— y muestra las huellas que deja: cadenas que desaparecen, secciones que crecen y entropía que no siempre sube.

## Qué vas a saber hacer

- Distinguir compresor, protector, crypter, dropper y ofuscador.
- Construir un `packer` propio con XOR y `memfd`.
- Comparar cadenas visibles entre original y empaquetado.
- Medir la entropía de Shannon por sección.
- Explicar por qué un XOR simple no sube la entropía y un compresor sí.

## Paso 1 — La taxonomía

```bash
python3 -c "
filas = [('compresor', 'comprime y anade stub', 'UPX'),
         ('protector', 'cifra + anti-debug + integridad', 'Themida'),
         ('crypter', 'cifra para evadir AV', 'malware'),
         ('dropper', 'escribe y ejecuta payload', 'malware'),
         ('ofuscador', 'reescribe sin cambiar semantica', 'OLLVM')]
for a, b, c in filas: print(f'{a:12} {b:34} {c}')"
```

**Antes de ejecutarlo.** ¿Qué diferencia hay entre comprimir, cifrar y ofuscar?

**Qué deberías ver.**

```text
compresor    comprime y anade stub              UPX
protector    cifra + anti-debug + integridad    Themida
crypter      cifra para evadir AV               malware
dropper      escribe y ejecuta payload          malware
ofuscador    reescribe sin cambiar semantica    OLLVM
```

Un compresor se deshace (se descomprime). Un protector se rodea (se busca el OEP o se emula). Un crypter se analiza por comportamiento (qué hace al ejecutarse). Un dropper se sigue hasta el payload. Un ofuscador se simplifica.

La diferencia práctica importa para elegir la técnica: no se ataca igual un UPX que un VMProtect.

Esa tabla se puede memorizar con una pregunta: ¿el binario original se puede reconstruir tal cual? Si sí, es compresor; si no, es protector o crypter. Y si el objetivo es ejecutar otro binario, es dropper.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué diferencia hay entre un compresor y un protector?</summary>

El compresor se deshace; el protector se rodea.

</details>
## Paso 2 — El original y el empaquetado

```bash
cd labs/packers
gcc -O2 -o victima victima.c
python3 - <<'EOF'
d = open("victima", "rb").read()
enc = bytes(b ^ 0x5a for b in d)
with open("payload.h", "w") as f:
    f.write("static unsigned char payload[] = {\n")
    for i in range(0, len(enc), 16):
        f.write("  " + ",".join(f"0x{b:02x}" for b in enc[i:i+16]) + ",\n")
    f.write("};\nstatic unsigned int payload_len = sizeof(payload);\n")
EOF
gcc -O2 -o packer packer.c
./victima
./packer
```

**Antes de ejecutarlo.** `victima` imprime una clave. `packer` lleva el binario cifrado con XOR `0x5a`, lo descifra en un `memfd` y lo ejecuta con `fexecve`. ¿Qué imprime cada uno?

**Qué deberías ver.**

```text
clave=REVERSING-2027
clave=REVERSING-2027
```

Los dos imprimen lo mismo: el `packer` es transparente para el usuario. Lo que cambia es lo que hay en disco: `victima` contiene la cadena en claro; `packer` contiene el binario cifrado y un stub que lo descifra en memoria.

Ese es exactamente el patrón de un crypter o de un dropper fileless: el payload no está en claro y nunca se escribe con nombre en disco.

Ese `payload.h` se genera con Python a partir de `victima`; el `packer` no lee el fichero en tiempo de ejecución, lo lleva dentro. Por eso el binario empaquetado es autosuficiente: se puede copiar a otra máquina y sigue funcionando.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué hace `packer` con el payload antes de ejecutarlo?</summary>

Lo descifra en un &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;memfd&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y lo ejecuta con &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;fexecve&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>
## Paso 3 — Las cadenas desaparecen

```bash
strings -n 8 victima | grep REVERSING
strings -n 8 packer | grep -c REVERSING
```

**Antes de ejecutarlo.** `strings` busca secuencias imprimibles. ¿Dónde aparece la clave?

**Qué deberías ver.**

```text
clave=REVERSING-2027
0
```

En `victima` la cadena está en claro; en `packer` no aparece (0 coincidencias). Un XOR de un byte basta para que `strings` no la encuentre, porque los bytes dejan de ser imprimibles.

Esa es la primera huella del empaquetado: las cadenas esperadas no están. Pero la ausencia de cadenas no prueba cifrado fuerte: puede ser un XOR trivial, como aquí.

Ese `0` es la primera comprobación de un analista: si la cadena que esperabas no está, el binario está empaquetado, comprimido o cifrado. La segunda es buscar qué sección creció y qué entropía tiene.

Ese `strings -n 8` busca secuencias de al menos 8 bytes imprimibles; con `-n 4` aparecerían más cadenas cortas, pero la clave de 15 caracteres cifrada sigue sin ser imprimible. Para encontrarla habría que deshacer el XOR, que es lo que se hace en la página 03.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `strings` no encuentra la clave en `packer`?</summary>

Porque los bytes cifrados con XOR dejan de ser imprimibles.

</details>
## Paso 4 — La entropía

```bash
python3 entropia.py victima
python3 entropia.py packer
```

**Antes de ejecutarlo.** La entropía de Shannon mide bits de información por byte (0 a 8). ¿Qué sección sube y cuál baja?

**Qué deberías ver.**

```text
.text    off=0x1050 size=0x109 entropia=5.12
.rodata  off=0x2000 size=0x19 entropia=4.21
.data    off=0x3008 size=0x10 entropia=0.67
.text    off=0x1090 size=0x1d9 entropia=5.42
.rodata  off=0x2000 size=0x3e90 entropia=1.49
.data    off=0x7028 size=0x10 entropia=0.67
```

`.rodata` de `packer` tiene entropía 1,49, más baja que la de `victima` (4,21). ¿Por qué? Porque el XOR de un byte sobre un ELF con muchos ceros produce muchos `0x5a` repetidos, y eso baja la entropía.

Ese es un resultado importante: un XOR simple **no** sube la entropía. Un compresor sí: `gzip -9` de `victima` da 2.152 bytes con entropía 7,86. Por eso un binario empaquetado con UPX tiene secciones de entropía alta, y uno con XOR simple puede tenerla baja.

Ese contraste entre 1,49 y 7,86 es la diferencia entre ocultar y comprimir: el XOR cambia los bytes pero no los vuelve aleatorios; gzip los vuelve casi aleatorios porque elimina la redundancia. Un detector de empaquetado mira la entropía, no la ausencia de cadenas.

Ese cálculo se hace con la fórmula de Shannon sobre la frecuencia de cada byte: `H = -Σ p·log2(p)`. Un fichero con todos los bytes distintos tiene entropía cercana a 8; uno con un solo byte repetido, 0. El script `entropia.py` lo aplica a cada sección.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué la entropía de `.rodata` baja con XOR y sube con gzip?</summary>

Porque el XOR sobre ceros produce &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0x5a&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; repetidos; gzip produce bytes casi aleatorios.

</details>
## Paso 5 — El tamaño de las secciones

```bash
readelf -SW packer | grep -E "\.rodata|\.text"
ls -l victima packer | awk '{print $5, $9}'
```

**Antes de ejecutarlo.** El payload cifrado ocupa 15.952 bytes. ¿Dónde está y cuánto ocupa la sección?

**Qué deberías ver.**

```text
  [14] .text             PROGBITS        0000000000001090 001090 0001d9 00  AX  0   0 16
  [16] .rodata           PROGBITS        0000000000002000 002000 003e90 00   A  0   0 32
15952 victima
32680 packer
```

`.rodata` mide `0x3e90` = 16.016 bytes, justo el payload (15.952) más cabecera. Y `packer` pesa 32.680 bytes, el doble que `victima`, porque lleva el payload entero más su propio código.

Ese crecimiento es otra huella: un binario que contiene otro binario suele pesar más de lo que su código justifica, y su sección de datos es desproporcionada.

Ese tamaño desproporcionado se ve también con `readelf -SW`: `.rodata` pasa de 25 bytes a 16.016. Una sección de datos que ocupa más que el código es una señal fuerte de payload embebido.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuánto mide `.rodata` de `packer` y qué contiene?</summary>

16.016 bytes; el payload cifrado más cabecera.

</details>
## Paso 6 — Lo que un packer real añade

```bash
python3 -c "
print('UPX: compresion + stub + reconstruccion de IAT')
print('este packer: XOR + memfd + fexecve, sin compresion ni IAT')"
```

**Antes de ejecutarlo.** ¿Qué le falta a este `packer` para ser como UPX?

**Qué deberías ver.**

```text
UPX: compresion + stub + reconstruccion de IAT
este packer: XOR + memfd + fexecve, sin compresion ni IAT
```

UPX comprime, añade un stub que descomprime en memoria y reconstruye la IAT antes de saltar al OEP. Este `packer` hace algo más simple: cifra con XOR, descifra en un `memfd` y ejecuta el binario entero con `fexecve`. No hay compresión, no hay reconstrucción de IAT y no hay OEP que buscar: el payload es un ELF completo.

Esa diferencia importa mucho para el análisis: con UPX se busca el OEP y se dumpea la memoria; con este `packer` se ve un `memfd` en `/proc` y se puede leer el payload descifrado de la memoria del proceso.

Ese `memfd` es también lo que hace que el proceso aparezca como `/memfd:carga (deleted)` en `/proc`, que es la huella que se busca en el análisis dinámico.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué tres cosas hace UPX que este `packer` no hace?</summary>

Comprimir, añadir stub y reconstruir la IAT.

</details>
## Lo que acabas de aprender

Empaquetar es, en esencia, poner una capa delante del binario original que hay que quitar, deshacer o rodear antes de poder ver el original tal como se escribió originalmente por su autor en su día mismo, sin más ni menos. Un XOR simple oculta cadenas pero no sube la entropía; un compresor sí. Un `packer` que ejecuta desde `memfd` no deja fichero en disco y se detecta por `(deleted)` y por hash nulo.

La taxonomía —compresor, protector, crypter, dropper, ofuscador— decide la técnica que se aplica: deshacer, rodear, seguir el comportamiento o simplificar.

## Cómo se corrige

El `packer` se corrige comprobando que el payload descifrado tiene el mismo tamaño que `victima` y que su SHA-256 coincide con el del original. Si no coincide, el XOR o la copia al `memfd` tienen un error.

La entropía se corrige midiendo por sección, no sobre el fichero entero: un fichero puede tener entropía media y una sección de 7,9. Y las cadenas se corrigen con `strings -n 4` además de `-n 8`, porque una cadena corta puede pasar desapercibida.

## Ejercicios

1. Cambia el XOR a dos bytes y comprueba si la entropía sube.
2. Comprime `victima` con `gzip -9` y mide la entropía del resultado.
3. Busca en `packer` la cadena `memfd_create` y explica por qué sí aparece.

## Para profundizar

- [Un packer casero](02-packer-casero.md) y [Desempaquetar](03-desempaquetar.md).
- [Ofuscación de código](04-ofuscacion-de-codigo.md).
- Documentación de UPX y de la entropía de Shannon.

## Fuentes

- Salidas capturadas con GCC 14.2.0, binutils y Python 3.13 sobre `labs/packers/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
