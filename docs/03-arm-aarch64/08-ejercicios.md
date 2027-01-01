# Ejercicios del módulo 03: cinco cálculos en ARM64

**Nivel:** básico · **Duración:** 2 h · **Prerrequisitos:** 03/01 a 03/07

```text
$ qemu-aarch64 ./arm_frame_canary $(python3 -c "print('A'*16)")
suma=14 fact=120 buf=AAAAAAAAAAAAAAAA
$ qemu-aarch64 ./arm_frame_canary $(python3 -c "print('A'*17)")
*** stack smashing detected ***: terminated
```

Dieciséis bytes caben en el búfer; diecisiete ya no. El byte diecisiete es el primero del canario. Este tipo de cuenta —offset de un campo, distancia a un registro guardado, registros usados por una función— es lo que se practica en estas páginas, y es lo que se pide en estos ejercicios.

## Qué vas a saber hacer

- Calcular la distancia de un búfer a un canario desde el listado.
- Escribir una función ARM64 en ensamblador y llamarla desde C.
- Localizar el noveno argumento en la pila.
- Traducir una instrucción A64 a su equivalente ARM32.
- Encontrar el símbolo JNI de una función nativa.

## Paso 1 — La distancia al canario

```bash
aarch64-linux-gnu-objdump -d arm_frame_canary | sed -n '/<vulnerable>:/,/str.*sp, #40/p' | tail -4
```

**Antes de ejecutarlo.** El búfer está en `[sp, #0x18]` y el canario en `[sp, #40]`. ¿Cuántos bytes hay de uno a otro?

**Qué deberías ver.**

```text
  400828:	f00004e0 	adrp	x0, 49f000 <map+0x160>
  40082c:	f9462c00 	ldr	x0, [x0, #3160]
  400830:	f9400001 	ldr	x1, [x0]
  400834:	f90017e1 	str	x1, [sp, #40]
```

`40 - 24 = 16` bytes. El canario ocupa 8, así que el byte 17 de la cadena es el que pisa su byte menos significativo. Y como el canario termina en `00`, una cadena de 16 caracteres más el nulo lo deja intacto (el nulo cae en el byte 16, que es el relleno). Se comprueba:

```bash
qemu-aarch64 ./arm_frame_canary $(python3 -c "print('A'*16)")
qemu-aarch64 ./arm_frame_canary $(python3 -c "print('A'*17)")
```

**Qué deberías ver.**

```text
suma=14 fact=120 buf=AAAAAAAAAAAAAAAA
*** stack smashing detected ***: terminated
```

El byte que falta es el terminador: `strcpy` escribe los 16 caracteres y después el `00`. Ese `00` cae en el byte 16, que es el relleno entre el búfer y el canario, y no lo modifica. Con 17 caracteres, el terminador cae en el byte 17 y el byte 17 es el primero del canario, que ya no es cero. Esa es la razón de que el canario termine en `00`: una copia de cadena que se pase de largo por un byte no lo cambia por completo.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué 16 caracteres más el nulo no activan el canario?</summary>

Porque el nulo del terminador cae en el byte de relleno posterior al búfer y no alcanza el canario.

</details>

## Paso 2 — Una función ARM64 a mano

```bash
aarch64-linux-gnu-gcc -O0 -g -no-pie arm_asm.c arm_asm.S -o arm_asm -static
qemu-aarch64 ./arm_asm
aarch64-linux-gnu-objdump -d arm_asm | sed -n '/<suma_asm>:/,/ret/p'
```

**Antes de ejecutarlo.** `suma_asm` suma dos `long`. ¿Qué instrucciones necesita?

**Qué deberías ver.**

```text
asm=42
0000000000400750 <suma_asm>:
  400750:	8b010000 	add	x0, x0, x1
  400754:	d65f03c0 	ret
```

Dos instrucciones: `add x0, x0, x1` y `ret`. Los argumentos llegan en `x0` y `x1` porque así lo dice AAPCS64, y el resultado vuelve en `x0`. No hay prólogo ni marco porque no se usa la pila. El directivo `.type suma_asm, %function` marca el símbolo como función; sin él, `nm` lo mostraría como `NOTYPE` y el cargador no lo trataría como código.

El ensamblador no necesita declarar el tamaño de la pila porque no la usa. Si la función llamara a otra o usara variables locales, tendría que abrir marco con `stp x29, x30, [sp, #-16]!` y cerrarlo antes de `ret`; el ejemplo de `factorial` en 03/04 muestra ese caso.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué registro devuelve el resultado de una función ARM64 que suma dos `long`?</summary>

<code>x0</code>.

</details>

## Paso 3 — El noveno argumento

```bash
aarch64-linux-gnu-objdump -d arm_args | sed -n '/<sum9>:/,/ret/p' | sed -n '2,10p'
```

**Antes de ejecutarlo.** `sum9` recibe nueve `long` enteros. Los ocho primeros van en registros. ¿Dónde está el noveno al entrar?

**Qué deberías ver.**

```text
  400770:	d10103ff 	sub	sp, sp, #0x40
  400774:	f9001fe0 	str	x0, [sp, #56]
  400778:	f9001be1 	str	x1, [sp, #48]
  40077c:	f90017e2 	str	x2, [sp, #40]
  400780:	f90013e3 	str	x3, [sp, #32]
  400784:	f9000fe4 	str	x4, [sp, #24]
  400788:	f9000be5 	str	x5, [sp, #16]
  40078c:	f90007e6 	str	x6, [sp, #8]
  400790:	f90003e7 	str	x7, [sp]
```

El noveno no lo carga ninguna de esas instrucciones: al entrar está en `[sp]` del marco del llamador, que pasa a ser `[sp + 64]` después de `sub sp, sp, #0x40`. Es decir, en `[sp, #64]` del marco de `sum9`. La función lo leerá de ahí. El llamador lo escribió con `str x0, [sp]` antes del `bl` (03/01, paso 3).

Esa es la razón de que el compilador reserve `0x40` bytes en `sum9`: los ocho primeros argumentos se guardan en la zona alta del marco y el noveno queda por encima, en el marco del llamador. Si la función tuviera diez argumentos, el décimo estaría en `[sp, #72]`. La regla es siempre la misma: los que no caben en `x0`–`x7` van en la pila, en orden, y el callee los lee con un desplazamiento positivo desde su propio `sp`.

<details class="checkpoint">
<summary>Checkpoint: ¿En qué offset del marco de `sum9` está el noveno argumento después del prólogo?</summary>

En &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;[sp, #64]&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Paso 4 — La misma instrucción en A32

```bash
arm-linux-gnueabihf-objdump -d arm32_o2 | sed -n '/<lee>:/,/bx.*lr/p' | head -2
aarch64-linux-gnu-objdump -d arm_mem_o2 | sed -n '/<leer_indice>:/,/ret/p' | head -2
```

**Antes de ejecutarlo.** `lee(a, i)` y `leer_indice(a, i)` hacen `a[i]`. ¿Qué instrucción usa cada arquitectura?

**Qué deberías ver.**

```text
   103f0:	e7900101 	ldr	r0, [r0, r1, lsl #2]
   103f4:	e12fff1e 	bx	lr
```

```text
0000000000400850 <leer_indice>:
  400850:	b861d800 	ldr	w0, [x0, w1, sxtw #2]
  400854:	d65f03c0 	ret
```

Las dos escalan el índice por 4 dentro de la propia carga. La diferencia es la extensión de signo explícita en A64 (`sxtw`) y que en A32 el registro es de 32 bits y no hace falta. En A64, si el índice es `int` puede ser negativo; `sxtw` extiende el bit de signo a 64 antes de escalar. En A32 el índice ya es de 32 bits.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué en A32 no hace falta `sxtw`?</summary>

Porque el índice ya es un registro de 32 bits y se usa como tal.

</details>

## Paso 5 — El símbolo JNI

```bash
nm -D labs/android/build/lib/arm64-v8a/libsuma.so | grep Java
```

**Antes de ejecutarlo.** El smali declara `sumaNativo` como `native` en la clase `calc.Suma` y carga `libsuma.so`. ¿Qué nombre debe exportar la biblioteca?

**Qué deberías ver.**

```text
0000000000000264 T Java_calc_Suma_sumaNativo
```

El nombre se construye con `Java_`, el paquete y la clase unidos por `_`, y el método. La `T` indica que es un símbolo de texto (código) y la dirección `0x264` es su offset en la biblioteca compartida. Con `objdump -d` en esa dirección aparece `add w0, w1, w0`: la suma de los dos enteros de Java, recibidos en `w2` y `w3` después de `JNIEnv*` y `jclass`.

Si el método estuviera sobrecargado, el nombre sería `Java_calc_Suma_sumaNativo__II`; si el paquete tuviera un guion bajo, se sustituiría por `_1`. Y si la biblioteca registrara sus métodos con `RegisterNatives`, no habría ningún símbolo `Java_*`.

En un APK real, esa búsqueda se hace con `nm -D` sobre cada `.so` de `lib/` y se cruza con los métodos `native` del smali. Si los nombres no coinciden, el método no se puede llamar; si coinciden, la lógica puede estar entera en C y el Java ser solo una cáscara. Esa división es lo primero que se decide al analizar una app: cuánto hay en smali y cuánto en nativo.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos argumentos van antes de los parámetros de Java en una función JNI?</summary>

<code>JNIEnv *</code> y el <code>jobject</code>/<code>jclass</code>.

</details>

## Cómo se corrige un ejercicio

La corrección no consiste en comparar con una solución escrita: consiste en que la cuenta cuadre con el listado. Si se calcula una distancia, se busca en el `objdump` el offset del búfer y el del canario y se resta. Si se escribe una función en asm, se compila, se ejecuta con `qemu-aarch64` y se mira que el resultado sea el esperado y que el listado contenga solo las instrucciones previstas, sin prólogos ni marcos de pila de más de lo estrictamente necesario en estos casos.

Cuando la cuenta no cuadra, hay tres causas habituales. La primera es confundir el tamaño del elemento al escalar un índice: `lsl #2` para `int`, `#3` para `long`. La segunda es olvidar que el compilador coloca las variables locales en el orden que quiere, no en el de declaración: dos variables contiguas en el fuente pueden estar separadas en la pila. La tercera es no contar el byte del terminador de una cadena, que es justo el que decide si un desbordamiento toca el canario o no.

Por eso conviene comprobar siempre con dos herramientas: el cálculo con `objdump` y la ejecución con `qemu-aarch64`. Si las dos coinciden, el ejercicio está bien resuelto; si no coinciden, el fallo está en la hipótesis sobre el offset o sobre el tamaño del elemento.

## Ejercicios propuestos

1. Escribe en ARM64 una función `doble` que multiplique por 2 en `x0` y compruébala desde C.
2. Cambia `arm_asm.S` para que sume tres `long` y llama a la función con 1, 2 y 3.
3. Calcula la distancia del búfer de `vulnerable` a `x30` guardado en `arm_frame` sin canario.
4. ¿Cuántos bytes ocupa una instrucción A64? ¿Y una Thumb? Compruébalo con `objdump` y `readelf -S`.
5. Ejecuta `dexdump -d` sobre `classes.dex` y localiza el número de instrucciones de `suma`.

## Soluciones

1. `add x0, x0, x0` seguido de `ret`; llamada desde C con `extern long doble(long)`.
2. La tercera se pasa en `x2`: `add x0, x0, x1` y `add x0, x0, x2`, o `add x0, x0, x1` + `add x0, x0, x2`; el resultado sigue siendo `x0`.
3. El búfer está en `[sp, #0x20]` y `x30` en `[sp, #8]`; como el búfer está por encima, la distancia es negativa: el desbordamiento no alcanza `x30` directamente, sale del marco hacia el de `main`.
4. A64, 4 bytes siempre; Thumb, 2 o 4. Se ve en el tamaño de la sección `.text` y en los listados (`4293` son 2 bytes, `f85d 7b04` son 4).
5. `add-int` y `return` son 2 instrucciones y `insns size: 3` unidades de 16 bits (una instrucción Dalvik puede ocupar una o dos).

## Para profundizar

- [Registros y ABI](01-registros-y-abi.md), [Marcos de pila](04-marcos-de-pila.md) y [Android](07-android.md).
- AAPCS64 para las reglas de argumentos.
- `qemu-aarch64 -strace` y `gdb-multiarch` para verificaciones.

## Fuentes

- Salidas capturadas con GCC 14.2.0 (aarch64-linux-gnu y arm-linux-gnueabihf), QEMU y binutils sobre `labs/calc` y `labs/android`.
