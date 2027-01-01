# DEX y smali: leer bytecode de Android

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 08.1/01, 05/04

```text
.method public static acumula(I)I
    .registers 3
    const/4 v0, 0x0
    const/4 v1, 0x0
    :goto_0
    if-ge v1, p0, :cond_0
    add-int v0, v0, v1
    add-int/lit8 v1, v1, 0x1
    goto :goto_0
    :cond_0
    return v0
.end method
```

Dalvik es una máquina de **registros**, no de pila. Un bucle que en Java se escribe en tres líneas ocupa aquí un `if-ge`, un `add-int`, un incremento y un `goto`, y los parámetros llegan en registros `p0`, `p1` en vez de en la pila. Esta página lee smali con detalle sobre el APK de `labs/android/`, que se amplía con dos métodos nuevos: un bucle y una llamada a la función nativa.

## Qué vas a saber hacer

- Leer la estructura de una clase smali.
- Distinguir registros `v` de parámetros `p` y calcular su número.
- Seguir un bucle con etiquetas y saltos.
- Leer `invoke-static`, `move-result` y `if-eq`.
- Comparar `apktool` con `baksmali` y `dexdump`.

## El artefacto

`labs/android/smali/calc/Suma.smali` tiene ahora cinco métodos: `<clinit>`, `main`, `suma`, `sumaNativo` (nativo) y dos nuevos, `acumula` y `prueba`.

```bash
cd labs/android
bash build.sh
apktool d -f -o build/out build/app.apk
sed -n '1,30p' build/out/smali/calc/Suma.smali
```

Salida (fragmento):

```text
.class public Lcalc/Suma;
.super Ljava/lang/Object;
.source "Suma.java"

.method static constructor <clinit>()V
    .locals 1
    const-string v0, "suma"
    invoke-static {v0}, Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V
    return-void
.end method
```

## Paso 1 — La estructura de una clase

```bash
sed -n '1,12p' build/out/smali/calc/Suma.smali
```

**Antes de ejecutarlo.** Una clase smali empieza por tres directivas. ¿Cuáles son?

**Qué deberías ver.**

```text
.class public Lcalc/Suma;
.super Ljava/lang/Object;
.source "Suma.java"

# direct methods
.method static constructor <clinit>()V
    .locals 1

    const-string v0, "suma"

    invoke-static {v0}, Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V

    return-void
.end method
```

`.class` da nombre y visibilidad; `.super` la clase base; `.source` el fichero Java original. El descriptor `Lcalc/Suma;` es el mismo de la JVM: `L` de clase, ruta con `/` y `;` al final. Los métodos van entre `.method` y `.end method`, y el constructor estático `<clinit>` es el que carga la biblioteca nativa con `System.loadLibrary("suma")`.

Ese `<clinit>` es lo primero que se ejecuta al tocar la clase: si hay que parar antes de que se cargue el `.so`, es el sitio.

Ese `.source` es una comodidad del compilador: no cambia el bytecode, pero da el nombre del fichero original. En un APK ofuscado suele ser un nombre como `a.java` o directamente desaparece; en uno sin ofuscar, da una pista del proyecto.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué directiva indica el fichero Java del que salió la clase?</summary>

<code>.source</code>.

</details>

## Paso 2 — Registros `v` y parámetros `p`

```bash
sed -n '/acumula/,/end method/p' build/out/smali/calc/Suma.smali
```

**Antes de ejecutarlo.** `acumula(int n)` tiene un parámetro y dos variables locales. ¿Cómo se llaman en smali?

**Qué deberías ver.**

```text
.method public static acumula(I)I
    .locals 2

    const/4 v0, 0x0

    const/4 v1, 0x0

    :goto_0
    if-ge v1, p0, :cond_0

    add-int v0, v0, v1

    add-int/lit8 v1, v1, 0x1

    goto :goto_0

    :cond_0
    return v0
.end method
```

`.locals 2` declara dos registros locales (`v0`, `v1`); el parámetro es `p0`. La cuenta es: si el método no es estático, `p0` es `this`; si es estático, `p0` es el primer argumento. Los `p` son los últimos registros del marco: con `.locals 2` y un parámetro, `p0` es `v2` en la numeración absoluta.

El bucle: `const/4 v0, 0x0` y `const/4 v1, 0x0` ponen a cero el acumulador y el índice; `if-ge v1, p0, :cond_0` sale si `v1 >= n`; `add-int v0, v0, v1` suma; `add-int/lit8 v1, v1, 0x1` incrementa; `goto :goto_0` vuelve. Al salir, `return v0` devuelve la suma.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué registro es <code>p0</code> en un método estático con <code>.locals 2</code>?</summary>

<code>v2</code>: con dos locales y un parámetro, <code>p0</code> es el tercer registro.

</details>

## Paso 3 — El mismo bucle en `dexdump`

```bash
dexdump -d build/classes.dex | sed -n '/acumula/,/return v0/p' | head -16
```

**Antes de ejecutarlo.** `dexdump` muestra el bytecode con offsets y unidades de 16 bits. ¿Qué añade al smali?

**Qué deberías ver.**

```text
      registers     : 3
      ins           : 1
      insns size    : 10 16-bit code units
000278: 1200                                   |0000: const/4 v0, #int 0 // #0
00027a: 1201                                   |0001: const/4 v1, #int 0 // #0
00027c: 3521 0700                              |0002: if-ge v1, v2, 0009 // +0007
000280: 9000 0001                              |0004: add-int v0, v0, v1
000284: d801 0101                              |0006: add-int/lit8 v1, v1, #int 1 // #01
000288: 28fa                                   |0008: goto 0002 // -0006
00028a: 0f00                                   |0009: return v0
```

`registers: 3` (v0, v1 y v2, que es `p0`), `ins: 1` (un parámetro) y diez unidades de 16 bits. Cada instrucción lleva su offset en unidades (`0000`, `0001`, `0002`…), y el salto se muestra como destino absoluto (`0009`) y relativo (`+0007`). El `if-ge` compara `v1` con `v2`, que es `p0`: la traducción de `p0` a su registro absoluto es lo que hace `dexdump`.

Ese listado es el que se usa cuando hay que verificar que un smali corresponde al DEX, o cuando el smali no está disponible.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántas unidades de 16 bits ocupa <code>acumula</code> y cuántos registros usa?</summary>

Diez unidades de 16 bits y tres registros.

</details>

## Paso 4 — Llamadas: `invoke-static` y `move-result`

```bash
sed -n '/prueba/,/end method/p' build/out/smali/calc/Suma.smali
dexdump -d build/classes.dex | sed -n '/prueba/,/return v2/p' | head -14
```

**Antes de ejecutarlo.** `prueba(a, b)` llama a `sumaNativo` y a `suma` y compara los resultados. ¿Cómo se recoge el valor devuelto?

**Qué deberías ver.**

```text
.method public static prueba(II)I
    .locals 2

    invoke-static {p0, p1}, Lcalc/Suma;->sumaNativo(II)I

    move-result v0

    invoke-static {p0, p1}, Lcalc/Suma;->suma(II)I

    move-result v1

    if-eq v0, v1, :cond_0

    const/4 v2, 0x1

    return v2

    :cond_0
    const/4 v2, 0x0

    return v2
.end method
```

```text
0002b0: 7120 0500 3200  |0000: invoke-static {v2, v3}, Lcalc/Suma;.sumaNativo:(II)I
0002b6: 0a00            |0003: move-result v0
0002b8: 7120 0400 3200  |0004: invoke-static {v2, v3}, Lcalc/Suma;.suma:(II)I
0002be: 0a01            |0007: move-result v1
0002c0: 3210 0400       |0008: if-eq v0, v1, 000c // +0004
```

`invoke-static {p0, p1}, ...` llama al método con los dos argumentos; el resultado no vuelve en un registro fijo, sino que hay que recogerlo con `move-result` inmediatamente después. Por eso `move-result v0` va justo detrás de la primera llamada y `move-result v1` detrás de la segunda.

`if-eq v0, v1, :cond_0` salta si son iguales; si no, `const/4 v2, 0x1` y `return v2` devuelven 1. Es el mismo patrón de comparación de 07/01, con la diferencia de que aquí la llamada a `sumaNativo` va al `.so` y la llamada a `suma` se queda en el DEX.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué instrucción recoge el valor devuelto por <code>invoke-static</code>?</summary>

<code>move-result</code>.

</details>

## Paso 5 — `apktool` frente a `baksmali`

```bash
java -jar /usr/share/java/baksmali.jar disassemble build/classes.dex -o /tmp/bk
sed -n '/acumula/,/end method/p' /tmp/bk/calc/Suma.smali | head -12
```

**Antes de ejecutarlo.** `apktool` usa baksmali por dentro. ¿Sale el mismo smali?

**Qué deberías ver.**

```text
.method public static acumula(I)I
    .registers 3

    const/4 v0, 0x0

    const/4 v1, 0x0

    :goto_2
    if-ge v1, p0, :cond_9
```

El código es el mismo; cambian los nombres de las etiquetas (`:goto_2` frente a `:goto_0`) y el directivo `.registers 3` frente a `.locals 2`. Los dos son equivalentes: `.registers` cuenta todos los registros (locales y parámetros) y `.locals` solo los locales. `apktool` normaliza a `.locals`; `baksmali` deja `.registers`.

Para leer da igual; para reconstruir con `apktool b` conviene usar la salida de `apktool`, porque es la que espera su parser.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué diferencia hay entre <code>.registers</code> y <code>.locals</code>?</summary>

<code>.registers</code> cuenta todos los registros del marco; <code>.locals</code> solo los locales (los parámetros van aparte).

</details>

## Paso 6 — De smali a la lógica

```bash
grep -n "invoke-static\|if-eq\|if-ge" build/out/smali/calc/Suma.smali
```

**Antes de ejecutarlo.** Con lo leído, ¿qué métodos llaman a algo y cuáles solo calculan?

**Qué deberías ver.**

```text
12:    invoke-static {v0}, Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V
25:    if-ge v1, p0, :cond_0
46:    invoke-static {p0, p1}, Lcalc/Suma;->sumaNativo(II)I
50:    invoke-static {p0, p1}, Lcalc/Suma;->suma(II)I
54:    if-eq v0, v1, :cond_0
```

`<clinit>` llama a `System.loadLibrary`; `acumula` solo tiene un bucle; `prueba` llama a `sumaNativo` (nativo) y a `suma` (DEX) y compara. Con esos cuatro `grep` se ve el mapa de la clase: qué depende del `.so` y qué está en Java.

En una app real ese mapa es el primer entregable: una lista de métodos `native`, de llamadas a `loadLibrary` y de comparaciones. Los métodos que llaman a un `native` son los candidatos a tener la lógica en el `.so`; los que no, se leen en smali.

Ese mapa se hace con un `grep` y se anota en la ficha del reto: qué métodos son `native`, qué bibliotecas carga la app y qué comparaciones hay. Es el equivalente a la tabla de reconstrucción de 06/06, pero en Android.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué método de la clase depende del código nativo y cuál no?</summary>

<code>prueba</code> depende de <code>sumaNativo</code> (nativo); <code>acumula</code> y <code>suma</code> son DEX puro.

</details>

## Lo que acabas de aprender

El smali es un ensamblador de registros: `.locals` o `.registers` declaran el marco, `p0`–`pN` son los parámetros, `v0`–`vN` las locales, las etiquetas marcan destinos de salto y `invoke-*` llama con `move-result` para recoger el valor. `dexdump -d` muestra el mismo código con offsets y unidades de 16 bits; `baksmali` y `apktool` dan el mismo smali con etiquetas distintas.

Con eso se lee cualquier método de un APK: el bucle, la comparación, la llamada nativa. Y se decide si la lógica está en el DEX o en el `.so` antes de perder tiempo en la capa equivocada.

## Ejercicios

1. Añade a `acumula` un `if-le` que devuelva 0 si el parámetro es negativo y compruébalo con `dexdump`.
2. Cambia `prueba` para que devuelva la diferencia entre `sumaNativo` y `suma` en vez de 1 o 0.
3. Desensambla con `baksmali` y compara los nombres de etiquetas con los de `apktool`.

## Para profundizar

- [Anatomía de un APK](01-anatomia-apk.md) y [Android en 03/07](../03-arm-aarch64/07-android.md).
- Documentación de Dalvik bytecode (Android Open Source Project).
- `dexdump(1)`, `baksmali` y `apktool`.

## Fuentes

- Salidas capturadas con apktool 2.7.0, baksmali 2.5.2 y dexdump sobre `labs/android/build/app.apk`.
