# Leyendo el bucle: un crackme con acumulador

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 07/01, 02/03

```text
$ ./crackme3 algoritmo
Correcto: bienvenido
$ strings -n 4 crackme3 | grep -E "algoritmo|Correcto"
Correcto: bienvenido
$ python3 -c "o=[0x61,0x13,0xec,0xe3,0xa7,0xfa,0x4a,0x73,0x94]; a=0; r=[]
for t in o: r.append((t-7*a)&0xff); a=t
print(bytes(r).decode())"
algoritmo
```

El tercer crackme no compara carácter a carácter: mantiene un acumulador que depende de todos los anteriores. `strings` no ayuda y un XOR constante no basta. Hay que leer el bucle, entender la fórmula y deshacerla. Esta página lo hace con `objdump`, `gdb` y un script de tres líneas.

## Qué vas a saber hacer

- Reconocer un acumulador en un bucle de `objdump`.
- Ver cómo el compilador multiplica por 7 sin `imul`.
- Leer la tabla de referencia en `.rodata`.
- Invertir la fórmula paso a paso y con sus datos.
- Parchear la decisión final en una copia propia.

## El artefacto

`labs/crackme/crackme3.c`, compilado con el `Makefile` del directorio.

```bash
cd labs/crackme
make
./crackme3 algoritmo
./crackme3 mal
```

Salida:

```text
Correcto: bienvenido
Incorrecto
```

## Paso 1 — `strings` no resuelve este

```bash
strings -n 4 crackme3 | grep -E "Correcto|Incorrecto|algoritmo|uso"
```

**Antes de ejecutarlo.** En 07/01 la clave estaba en `.rodata`. ¿Sigue estando aquí?

**Qué deberías ver.**

```text
uso: %s <clave>
Correcto: bienvenido
Incorrecto
```

No aparece ninguna clave. `crackme3` guarda solo la tabla de valores esperados del acumulador, no la contraseña. Eso obliga a leer el código: es el salto de dificultad que separa un reto de `strings` de un reto de lectura.

Ese es el patrón que se repite en retos y en binarios reales: la cadena que se compara no existe en el fichero, pero existe la tabla contra la que se compara. `strings` encuentra la tabla solo si tiene caracteres imprimibles; aquí son bytes sueltos y no aparece nada útil. La consecuencia práctica es que `strings` deja de ser suficiente y hay que pasar directamente al listado desensamblado del bucle completo paso a paso y con sus datos.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `strings` ya no encuentra la clave?</summary>

Porque la clave no está guardada: solo la tabla de acumuladores, que no es la clave.

</details>

## Paso 2 — La longitud

```bash
objdump -d -M intel crackme3 | sed -n '/<valida>:/,/ret/p' | sed -n '8,14p'
```

**Antes de ejecutarlo.** `valida` empieza llamando a `strlen`. ¿Con qué compara el resultado?

**Qué deberías ver.**

```text
  401159:	e8 e2 fe ff ff      	call   401040 <strlen@plt>
  40115e:	48 89 45 e8         	mov    QWORD PTR [rbp-0x18],rax
  401162:	48 83 7d e8 09      	cmp    QWORD PTR [rbp-0x18],0x9
  401167:	74 07               	je     401170 <valida+0x2a>
  401169:	b8 00 00 00 00      	mov    eax,0x0
  40116e:	eb 5b               	jmp    4011cb <valida+0x85>
```

`cmp ...,0x9` y `je`: la clave tiene que medir 9 caracteres. Si no, `valida` devuelve 0 y `main` imprime «Incorrecto». Esa comprobación es la primera que se encuentra y la más fácil de parchear, pero no basta: con la longitud correcta el bucle sigue comprobando el contenido.

Fíjese en que el 9 viene de `sizeof objetivo`, que es la tabla de 9 bytes. El compilador lo ha plegado a una constante: no hay ninguna variable de longitud en el binario.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos caracteres debe tener la clave y de dónde sale ese número?</summary>

Nueve caracteres; sale de &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;sizeof objetivo&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, la tabla de 9 bytes.

</details>

## Paso 3 — El bucle y la multiplicación por 7

```bash
objdump -d -M intel crackme3 | sed -n '/40117e:/,/4011a8:/p'
```

**Antes de ejecutarlo.** El fuente hace `acc = acc * 7 + s[i]`. ¿Cómo se multiplica por 7 sin `imul`?

**Qué deberías ver.**

```text
  40117e:	0f b6 55 ff         	movzx  edx,BYTE PTR [rbp-0x1]
  401182:	89 d0               	mov    eax,edx
  401184:	c1 e0 03            	shl    eax,0x3
  401187:	29 d0               	sub    eax,edx
  401189:	89 c1               	mov    ecx,eax
  40118b:	48 8b 55 d8         	mov    rdx,QWORD PTR [rbp-0x28]
  40118f:	48 8b 45 f0         	mov    rax,QWORD PTR [rbp-0x10]
  401193:	48 01 d0            	add    rax,rdx
  401196:	0f b6 00            	movzx  eax,BYTE PTR [rax]
  401199:	01 c8               	add    eax,ecx
  40119b:	88 45 ff            	mov    BYTE PTR [rbp-0x1],al
```

`shl eax,0x3` multiplica por 8 y `sub eax,edx` resta el valor original: `8x - x = 7x`. Es el mismo truco de `lea` que se vio en 05/02, aplicado a un byte. Después `add rax,rdx` calcula `s + i`, `movzx` carga `s[i]`, `add eax,ecx` suma el acumulador y `mov BYTE PTR [rbp-0x1],al` guarda el resultado truncado a 8 bits.

Ese truncado es parte de la fórmula: `acc` es un `unsigned char`, así que la multiplicación y la suma se hacen módulo 256. Sin eso, la inversión sería distinta.

Ese patrón de tres instrucciones —cargar el acumulador, multiplicarlo por una constante con `shl`/`sub` o `lea`, sumar el carácter y guardarlo— es lo que se busca al leer un bucle de este tipo. Con `-O2` el compilador puede usar `lea eax,[rdx*8]` y restar, o combinar la suma con la carga; con `-O0` se ve paso a paso, que es lo que conviene para aprender la forma.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos instrucciones implementan `acc * 7` y por qué funcionan?</summary>

<code>shl eax,0x3</code> y <code>sub eax,edx</code>: <code>8x - x = 7x</code>.

</details>

## Paso 4 — La comparación y la tabla

```bash
objdump -d -M intel crackme3 | sed -n '/4011a2:/,/4011b5:/p'
objdump -s -j .rodata crackme3 | head -5
```

**Antes de ejecutarlo.** Después de actualizar el acumulador, el código lo compara con algo. ¿Con qué?

**Qué deberías ver.**

```text
  4011a2:	48 05 08 20 40 00   	add    rax,0x402008
  4011a8:	0f b6 00            	movzx  eax,BYTE PTR [rax]
  4011ab:	38 45 ff            	cmp    BYTE PTR [rbp-0x1],al
  4011ae:	74 07               	je     4011b7 <valida+0x71>
  4011b0:	b8 00 00 00 00      	mov    eax,0x0
  4011b5:	eb 14               	jmp    4011cb <valida+0x85>
```

```text
 402000 01000200 6113ece3 a7fa4a73 9475736f  ....a.....Js.uso:
```

`add rax,0x402008` apunta a la tabla `objetivo`, que empieza en `0x402008`. Los bytes son `61 13 ec e3 a7 fa 4a 73 94`, nueve en total. `cmp BYTE PTR [rbp-0x1],al` compara el acumulador con `objetivo[i]` y `je` continúa el bucle si coinciden; si no, devuelve 0.

Esa es toda la comprobación: no hay una segunda condición ni un hash. Con la tabla y la fórmula, la clave se calcula.

<details class="checkpoint">
<summary>Checkpoint: ¿En qué dirección está la tabla y cuántos bytes tiene?</summary>

En &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0x402008&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, nueve bytes.

</details>

## Paso 5 — Invertir la fórmula

```bash
python3 - <<'EOF'
o = [0x61, 0x13, 0xec, 0xe3, 0xa7, 0xfa, 0x4a, 0x73, 0x94]
acc = 0
r = []
for t in o:
    r.append((t - 7 * acc) & 0xff)
    acc = t
print(bytes(r).decode())
EOF
./crackme3 algoritmo
```

**Antes de ejecutarlo.** La fórmula es `objetivo[i] = (acc_anterior * 7 + s[i]) mod 256`. ¿Cómo se despeja `s[i]`?

**Qué deberías ver.**

```text
algoritmo
Correcto: bienvenido
```

Se despeja `s[i] = (objetivo[i] - 7 * acc_anterior) mod 256`, y el acumulador anterior es el `objetivo[i-1]` que ya se conoce (o 0 para el primero). Por eso se recorre la tabla en orden: cada paso da un carácter y actualiza el acumulador con el valor de la tabla, no con el carácter calculado.

Ese detalle es el que se pasa por alto: si se actualizara `acc` con el carácter, la segunda vuelta saldría mal. La comprobación con `./crackme3 algoritmo` lo confirma.

Ese tipo de inversión es la razón de que los retos pidan «leer el código»: no hay un atajo, pero tampoco hace falta fuerza bruta. Si la operación no fuera reversible —por ejemplo, si se perdieran bits con un `&` o un desplazamiento a la derecha— habría que probar caracteres uno a uno, que es lo que se hace con un ataque de fuerza bruta cuando la fórmula no se puede despejar.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el acumulador se actualiza con `objetivo[i]` y no con el carácter calculado?</summary>

Porque el acumulador después de cada vuelta es exactamente &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;objetivo[i]&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, que es lo que la siguiente vuelta necesita.

</details>

## Paso 6 — Confirmar en `gdb` y parchear

```bash
gdb -q -batch -ex "b *0x4011ab" -ex "run algoritmx" -ex "p/x \$al" -ex "p/x *(unsigned char*)(\$rbp-1)" ./crackme3 2>&1 | tail -4
```

**Antes de ejecutarlo.** Con una clave casi correcta (`algoritmx`), ¿qué se ve en la primera comparación?

**Qué deberías ver.**

```text
Breakpoint 1, valida (s=0x7fffea18eabf "algoritmx") at crackme3.c:12
12	        if (acc != objetivo[i]) return 0;
$1 = 0x61
$2 = 0x61
```

En la primera vuelta `al` y el acumulador valen los dos `0x61`: coinciden. El fallo de `algoritmx` está en la última letra, y el bucle se detiene en la novena vuelta. Ese breakpoint es la forma de ver el acumulador en cada paso si la clave no saliera.

Y el parche de la decisión final:

```bash
cp crackme3 crackme3_patched
python3 - <<'EOF'
b = bytearray(open("crackme3_patched", "rb").read())
assert b[0x1217] == 0x74 and b[0x1218] == 0x11
b[0x1217] = 0x90
b[0x1218] = 0x90
open("crackme3_patched", "wb").write(b)
EOF
./crackme3_patched malo
```

**Qué deberías ver.**

```text
Correcto: bienvenido
```

El `je` de `main` en `0x401217` salta a «Incorrecto» cuando `valida` devuelve 0. Convertido en dos `nop`, la ejecución sigue al mensaje de éxito. El offset en el fichero es `0x1217`, otra vez `dirección - 0x401000 + 0x1000`.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué instrucción de `main` se parchea y qué byte cambia?</summary>

El &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;je&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; de &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0x401217&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;; &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;74 11&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; se convierte en &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;90 90&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Lo que acabas de aprender

Un acumulador es un bucle con una operación que depende del estado anterior. Se reconoce en el listado por el patrón `movzx` del acumulador, una multiplicación (a menudo como `shl` + `sub`), la carga del carácter, la suma y el almacén del resultado. La comparación con la tabla de `.rodata` da los valores finales, y la fórmula se invierte paso a paso si la operación es reversible.

Con eso, `crackme3` se resuelve sin `strings`, sin `strcmp` y sin ejecutar el programa con la clave correcta: leyendo el bucle y haciendo la cuenta. El parche final es la comprobación de que se ha entendido exactamente qué decide el programa y en qué instrucción exacta lo decide.

## Ejercicios

1. Cambia la clave de `crackme3.c` por `reversing` (9 letras), recalcula la tabla con un script y compila.
2. Cambia el multiplicador de 7 a 3 y resuelve el reto sin mirar el fuente.
3. Parchea `crackme3` en el bucle para que acepte cualquier cadena de longitud 9 y explica por qué funciona.

## Para profundizar

- [Crackme propio](01-crackme-propio.md) para el caso de `strcmp` y XOR.
- [C, CRT y optimización](../05-lenguajes/02-c-y-optimizacion.md) para `shl`/`sub` y `lea`.
- [Flujo completo](../06-herramientas/06-flujo-completo.md) para el método general.

## Fuentes

- Salidas capturadas con GCC 14.2.0, binutils y GDB 16.3 sobre `labs/crackme/crackme3`.
