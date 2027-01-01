# Del DEX al `.so`: el puente JNI

**Nivel:** intermedio · **Duración:** 4 h · **Prerrequisitos:** 08.1/02, 03/07, 03/04

```text
$ nm -D build/lib/arm64-v8a/libsuma.so | grep Java
00000000000002bc T Java_calc_Suma_mezcla
0000000000000294 T Java_calc_Suma_sumaNativo
$ aarch64-linux-gnu-objdump -d build/lib/arm64-v8a/libsuma.so | sed -n '/mezcla>:/,/ret/p' | grep lsl
 2d8:	531f7800 	lsl	w0, w0, #1
 2e0:	531e7400 	lsl	w0, w0, #2
```

Un método `native` en el DEX y un símbolo `Java_...` en el `.so`. Entre los dos hay un contrato: los dos primeros argumentos de la función nativa son `JNIEnv *` y `jclass`, y los parámetros de Java empiezan en el tercero. Esta página conecta las dos mitades, lee el AArch64 de la función y la verifica fuera del móvil.

## Qué vas a saber hacer

- Leer la declaración `native` en smali y su llamada con `invoke-static`.
- Localizar el símbolo exportado con `nm -D`.
- Explicar los dos argumentos ocultos de JNI.
- Leer una multiplicación por 13 en AArch64.
- Verificar la función nativa en el host con el mismo fuente.

## El artefacto

`labs/android/suma.so.c` tiene ahora dos funciones y `Suma.smali` un método `mezcla` nativo y un `validaNativo` que lo llama en bucle.

```bash
cd labs/android
bash build.sh
nm -D build/lib/arm64-v8a/libsuma.so | grep Java
```

Salida:

```text
00000000000002bc T Java_calc_Suma_mezcla
0000000000000294 T Java_calc_Suma_sumaNativo
```

## Paso 1 — La declaración y la llamada en smali

```bash
grep -n "native\|invoke-static" build/out/smali/calc/Suma.smali
```

**Antes de ejecutarlo.** Un método `native` no tiene cuerpo en smali; otro método lo llama. ¿Cómo se ve la llamada?

**Qué deberías ver.**

```text
16:    invoke-static {v0}, Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V
45:.method public static native mezcla(II)I
56:.method public static native sumaNativo(II)I
134:    invoke-static {v2, v3}, Lcalc/Suma;->mezcla(II)I
```

El método `mezcla` se declara con `native` y sin `.registers` ni cuerpo: solo la firma `(II)I`. La llamada desde `validaNativo` es un `invoke-static {v2, v3}, Lcalc/Suma;->mezcla(II)I` seguido de `move-result v2`, como cualquier método estático del DEX.

La diferencia entre un método normal y uno nativo no está en la forma de la llamada en el propio código smali del APK compilado, sino en cómo se resuelve: el runtime busca la implementación en las bibliotecas cargadas al principio (`loadLibrary("suma")` en `<clinit>`).

<details class="checkpoint">
<summary>Checkpoint: ¿Cómo se distingue en smali un método nativo de uno normal?</summary>

Por la palabra &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;native&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y la ausencia de cuerpo (ni &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.registers&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; ni &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.locals&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;).

</details>
## Paso 2 — El símbolo exportado

```bash
nm -D build/lib/arm64-v8a/libsuma.so | grep Java
```

**Antes de ejecutarlo.** El `.so` se compiló con `-nostdlib`. ¿Qué símbolos exporta para la clase `calc.Suma`?

**Qué deberías ver.**

```text
00000000000002bc T Java_calc_Suma_mezcla
0000000000000294 T Java_calc_Suma_sumaNativo
```

Dos símbolos de texto en la biblioteca: `Java_calc_Suma_mezcla` y `Java_calc_Suma_sumaNativo`. El nombre se forma con `Java_`, el paquete y la clase unidos por `_`, y el nombre del método. Si el método estuviera sobrecargado, el nombre llevaría la firma (`__II`); aquí no lo está.

Si la biblioteca no exportara esos dos símbolos —por ejemplo si registrara sus métodos con `RegisterNatives` en `JNI_OnLoad`—, `nm -D` no los mostraría y habría que buscar la función `JNI_OnLoad` en su lugar.

Un tercer detalle del nombre: si el paquete tuviera un guion bajo (`com.ejemplo_prueba`), se escribe como `_1` para distinguirlo del separador. En un APK real se ven nombres como `Java_com_ejemplo_app_NativeLib_1init`.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué nombre tendría el símbolo si el método `mezcla` estuviera sobrecargado con dos versiones `(II)I` e `(JJ)I`?</summary>

<code>Java_calc_Suma_mezcla__II</code> y <code>Java_calc_Suma_mezcla__JJ</code>, o una sola <code>Java_calc_Suma_mezcla</code> si no hay sobrecarga.

</details>
## Paso 3 — Los dos argumentos que no se ven

```bash
sed -n '1,14p' suma.so.c
```

**Antes de ejecutarlo.** La función C de `mezcla` recibe cuatro parámetros. ¿De dónde salen los dos primeros?

**Qué deberías ver.**

```text
typedef void *JNIEnv;
typedef void *jclass;

int Java_calc_Suma_sumaNativo(JNIEnv *env, jclass c, int a, int b) {
    (void)env; (void)c;
    return a + b;
}

int Java_calc_Suma_mezcla(JNIEnv *env, jclass c, int acc, int ch) {
    (void)env; (void)c;
    return (acc * 13 + ch) & 0xff;
}
```

Los dos primeros son obligatorios en toda función JNI por diseño del runtime: `JNIEnv *` es el puntero al entorno (la tabla de funciones que permiten crear objetos, leer cadenas, lanzar excepciones) y el segundo es `jclass` si el método es estático o `jobject` si es de instancia. Después vienen los parámetros Java: aquí `acc` y `ch`, dos `int`.

En un NDK real se usaría `#include <jni.h>` y los tipos serían `jint`, `jobject`, etc. Aquí no hay NDK instalado, así que las cabeceras se sustituyen por `typedef void *` y se declara la función con la firma que espera el runtime. Los parámetros son enteros de 32 bits y no se toca el `JNIEnv`, que es lo único que hace falta para que la función sea invocable.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué toda función JNI recibe `JNIEnv *` como primer argumento?</summary>

Porque la función necesita acceder a la API de JNI y al estado del hilo: el entorno es el objeto que da ambas cosas.

</details>
## Paso 4 — La función en AArch64

```bash
aarch64-linux-gnu-objdump -d build/lib/arm64-v8a/libsuma.so | sed -n '/<Java_calc_Suma_mezcla>:/,/ret/p' | sed -n '5,14p'
```

**Antes de ejecutarlo.** `acc * 13 + ch & 0xff`. ¿Cómo se multiplica por 13 sin `mul`?

**Qué deberías ver.**

```text
 2d0:	b9400fe1 	ldr	w1, [sp, #12]
 2d4:	2a0103e0 	mov	w0, w1
 2d8:	531f7800 	lsl	w0, w0, #1
 2dc:	0b010000 	add	w0, w0, w1
 2e0:	531e7400 	lsl	w0, w0, #2
 2e4:	0b010001 	add	w1, w0, w1
 2e8:	b9400be0 	ldr	w0, [sp, #8]
 2ec:	0b000020 	add	w0, w1, w0
 2f0:	12001c00 	and	w0, w0, #0xff
```

`lsl #1` da `2x`; `add` con `x` da `3x`; `lsl #2` da `12x`; `add` con `x` da `13x`. Luego suma el carácter y `and w0, w0, #0xff` aplica la máscara de 8 bits. Es la misma técnica que el `shl`/`sub` de 02 y 07, con dos desplazamientos y dos sumas.

Los primeros cuatro `str` del prólogo guardan `x0` y `x1` (`JNIEnv*` y `jclass`) y `w2`, `w3` (los dos enteros de Java). Por eso la multiplicación empieza en `w1` cargado desde `[sp, #12]`, que es `acc`.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos instrucciones producen `12x` y cómo se llega a `13x`?</summary>

<code>lsl w0, w0, #2</code> sobre <code>3x</code> da <code>12x</code>; <code>add w1, w0, w1</code> le suma <code>x</code> y da <code>13x</code>.

</details>
## Paso 5 — Verificar fuera del móvil

```bash
gcc -O0 -Wall suma.so.c probar_mezcla.c -o /workspace/tmp/probar_mezcla
/workspace/tmp/probar_mezcla
```

**Antes de ejecutarlo.** El `.so` es AArch64 y no se puede cargar en este host x86-64. Pero el mismo fuente sí. ¿Qué comprueba el arnés?

**Qué deberías ver.**

```text
i=0 c=p acc=0x70
i=1 c=y acc=0x29
i=2 c=r acc=0x87
i=3 c=e acc=0x40
i=4 c=v acc=0xb6
i=5 c=! acc=0x5f
clave=pyrev!
```

El arnés `probar_mezcla.c` declara la función con la misma firma, calcula el carácter que hace falta en cada paso y llama a `Java_calc_Suma_mezcla` para actualizar el acumulador. Los seis resultados coinciden con la tabla `OBJ` del DEX, y la clave reconstruida es `pyrev!`, la misma que en 08.1/03.

Esa es la verificación posible en este contenedor: la lógica del `.so` se prueba en el host con el mismo código C, y la del DEX se leyó con `dexdump`. El APK completo solo se podría ejecutar de verdad en un dispositivo o en un emulador Android.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué la prueba en el host es válida como verificación de la fórmula?</summary>

Porque es el mismo fuente C que se compiló en el &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.so&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;; el AArch64 del &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.so&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; es la traducción de esa misma lógica.

</details>
## Paso 6 — Lo que falta en un `.so` real

```bash
nm -D build/lib/arm64-v8a/libsuma.so
```

**Antes de ejecutarlo.** Este `.so` no importa nada de libc. ¿Qué importaría uno real?

**Qué deberías ver.**

```text
0000000000000000 T Java_calc_Suma_mezcla
0000000000000000 T Java_calc_Suma_sumaNativo
```

Solo dos símbolos definidos y ningún `U` (importado). Un `.so` de Android real importa `__android_log_print`, `memcpy`, `malloc` y, sobre todo, las funciones de `liblog`/`libc` de Bionic, y suele estar compilado con el NDK con `-target aarch64-linux-android`. Si en un APK real se ve un `.so` que exporta `Java_*` y también símbolos `U` de libc, es una biblioteca normal.

Y para pasar una `String` de Java a C se necesitan las funciones de `JNIEnv`: `GetStringUTFChars`, `ReleaseStringUTFChars`, `GetStringLength`. Esa tabla es lo que permite convertir un `jstring` en un `const char *`. Por eso una app que hace la comprobación en nativo casi siempre tiene una función `Java_..._comprueba(JNIEnv*, jclass, jstring)` que llama a `GetStringUTFChars` y luego a un `validar(const char *)` en C.

En este laboratorio los enteros evitan esa capa: el smali pasa los caracteres ya convertidos con `charAt` y el `.so` solo hace la aritmética. Un `.so` real tendría además un `lib/` con las dos ABIs y la tabla de `JNIEnv` en uso; leer el símbolo y el considerado es el primer paso, y la llamada a `GetStringUTFChars` es el punto donde se puede poner un breakpoint en un dispositivo con `frida`.

Un `.so` así suele estar además dividido por ABI: `lib/arm64-v8a`, `lib/armeabi-v7a`, `lib/x86_64`. Analizar uno no es analizar los otros: cada uno tiene su propio código y sus propios símbolos, aunque salgan del mismo fuente.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué función de `JNIEnv` convierte un `jstring` en una cadena C?</summary>

<code>GetStringUTFChars</code>.

</details>
## Lo que acabas de aprender

El puente JNI tiene tres piezas: la declaración `native` en el DEX, el símbolo `Java_...` en el `.so` y los dos argumentos ocultos (`JNIEnv*`, `jclass`/`jobject`). Leer una función nativa es leer ARM64 como en las páginas de 03; verificar su lógica sin dispositivo es posible compilando el mismo fuente para el host.

Con eso, un APK que reparte la lógica entre Java y C se puede seguir en las dos mitades. Y cuando el `.so` usa `JNIEnv` para convertir cadenas, el nombre del símbolo y las llamadas a `GetStringUTFChars` dicen dónde está el límite entre los dos mundos.

## Ejercicios

1. Añade a `suma.so.c` una función `Java_calc_Suma_restaNativo` y comprueba que `nm -D` la muestra.
2. Cambia el 13 por 7 en `suma.so.c`, recompila y observa cómo cambia el AArch64.
3. Escribe el nombre JNI de un método `valida` de la clase `com.ejemplo.Candado` con firma `(Ljava/lang/String;)Z`.

## Para profundizar

- [Un reto propio en APK](03-reto-propio.md) y [DEX y smali](02-dex-y-smali.md).
- [Android en 03/07](../03-arm-aarch64/07-android.md).
- Documentación de JNI (Android Developers) y `jni.h` de OpenJDK.

## Fuentes

- Salidas capturadas con GCC 14.2.0 (aarch64 y x86-64), binutils y apktool sobre `labs/android/`.
