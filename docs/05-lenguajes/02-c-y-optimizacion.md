# C, la CRT y el efecto de `-O2`

**Nivel:** intermedio · **Duración:** 4 h · **Prerrequisitos:** 02/06, 02/07, 01/07

```text
$ objdump -d -M intel c_opt | sed -n '/<mul3>:/,/ret/p'
  40112a:	mov    DWORD PTR [rbp-0x4],edi
  40112d:	mov    edx,DWORD PTR [rbp-0x4]
  401130:	mov    eax,edx
  401132:	add    eax,eax
  401134:	add    eax,edx
$ objdump -d -M intel c_opt_o2 | sed -n '/<mul3>:/,/ret/p'
  401160:	lea    eax,[rdi+rdi*2]
  401163:	ret
```

La misma multiplicación por 3, ocho instrucciones con `-O0` y dos con `-O2`. No es ofuscación: es el optimizador haciendo su trabajo. Esta página compila el mismo fuente con `-O0`, `-O2` y `-Os`, compara los listados y muestra hasta dónde llega ese trabajo.

## Qué vas a saber hacer

- Explicar por qué `x*3` no usa `imul`.
- Reconocer la multiplicación mágica de una división por constante.
- Ver una función inlineada y su símbolo desaparecido.
- Comparar `-O2` con `-Os` en un bucle.
- Saber quién llama a `main` y qué hace la CRT antes.

## El artefacto

`labs/calc/c_opt.c` tiene una multiplicación, una división, una cadena de llamadas a una función estática y un bucle.

```bash
cd labs/calc
gcc -O0 -g -no-pie -fno-pie -Wall c_opt.c -o c_opt
gcc -O2 -g -no-pie -fno-pie -Wall c_opt.c -o c_opt_o2
gcc -Os -g -no-pie -fno-pie -Wall c_opt.c -o c_opt_os
./c_opt
./c_opt_o2
```

Salida:

```text
21 123 41 10
21 123 41 10
```

El fuente está en [assets/codigo/c_opt.c](../assets/codigo/c_opt.c).

## Paso 1 — `-O0`: todo a la pila

```bash
objdump -d -M intel c_opt | sed -n '/<mul3>:/,/ret/p'
```

**Antes de ejecutarlo.** `mul3(x)` devuelve `x * 3`. ¿Qué instrucción esperas ver?

**Qué deberías ver.**

```text
0000000000401126 <mul3>:
  401126:	55                  	push   rbp
  401127:	48 89 e5            	mov    rbp,rsp
  40112a:	89 7d fc            	mov    DWORD PTR [rbp-0x4],edi
  40112d:	8b 55 fc            	mov    edx,DWORD PTR [rbp-0x4]
  401130:	89 d0               	mov    eax,edx
  401132:	01 c0               	add    eax,eax
  401134:	01 d0               	add    eax,edx
  401136:	5d                  	pop    rbp
  401137:	c3                  	ret
```

No hay `imul`: `x*3` se hace como `x + x + x` (primero `add eax,eax` = 2x, luego `add eax,edx` = 3x). Eso no es una optimización de `-O2`: incluso con `-O0` el compilador elige el `add` porque es más corto y no necesita una multiplicación. El trabajo de `-O0` se ve en el resto: `push rbp`, `mov rbp,rsp`, guardar el parámetro en `[rbp-0x4]` y volver a cargarlo.

Con `-O0` el compilador traduce casi literalmente: cada variable vive en la pila, cada operación usa `eax`/`edx` y el marco se mantiene. Eso hace el listado largo y fácil de leer.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `mul3` no usa `imul` ni con `-O0`?</summary>

Porque sumar dos veces es más corto y más rápido que una multiplicación.

</details>

## Paso 2 — `-O2`: dos instrucciones

```bash
objdump -d -M intel c_opt_o2 | sed -n '/<mul3>:/,/ret/p'
```

**Antes de ejecutarlo.** Con optimización, ¿qué queda de la función?

**Qué deberías ver.**

```text
0000000000401160 <mul3>:
  401160:	8d 04 7f            	lea    eax,[rdi+rdi*2]
  401163:	c3                  	ret
```

`lea eax,[rdi+rdi*2]` calcula `rdi + rdi*2` en una sola instrucción, sin tocar memoria. `lea` es una operación aritmética con sintaxis de dirección: no lee `[rdi+rdi*2]`, calcula el valor de esa expresión. El parámetro ya está en `edi` (convención SysV) y el resultado en `eax`; ni pila ni marco.

Ese patrón —`lea` para sumas escaladas— es muy común en código optimizado: `x*5`, `x*9`, `x + y*4` y similares salen así. En x86-64 las escalas permitidas son 1, 2, 4 y 8; para factores como 3 o 5 se combinan dos operandos (`[rdi+rdi*2]`, `[rdi+rdi*4]`).

<details class="checkpoint">
<summary>Checkpoint: ¿Qué calcula `lea eax,[rdi+rdi*4]`?</summary>

<code>rdi + rdi*4</code>, es decir, <code>5*rdi</code>.

</details>

## Paso 3 — La división por constante

```bash
objdump -d -M intel c_opt_o2 | sed -n '/<entre10>:/,/ret/p'
```

**Antes de ejecutarlo.** `entre10(x)` devuelve `x / 10`. ¿Usa la instrucción `div`?

**Qué deberías ver.**

```text
0000000000401170 <entre10>:
  401170:	89 f8               	mov    eax,edi
  401172:	ba cd cc cc cc      	mov    edx,0xcccccccd
  401177:	48 0f af c2         	imul   rax,rdx
  40117b:	48 c1 e8 23         	shr    rax,0x23
  40117f:	c3                  	ret
```

No. Multiplica por `0xcccccccd` y desplaza 35 bits a la derecha. Es la misma idea que se vio con `0x66666667` para dividir entre 10 en módulo 32 bits (02/09): el compilador sustituye la división por una multiplicación por el inverso y un desplazamiento, porque `div` tarda muchas más vueltas.

Al leer código optimizado, ese `imul` con una constante «rara» seguido de `shr` es la firma de una división. Reconocerla evita pensar que hay un hash o una operación criptográfica donde solo hay `x / 10`.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el compilador puede sustituir `x / 10` por una multiplicación?</summary>

Porque el resultado de &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;x/10&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; es exactamente el de &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;(x * 0xcccccccd) &amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;&amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; 35&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; para todo &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;x&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; de 32 bits sin signo.

</details>

## Paso 4 — Inlining: la función desaparece

```bash
objdump -d -M intel c_opt | sed -n '/<encadena>:/,/ret/p' | head -14
objdump -d -M intel c_opt_o2 | sed -n '/<encadena>:/,/ret/p'
nm c_opt | grep doble
nm c_opt_o2 | grep -c doble
```

**Antes de ejecutarlo.** `encadena(x)` llama tres veces a `doble`, que es `static`. ¿Qué hace el optimizador?

**Qué deberías ver.**

```text
  401168:	48 83 ec 08         	sub    rsp,0x8
  40116c:	89 7d fc            	mov    DWORD PTR [rbp-0x4],edi
  40116f:	8b 45 fc            	mov    eax,DWORD PTR [rbp-0x4]
  401172:	89 c7               	mov    edi,eax
  401174:	e8 dd ff ff ff      	call   401156 <doble>
  401179:	89 c7               	mov    edi,eax
  40117b:	e8 d6 ff ff ff      	call   401156 <doble>
  401180:	89 c7               	mov    edi,eax
  401182:	e8 cf ff ff ff      	call   401156 <doble>
```

```text
0000000000401180 <encadena>:
  401180:	8d 04 fd 01 00 00 00 	lea    eax,[rdi*8+0x1]
  401187:	c3                  	ret
```

Tres llamadas se convierten en `x*8 + 1`, porque `doble(doble(doble(x)))` es `((2x)*2)*2 = 8x`. La función `doble` ya no existe en el binario optimizado: `nm c_opt` la muestra como `t doble` (local) y `nm c_opt_o2` no la encuentra (`0`).

Ese es el *inlining*: el cuerpo de la función se copia en el llamador y, si nadie más la usa, se elimina. En un binario real eso significa que puede haber menos funciones de las que se esperan, y que una misma función puede aparecer duplicada en varios llamadores. Para el revés, el símbolo ausente no es un problema de la herramienta: el código está ahí, expandido.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el optimizador puede eliminar `doble` pero no `mul3`?</summary>

Porque &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;doble&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; es &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;static&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y solo se llama desde &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;encadena&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, así que el compilador puede copiarla y borrarla; &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;mul3&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; no es &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;static&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y su símbolo es visible para otros objetos.

</details>

## Paso 5 — `-O2` frente a `-Os` en el bucle

```bash
objdump -d -M intel c_opt_o2 | sed -n '/<suma>:/,/ret/p'
objdump -d -M intel c_opt_os | sed -n '/<suma>:/,/ret/p'
size c_opt c_opt_o2 c_opt_os
```

**Antes de ejecutarlo.** `suma` recorre un array de `int`. ¿En qué se diferencian el optimizador de velocidad y el de tamaño?

**Qué deberías ver.**

```text
0000000000401190 <suma>:
  401190:	85 f6               	test   esi,esi
  401192:	7e 1c               	jle    4011b0 <suma+0x20>
  401194:	48 63 f6            	movsxd rsi,esi
  401197:	31 c0               	xor    eax,eax
  401199:	48 8d 14 b7         	lea    rdx,[rdi+rsi*4]
  40119d:	0f 1f 00            	nop    DWORD PTR [rax]
  4011a0:	03 07               	add    eax,DWORD PTR [rdi]
  4011a2:	48 83 c7 04         	add    rdi,0x4
  4011a6:	48 39 d7            	cmp    rdi,rdx
  4011a9:	75 f5               	jne    4011a0 <suma+0x10>
  4011ab:	c3                  	ret
```

```text
000000000040119e <suma>:
  40119e:	31 c0               	xor    eax,eax
  4011a0:	31 d2               	xor    edx,edx
  4011a2:	39 c6               	cmp    esi,eax
  4011a4:	7e 08               	jle    4011ae <suma+0x10>
  4011a6:	03 14 87            	add    edx,DWORD PTR [rdi+rax*4]
  4011a9:	48 ff c0            	inc    rax
  4011ac:	eb f4               	jmp    4011a2 <suma+0x4>
  4011ae:	89 d0               	mov    eax,edx
  4011b0:	c3                  	ret
```

```text
   text    data     bss     dec     hex filename
   1489     544       8    2041     7f9 c_opt
   1218     544       8    1770     6ea c_opt_o2
   1216     544       8    1768     6e8 c_opt_os
```

`-O2` usa un bucle con puntero que avanza (`add rdi,0x4`) contra un final calculado (`lea rdx,[rdi+rsi*4]`), con un `nop` de alineación antes del cuerpo. `-Os` usa índice (`inc rax` y `[rdi+rax*4]`) y un `jmp` incondicional, que es dos bytes más corto pero hace una vuelta más por iteración. La diferencia en `.text` es de 2 bytes aquí; en un binario grande puede ser del 20 %.

Fíjese en el tamaño del fichero: `c_opt` ocupa 17712 bytes y `c_opt_o2` 18336, aunque `.text` es más pequeño. El ejecutable no crece por el código sino por la alineación de secciones y las tablas de unwind; mirar `ls -l` para comparar optimizaciones engaña.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `-O2` usa un puntero en vez de un índice?</summary>

Porque avanzar un puntero evita la escala por 4 en cada vuelta y libera un registro.

</details>

## Paso 6 — Quién llama a `main`: la CRT

```bash
objdump -d -M intel c_opt | sed -n '/<_start>:/,/hlt/p'
```

**Antes de ejecutarlo.** Un programa C no empieza en `main`. ¿Qué hay antes?

**Qué deberías ver.**

```text
0000000000401040 <_start>:
  401040:	31 ed               	xor    ebp,ebp
  401042:	49 89 d1            	mov    r9,rdx
  401045:	5e                  	pop    rsi
  401046:	48 89 e2            	mov    rdx,rsp
  401049:	48 83 e4 f0         	and    rsp,0xfffffffffffffff0
  40104d:	50                  	push   rax
  40104e:	54                  	push   rsp
  40104f:	45 31 c0            	xor    r8d,r8d
  401052:	31 c9               	xor    ecx,ecx
  401054:	48 c7 c7 d1 11 40 00 	mov    rdi,0x4011d1
  40105b:	ff 15 77 2f 00 00   	call   QWORD PTR [rip+0x2f77]  # 403fd8 <__libc_start_main@GLIBC_2.34>
  401061:	f4                  	hlt
```

`_start` es el punto de entrada que pone el enlazador. Prepara los argumentos y llama a `__libc_start_main` con `rdi = 0x4011d1`, que es la dirección de `main` (compruébalo con `nm c_opt | grep " T main"`). Los registros `rcx`, `r8` y `r9` van a cero o a valores por defecto: son los punteros a `init`, `fini` y `rtld_fini`, que se pasan como argumentos para que la libc ejecute constructores y destructores.

`__libc_start_main` es la CRT (*C runtime*): inicializa la libc, ejecuta los constructores de `.init_array`, llama a `main(argc, argv, envp)` y, al volver, ejecuta los destructores y `exit`. Por eso un binario puede tener funciones que se ejecutan antes de `main`: son constructores registrados en `.init_array`, que se vieron en 01/05.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dirección pasa `_start` a `__libc_start_main` en `rdi`?</summary>

La dirección de &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;main&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, que en este binario es &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0x4011d1&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Lo que acabas de aprender

El optimizador reescribe el código: `x*3` como `lea`, la división por constante como multiplicación con desplazamiento, las funciones estáticas desaparecen por inlining y los marcos se eliminan. `-Os` cambia el equilibrio entre tamaño y velocidad. Nada de eso es ofuscación; es lo que hay que descontar antes de llamar rareza a un listado.

Antes de `main` está la CRT: `_start` prepara los argumentos y llama a `__libc_start_main`, que inicializa, ejecuta constructores, llama a `main` y termina. Entender eso explica por qué `main` no es el punto de entrada y por qué hay código que corre antes de la primera línea del fuente.

## Ejercicios

1. Compila `c_opt.c` con `-O3` y mira si `suma` se vectoriza.
2. Cambia `mul3` por `mul7` y predice el `lea` antes de compilarlo.
3. Encuentra en `c_opt_o2` la dirección de `main` con `nm` y compárala con el `mov rdi` de `_start`.

## Para profundizar

- `gcc(1)`, secciones de `-O` y `-finline`.
- [C a ensamblador](../02-x86-64/07-c-a-asm.md) y [Compilación](../01-binarios/07-compilacion.md).
- [C++ en el binario](01-cpp-para-reversing.md) para lo que el optimizador no puede quitar.

## Fuentes

- Salidas capturadas con GCC 14.2.0 y binutils sobre `labs/calc/c_opt`.
