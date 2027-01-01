# Un crackme propio: de `strings` a la clave cifrada

**Nivel:** principiante · **Duración:** 3 h · **Prerrequisitos:** 06/01, 02/07

```text
$ ./crackme s3cr3t!
Correcto: bienvenido
$ strings -n 4 crackme | grep s3cr3t
s3cr3t!
$ ./crackme2 malo
Incorrecto
$ python3 -c "print(bytes(b^0x5a for b in bytes([0x29,0x69,0x39,0x28,0x69,0x2e,0x7b])).decode())"
s3cr3t!
```

Dos crackmes mínimos escritos para este curso. El primero guarda la clave en `.rodata` y la revela con `strings`; el segundo la cifra con un XOR y obliga a leer el bucle. Entre los dos está todo el método: triaje, lectura estática, depuración, resolver y parchear. Se analizan binarios propios, compilados aquí, en un entorno propio.

## Qué vas a saber hacer

- Resolver un crackme por cadenas, por listado y por depurador.
- Ver el argumento esperado de un `strcmp` sin conocerlo de antemano.
- Invertir un XOR simple leyendo `.rodata` y el bucle.
- Parchear una comparación y comprobar el efecto.
- Explicar por qué el parcheo se hace solo sobre binarios propios.

## Los artefactos

Están en `labs/crackme/`: `crackme.c`, `crackme2.c` y un `Makefile`.

```bash
cd labs/crackme
make
./crackme s3cr3t!
./crackme2 malo
```

Salida:

```text
Correcto: bienvenido
Incorrecto
```

## Paso 1 — `strings`: el primer intento siempre

```bash
strings -n 4 crackme | grep -E "Correcto|Incorrecto|s3cr3t|uso"
```

**Antes de ejecutarlo.** El programa pide una clave por argumento. ¿Dónde puede estar guardada?

**Qué deberías ver.**

```text
uso: %s <clave>
Correcto: bienvenido
Incorrecto
s3cr3t!
```

`strings` encuentra la clave tal cual, porque `crackme.c` la declara en `.rodata` y el compilador no la camufla. Con esa salida el reto está resuelto en un comando: `./crackme s3cr3t!`.

Ese es el escenario más común en un reto de iniciación y el más raro en un binario real: las claves y las cadenas de comparación suelen estar transformadas. Pero `strings` se ejecuta igualmente: es el paso cero, cuesta un segundo y a veces resuelve el reto entero.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `strings` ve la clave y el código no la oculta?</summary>

Porque está guardada como cadena literal en &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.rodata&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;strings&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; lee esa sección.

</details>

## Paso 2 — El listado estático

```bash
objdump -d -M intel crackme | sed -n '/<clave>:/,/ret/p'
objdump -d -M intel crackme | sed -n '/<main>:/,/ret/p' | sed -n '12,22p'
```

**Antes de ejecutarlo.** `clave()` compara el argumento con una cadena. ¿Qué función de libc usa?

**Qué deberías ver.**

```text
0000000000401146 <clave>:
  401146:	55                  	push   rbp
  401147:	48 89 e5            	mov    rbp,rsp
  40114a:	48 83 ec 10         	sub    rsp,0x10
  40114e:	48 89 7d f8         	mov    QWORD PTR [rbp-0x8],rdi
  401152:	48 8b 45 f8         	mov    rax,QWORD PTR [rbp-0x8]
  401156:	be 40 20 40 00      	mov    esi,0x402040
  40115b:	48 89 c7            	mov    rdi,rax
  40115e:	e8 ed fe ff ff      	call   401050 <strcmp@plt>
  401163:	85 c0               	test   eax,eax
  401165:	0f 94 c0            	sete   al
```

Y en `main`:

```text
  4011b0:	e8 91 ff ff ff      	call   401146 <clave>
  4011b5:	85 c0               	test   eax,eax
  4011b7:	74 11               	je     4011ca <main+0x5d>
  4011b9:	bf 19 20 40 00      	mov    edi,0x402019
```

`clave` carga la dirección `0x402040` en `rsi` y llama a `strcmp`. El símbolo que acompaña a ese `mov` (`<esperada.0>`) es un lujo: aunque no estuviera, la dirección `0x402040` es la clave y `x/s 0x402040` la muestra. Después, `test eax,eax` y `sete al` convierten el resultado de `strcmp` en un booleano: 1 si son iguales, 0 si no. Y en `main`, `test eax,eax` seguido de `je` es el patrón de «si el resultado es cero, salta a la rama de error»; si no salta, imprime el mensaje de `0x402019`.

Esa lectura ya resuelve el reto sin ejecutarlo: el `mov esi` da la dirección de la cadena esperada, y `je` dice que el cero significa «incorrecto».

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dirección carga `clave` en `rsi` y qué hay ahí?</summary>

La dirección &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0x402040&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, que contiene &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;&amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;quot;s3cr3t!&amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;quot;&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Paso 3 — `gdb`: ver los dos argumentos de `strcmp`

```bash
gdb -q -batch -ex "b strcmp" -ex "run prueba" -ex "x/s \$rdi" -ex "x/s \$rsi" ./crackme 2>&1 | tail -3
```

**Antes de ejecutarlo.** `strcmp` recibe dos punteros. Uno es lo que se escribió; el otro, lo que se espera. ¿Cuál es cuál?

**Qué deberías ver.**

```text
Breakpoint 1, 0x000070a756cb2df0 in ?? () from /lib/x86_64-linux-gnu/libc.so.6
0x7ffc00fdeac3:	"prueba"
0x402040 <esperada.0>:	"s3cr3t!"
```

`rdi` es el primer argumento (lo que el usuario escribió, `"prueba"`) y `rsi` el segundo (la cadena esperada, `"s3cr3t!"`). El depurador no hace falta para resolver este reto, pero confirma la hipótesis del listado: `strcmp` se llama con la entrada del usuario y la cadena de `.rodata`.

Poner un breakpoint en una función de libc es la forma más rápida de ver qué se le pasa. Si el programa comparara contra un valor calculado en tiempo de ejecución, en lugar de contra una cadena de `.rodata`, este breakpoint sería la forma de verlo.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `rdi` contiene `"prueba"` y no `"s3cr3t!"`?</summary>

Porque &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;strcmp&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; se llama como &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;strcmp(entrada, esperada)&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y el usuario pasó &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;&amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;quot;prueba&amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;quot;&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Paso 4 — El segundo crackme: sin cadenas

```bash
./crackme2 s3cr3t!
strings -n 4 crackme2 | grep -E "s3cr3t|Correcto|Incorrecto"
objdump -d -M intel crackme2 | sed -n '/<valida>:/,/ret/p' | sed -n '8,24p'
```

**Antes de ejecutarlo.** `crackme2` también compara. ¿Qué cambia?

**Qué deberías ver.**

```text
Correcto: bienvenido
Correcto: bienvenido
Incorrecto
```

`strings` ya no encuentra la clave: solo los mensajes. Y en el listado:

```text
  401159:	e8 e2 fe ff ff      	call   401040 <strlen@plt>
  40115e:	48 83 f8 07         	cmp    rax,0x7
  401162:	74 07               	je     40116b <valida+0x25>
...
  401180:	0f b6 00            	movzx  eax,BYTE PTR [rax]
  401183:	83 f0 5a            	xor    eax,0x5a
  401186:	89 c2               	mov    edx,eax
```

`valida` exige longitud 7 (`cmp rax,0x7`) y luego recorre la cadena: `movzx` carga un byte, `xor eax,0x5a` lo cifra y lo compara con una tabla. La tabla está en `.rodata`, en `cifrada`, y sus bytes son el texto original XOR 0x5a.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos comprobaciones hace `valida` antes de comparar cada byte?</summary>

La longitud (7) y el XOR de cada byte antes de comparar.

</details>

## Paso 5 — Resolver el XOR

```bash
objdump -s -j .rodata crackme2 | head -5
python3 -c "c=bytes([0x29,0x69,0x39,0x28,0x69,0x2e,0x7b]); print(bytes(b^0x5a for b in c).decode())"
```

**Antes de ejecutarlo.** Si el programa hace `s[i] ^ 0x5a == cifrada[i]`, ¿cómo se recupera la clave?

**Qué deberías ver.**

```text
 402000 01000200 29693928 692e7b75 736f3a20  ....)i9(i.{uso: 
 402010 2573203c 636c6176 653e0a00 436f7272  %s <clave>..Corr
```

```text
s3cr3t!
```

La tabla son los bytes `29 69 39 28 69 2e 7b`, que aparecen en `.rodata` a continuación de los datos de formato. Aplicar el mismo XOR a esos bytes da `s3cr3t!`, que es la clave. Se comprueba con `./crackme2 s3cr3t!` → `Correcto: bienvenido`.

El XOR es invertible y se deshace con la misma operación, que es la razón de que sea tan común en retos y en malware. Con un byte constante y una tabla corta, la solución es inmediata; con una clave más larga o derivada de otra cosa, hace falta leer el bucle con más cuidado.

Ese tipo de cifrado tan simple se encuentra mucho más de lo que parece: un XOR con una constante, un cambio de signo, un desplazamiento de bits. La herramienta para resolverlo es siempre la misma: encontrar la tabla de referencia en `.rodata`, leer el bucle que la transforma y hacer la operación inversa con un script de tres líneas.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué aplicar el mismo XOR dos veces devuelve el valor original?</summary>

Porque XOR es su propia inversa: &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;(x ^ k) ^ k = x&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Paso 6 — Parchear y comprobar

```bash
cp crackme crackme_patched
python3 - <<'EOF'
b = bytearray(open("crackme_patched", "rb").read())
assert b[0x11b7] == 0x74 and b[0x11b8] == 0x11
b[0x11b7] = 0x90
b[0x11b8] = 0x90
open("crackme_patched", "wb").write(b)
EOF
./crackme_patched malo
```

**Antes de ejecutarlo.** El `je` de `0x4011b7` salta a «Incorrecto» si `clave` devuelve cero. ¿Qué pasa si se convierte en dos `nop`?

**Qué deberías ver.**

```text
Correcto: bienvenido
```

Los dos bytes `74 11` (el `je` y su desplazamiento) se sustituyen por `90 90` (`nop`). Sin el salto, la ejecución sigue en `0x4011b9` e imprime el mensaje de éxito aunque la clave sea `"malo"`. El parche está en el fichero, en el offset `0x11b7`: en un `-no-pie` con `.text` en `0x401000`, el offset es `dirección - 0x401000 + 0x1000`.

Parchear es la prueba de que se ha entendido la comparación: cambiar un byte y ver el efecto confirma qué controla la decisión. Se hace solo sobre copias propias, en este caso el crackme que uno mismo ha compilado; en un binario ajeno, el permiso para modificarlo lo da la ley y la práctica habitual es documentar el parche en un informe, no distribuirlo.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el offset del byte en el fichero no es `0x4011b7`?</summary>

Porque la dirección virtual de &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.text&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; (&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0x401000&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;) se carga en el offset &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0x1000&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; del fichero.

</details>

## Por qué estos retos son legales

Los dos binarios se escriben y compilan en el laboratorio, así que no hay derechos de terceros que respetar: se puede desensamblar, parchear y publicar el análisis. Ese es el modelo que sigue el curso para todo lo que conlleva modificar un binario. Los talleres y los labs reales del módulo 07 trabajan con software libre, con versiones vulnerables publicadas a propósito o con binarios propios; lo que no se hace es parchear software de otro sin autorización.

Para el lector que quiera más, los crackmes públicos son la continuación natural: son binarios escritos para ser resueltos, y casi todos se publican con permiso implícito para analizarlos. La lista de dónde encontrarlos está en el anexo de plataformas de práctica, con las notas sobre cuáles siguen activos.

## Lo que acabas de aprender

Un crackme se ataca en el mismo orden que un binario desconocido: `strings` primero, listado después, depurador para confirmar. Con la clave en `.rodata` se resuelve con `strings` o con `x/s`; con un XOR, leyendo el bucle y deshaciendo la transformación; y siempre se puede comprobar parcheando la comparación en una copia propia.

El reto en sí importa menos que el hábito: buscar la comparación, entender qué significa su resultado, verificar con una entrada nueva y, cuando se cambia algo, saber exactamente por qué funciona.

## Ejercicios

1. Cambia la clave de `crackme.c` por otra de diez caracteres, recompila y resuélvelo con `strings` y con `gdb`.
2. Cambia el XOR de `crackme2.c` a `0xa5`, recompila y resuelve sin mirar el fuente.
3. Parchea `crackme2` para que siempre imprima «Correcto» y explica qué instrucción habría que tocar.

## Para profundizar

- [Triaje y flujo](../06-herramientas/01-flujo-de-trabajo.md) y [Flujo completo](../06-herramientas/06-flujo-completo.md).
- `man 1 strings`, `man 1 objdump`, `man 1 gdb`.
- Módulo 03 para el mismo reto en ARM64 (`qemu-aarch64`).

## Fuentes

- Salidas capturadas con GCC 14.2.0, binutils y GDB 16.3 sobre `labs/crackme/crackme` y `crackme2`.
