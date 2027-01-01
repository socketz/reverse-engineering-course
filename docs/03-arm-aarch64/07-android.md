# Android: un APK por dentro, del manifest al `.so`

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 03/01, 01/05, 01/06

```text
$ unzip -l build/app.apk
     1636  AndroidManifest.xml
      556  resources.arsc
      564  classes.dex
    67216  lib/arm64-v8a/libsuma.so
```

Cuatro cosas en un ZIP. Un APK no es un formato exótico: es un archivo comprimido con un manifest binario, recursos compilados, código Dalvik en `classes.dex` y, si hay código nativo, bibliotecas ELF en `lib/<abi>/`. Esta página construye un APK mínimo, lo descompila con `apktool`, lee el `dex` con `dexdump` y desensambla el `.so` ARM64 que lleva dentro.

## Qué vas a saber hacer

- Describir la estructura de un APK y distinguir sus cuatro partes.
- Decodificar `AndroidManifest.xml` y el `smali` con `apktool`.
- Leer un método en `classes.dex` con `dexdump`.
- Reconocer una biblioteca nativa `arm64-v8a` y sus símbolos JNI.
- Saber qué herramientas hay para cada capa y cuáles faltan.

## El artefacto

El laboratorio está en `labs/android/`: un `AndroidManifest.xml`, un `smali/calc/Suma.smali`, un `res/values/strings.xml` y `suma.so.c`. El script `build.sh` produce `build/app.apk`.

```bash
cd labs/android
bash build.sh
```

Salida:

```text
APK: build/app.apk
Archive:  build/app.apk
  Length      Date    Time    Name
---------  ---------- -----   ----
     1636  1980-01-01 00:00   AndroidManifest.xml
      556  1980-01-01 00:00   resources.arsc
      564  2027-01-01 16:50   classes.dex
        0  2027-01-01 16:50   lib/
        0  2027-01-01 16:50   lib/arm64-v8a/
    67216  2027-01-01 16:50   lib/arm64-v8a/libsuma.so
---------                     -------
    69972                     6 files
```

El APK es sintético: se ensambla con `smali` y se empaqueta con `aapt2`, no está firmado y no se instala en un móvil. Sirve para ver la estructura, que es el objetivo. El `.so` se compila con `-nostdlib`, así que es un ELF AArch64 sin dependencias de libc, muy parecido a lo que se ve dentro de un APK real.

## Paso 1 — Anatomía del APK

```bash
unzip -l build/app.apk
```

**Antes de ejecutarlo.** Un APK se describe como «un ZIP». ¿Qué ficheros esperas ver dentro?

**Qué deberías ver.**

```text
     1636  1980-01-01 00:00   AndroidManifest.xml
      556  1980-01-01 00:00   resources.arsc
      564  2027-01-01 16:50   classes.dex
      67216  2027-01-01 16:50   lib/arm64-v8a/libsuma.so
```

Cuatro piezas. `AndroidManifest.xml` es binario (no XML de texto), `resources.arsc` es la tabla de recursos compilada, `classes.dex` es el código Java traducido a Dalvik y `lib/arm64-v8a/libsuma.so` es código nativo ELF. La carpeta `lib` puede tener varias ABI: `armeabi-v7a` (ARM32), `arm64-v8a`, `x86_64`.

Ese ZIP no está firmado: un APK que se instala lleva una firma `META-INF/*.RSA` o un bloque de firma APK Signature Scheme v2 en el propio fichero. Los binarios sin firmar se pueden analizar igual, pero no ejecutar en un dispositivo.

<details class="checkpoint">
<summary>Checkpoint: ¿En qué se diferencia el manifest de un APK de un XML normal?</summary>

Está compilado en formato binario (AXML) y &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;apktool&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; lo reconstruye como XML; el ZIP no guarda texto.

</details>

## Paso 2 — `apktool`: manifest y smali

```bash
apktool d -f -o build/out build/app.apk
sed -n '1,12p' build/out/AndroidManifest.xml
```

**Antes de ejecutarlo.** ¿Qué hace `apktool` con un manifest binario?

**Qué deberías ver.**

```text
<?xml version="1.0" encoding="utf-8" standalone="no"?><manifest xmlns:android="http://schemas.android.com/apk/res/android" android:compileSdkVersion="33" android:compileSdkVersionCodename="13.0.0" package="com.example.suma" platformBuildVersionCode="33" platformBuildVersionName="13.0.0">
    <application android:label="Suma">
        <activity android:name=".MainActivity">
            <intent-filter>
                <action android:name="android.intent.action.MAIN"/>
                <category android:name="android.intent.category.LAUNCHER"/>
            </intent-filter>
        </activity>
    </application>
</manifest>
```

`apktool` lee el recurso compilado y reescribe el manifest como XML legible. Ahí se ven el paquete `com.example.suma`, la actividad que se abre al arrancar y el `intent-filter` que la marca como `MAIN`/`LAUNCHER`. En un APK real se buscan además `android.permission.*`, `android:debuggable`, `android:exported` y los `intent-filter` de servicios y receptores: cada uno es una superficie de ataque.

`apktool` también desensambla `classes.dex` a smali:

```bash
cat build/out/smali/calc/Suma.smali
```

**Qué deberías ver.**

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

.method public static suma(II)I
    .locals 1
    add-int v0, p0, p1
    return v0
.end method

.method public static native sumaNativo(II)I
.end method
```

Smali es el ensamblador de Dalvik: `Lcalc/Suma;` es la clase `calc.Suma`, `p0` y `p1` son los parámetros, `v0` una variable local y `add-int` la suma de enteros. El constructor estático carga la biblioteca `libsuma.so` con `System.loadLibrary("suma")`.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué significa `Lcalc/Suma;` y por qué termina en `;`?</summary>

Es el descriptor de la clase &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;calc.Suma&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;; el &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;;&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; cierra el nombre en la sintaxis de descriptors de la JVM.

</details>

## Paso 3 — `dexdump`: el método antes del smali

```bash
dexdump -d build/classes.dex | grep -A8 "'suma'" | head -14
```

**Antes de ejecutarlo.** El `dex` es el binario; el smali es una representación. ¿Qué muestra `dexdump` que no está en el smali?

**Qué deberías ver.**

```text
      name          : 'suma'
      type          : '(II)I'
      access        : 0x0009 (PUBLIC STATIC)
      code          -
      registers     : 3
      ins           : 2
      outs          : 0
      insns size    : 3 16-bit code units
```

`dexdump` muestra los metadatos que el smali resume: el descriptor `(II)I` (dos enteros, devuelve entero), los flags, los registros usados y el tamaño del bytecode en unidades de 16 bits. Con `-d` añade el listado de instrucciones con su formato, que es lo que se usa para comprobar que un método hace lo que dice el smali.

La diferencia práctica: el smali se lee mejor; el `dexdump` es la verdad del fichero y sirve cuando el smali no está (binario sin `apktool`) o cuando hay que verificar que `apktool` no ha reescrito algo.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos registros usa `suma` y por qué no son dos si la función tiene dos parámetros?</summary>

Tres: dos parámetros (&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;p0&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;p1&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;) y una local (&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;v0&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;) para el resultado.

</details>

## Paso 4 — El `.so` nativo

```bash
readelf -h build/lib/arm64-v8a/libsuma.so | grep -E "Class|Type|Machine"
aarch64-linux-gnu-objdump -d build/lib/arm64-v8a/libsuma.so | sed -n '/<Java_calc_Suma_sumaNativo>:/,/ret/p'
```

**Antes de ejecutarlo.** La biblioteca está compilada para ARM64. ¿Qué tipo de ELF es y cómo se llama la función que exporta?

**Qué deberías ver.**

```text
  Class:                             ELF64
  Type:                              DYN (Shared object file)
  Machine:                           AArch64
```

```text
0000000000000264 <Java_calc_Suma_sumaNativo>:
 264:	d10083ff 	sub	sp, sp, #0x20
 268:	f9000fe0 	str	x0, [sp, #24]
 26c:	f9000be1 	str	x1, [sp, #16]
 270:	b9000fe2 	str	w2, [sp, #12]
 274:	b9000be3 	str	w3, [sp, #8]
 278:	b9400fe1 	ldr	w1, [sp, #12]
 27c:	b9400be0 	ldr	w0, [sp, #8]
 280:	0b000020 	add	w0, w1, w0
 284:	910083ff 	add	sp, sp, #0x20
 288:	d65f03c0 	ret
```

Es un ELF64 `DYN` para AArch64: exactamente un `.so` de ARM64 Linux en su cabecera. La función exportada es `Java_calc_Suma_sumaNativo` y recibe cuatro argumentos: `x0` es el `JNIEnv *`, `x1` el `jclass`, `w2` y `w3` los dos `int`. Los dos primeros se guardan y no se usan; la suma se hace en `w0`/`w1`, igual que en cualquier función ARM64.

El nombre no es arbitrario: es la convención JNI para una clase `calc.Suma` y un método `sumaNativo`. Si el nombre no coincide exactamente, el método `native` de Java lanza `UnsatisfiedLinkError` al llamarlo.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos argumentos recibe toda función JNI además de los parámetros de Java?</summary>

<code>JNIEnv *</code> y el <code>jclass</code>/<code>jobject</code> sobre el que se invoca.

</details>

## Paso 5 — El puente JNI

```bash
nm -D build/lib/arm64-v8a/libsuma.so | grep Java
```

**Antes de ejecutarlo.** El smali declara `sumaNativo` como `native` y carga `suma`. ¿Cómo se conectan las dos mitades?

**Qué deberías ver.**

```text
0000000000000264 T Java_calc_Suma_sumaNativo
```

El símbolo exportado con prefijo `Java_`, el paquete y la clase con guiones bajos (`calc_Suma`), y el método. La firma de la función en C es fija: `JNIEnv *`, `jobject` o `jclass` (estático o de instancia), y luego los parámetros. Si el método está sobrecargado, el nombre lleva la firma (`Java_calc_Suma_sumaNativo__II`), y si el paquete o el método tienen `_` se escapa con `_1`.

La biblioteca también puede registrar sus funciones en tiempo de ejecución con `RegisterNatives` en `JNI_OnLoad`, en cuyo caso no hay símbolos `Java_*` visibles: eso es lo que se ve en un `.so` ofuscado. Buscar `JNI_OnLoad` en `nm -D` es la primera comprobación.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué un `.so` podría no tener ningún símbolo `Java_*` y aun así llamarse desde Java?</summary>

Porque registra sus funciones en &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;JNI_OnLoad&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; con &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;RegisterNatives&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y no exporta símbolos &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;Java_*&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Paso 6 — Herramientas y límites

```bash
apktool --version
ls /usr/share/java | grep -E "smali|baksmali"
```

**Antes de ejecutarlo.** ¿Qué herramientas hay en este entorno para cada capa?

**Qué deberías ver.**

```text
2.7.0-dirty
baksmali-2.5.2.git2771eae.jar
baksmali.jar
smali-2.5.2.git2771eae.jar
smali-util-2.5.2.git2771eae.jar
smali-util.jar
smali.jar
```

`apktool` para todo el APK, `smali`/`baksmali` para el dex por separado, `dexdump` para inspeccionar sin desensamblar, `aapt2` para el manifest y los recursos, y `readelf`/`objdump` para el `.so`. Lo que no hay en este contenedor es `jadx` (el descompilador Java) ni `frida`: los assets de GitHub están bloqueados por el proxy, y las alternativas de análisis dinámico requieren un dispositivo o emulador Android que aquí no existe.

Eso no impide el laboratorio: `classes.dex` se lee en smali, que es más fiel al bytecode que cualquier descompilador, y el `.so` se analiza con las herramientas de ARM64 que ya se usaron en este módulo. Para un APK real con ofuscación de nombres, `apktool` + `baksmali` siguen siendo el punto de partida, y `jadx` se añade cuando está disponible.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué herramienta hace falta para leer un método ofuscado en Java cuando solo se tiene el APK?</summary>

Un descompilador como &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;jadx&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, o leer el smali; en este entorno no hay &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;jadx&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Lo que acabas de aprender

Un APK es un ZIP con manifest binario, recursos compilados, `classes.dex` y, si hay código nativo, `.so` por ABI. `apktool` convierte el manifest a XML y el dex a smali; `dexdump` muestra los metadatos reales; `readelf` y `objdump` tratan el `.so` como cualquier ELF AArch64. El puente entre Java y C es JNI: un método `native` en smali y un símbolo `Java_paquete_Clase_metodo` en el `.so`, o un registro dinámico con `JNI_OnLoad`.

Con eso se puede abrir un APK desconocido y decidir dónde está la lógica: en Java (smali), en C nativo (`.so`), o repartida entre los dos.

## Ejercicios

1. Añade un método `resta` en smali y otro en el `.so`, y comprueba que `dexdump` y `nm` los muestran.
2. Ejecuta `apktool d` sobre el APK y compara el manifest decodificado con el original de `labs/android`.
3. Compila el `.so` con `-O2` y mira qué cambia en `Java_calc_Suma_sumaNativo`.

## Para profundizar

- Documentación de Android Studio sobre la estructura de un APK y sobre JNI.
- `apktool` (https://apktool.org/), `baksmali`/`smali`, `dexdump` (Android SDK).
- [Arm64 en Android](06-a32-y-thumb.md) y [Carga de binarios](../04-sistemas-operativos/06-carga-de-binarios.md) para el modelo de carga.

## Fuentes

- Android Developers, «Application fundamentals» y «Java Native Interface».
- Salidas capturadas con apktool 2.7.0, smali/baksmali 2.5.2, dexdump (android-sdk-build-tools) y GCC 14.2.0 (aarch64-linux-gnu) sobre `labs/android`.
