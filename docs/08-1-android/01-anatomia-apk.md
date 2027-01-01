# Anatomía de un APK: manifiesto, DEX, recursos y nativo

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 03/07, 05/04, 06/01

```text
$ unzip -l build/app.apk
     1636  AndroidManifest.xml
      556  resources.arsc
      564  classes.dex
    67216  lib/arm64-v8a/libsuma.so
$ aapt2 dump badging build/app.apk | head -2
package: name='com.example.suma' ... compileSdkVersion='33'
sdkVersion:'24'
```

Un APK es un ZIP con cuatro capas: un manifiesto compilado, una tabla de recursos, uno o más `classes.dex` y, si hay código nativo, bibliotecas ELF por ABI. Esta página abre el APK de `labs/android/` —el mismo que se construyó en 03/07— con `unzip`, `aapt2`, `apktool` y `dexdump`, y termina en el `.so` para mostrar por qué la lógica importante casi nunca está en el manifiesto.

## Qué vas a saber hacer

- Listar y clasificar las entradas de un APK.
- Leer el manifiesto binario con `aapt2 dump`.
- Decodificar el APK con `apktool` y reconocer cada carpeta.
- Leer las clases del DEX con `dexdump`.
- Decidir si la lógica está en Java, en nativo o en ambos.

## El artefacto

El APK se construye con `labs/android/build.sh`, que ya se usó en 03/07: ensambla el `smali`, compila los recursos con `aapt2`, añade el `.so` y empaqueta.

```bash
cd labs/android
bash build.sh
```

Salida (resumida):

```text
APK: build/app.apk
Archive:  build/app.apk
  Length      Date    Time    Name
---------  ---------- -----   ----
     1636  ...   AndroidManifest.xml
      556  ...   resources.arsc
      564  ...   classes.dex
    67216  ...   lib/arm64-v8a/libsuma.so
```

## Paso 1 — Qué hay dentro

```bash
unzip -l build/app.apk
```

**Antes de ejecutarlo.** Un APK es un ZIP. ¿Qué tipos de fichero esperas ver?

**Qué deberías ver.**

```text
     1636  1980-01-01 00:00   AndroidManifest.xml
      556  1980-01-01 00:00   resources.arsc
      564  2027-01-01 16:50   classes.dex
        0  2027-01-01 16:50   lib/
        0  2027-01-01 16:50   lib/arm64-v8a/
    67216  2027-01-01 16:50   lib/arm64-v8a/libsuma.so
```

Cuatro piezas. `AndroidManifest.xml` está en formato binario (AXML), no es XML de texto. `resources.arsc` es la tabla de recursos compilada. `classes.dex` es el bytecode de Dalvik. Y `lib/arm64-v8a/libsuma.so` es una biblioteca ELF AArch64.

La carpeta `lib/` es la que decide el siguiente paso: si hay un `.so` grande, la lógica probablemente esté ahí; si solo hay DEX, la app es Java en su totalidad. Y la ABI importa mucho: `arm64-v8a` es el móvil de 64 bits actual, `armeabi-v7a` el de 32 y `x86_64` el emulador.

En un APK real esa lista es mucho más larga: `classes2.dex`, `classes3.dex`, `res/` con recursos, `assets/` con modelos o bases de datos, `META-INF/` con la firma. El orden en que se miran es siempre el mismo: primero el manifiesto, después el DEX y por último las bibliotecas nativas, porque el manifiesto dice qué hace la app y las otras dos, cómo lo hace.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `AndroidManifest.xml` no se lee con `cat`?</summary>

Porque es XML compilado (AXML) y los bytes no son texto; hay que decodificarlo con &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;aapt2&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; o &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;apktool&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>
## Paso 2 — Identidad y manifiesto con `aapt2`

```bash
sha256sum build/app.apk
aapt2 dump badging build/app.apk | head -6
```

**Antes de ejecutarlo.** `aapt2` es la herramienta oficial de recursos de Android y viene en los build-tools. ¿Qué puede decir de un APK sin descomprimirlo?

**Qué deberías ver.**

```text
4018b32312ff1e58b4f6f986...  build/app.apk
package: name='com.example.suma' versionCode='' versionName='' platformBuildVersionName='13.0.0' platformBuildVersionCode='33' compileSdkVersion='33' compileSdkVersionCodename='13.0.0'
sdkVersion:'24'
targetSdkVersion:'33'
application-label:'Suma'
application: label='Suma' icon=''
launchable-activity: name='com.example.suma.MainActivity'  label='' icon=''
```

El hash identifica el APK; `badging` da lo esencial del manifiesto en una línea por dato: el paquete (`com.example.suma`), el SDK mínimo (`24`) y el objetivo (`33`), la etiqueta (`Suma`) y la actividad que se abre al arrancar (`MainActivity`). Eso último es el punto de entrada de la app: si hay que poner un breakpoint en código Java, se empieza justo ahí.

`aapt2` no ejecuta nada y no necesita el SDK de Android completo para funcionar: forma parte de los build-tools de Debian y sirve perfectamente para un triaje rápido y sin instalar nada más en el sistema operativo.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué actividad se abre al arrancar el APK y qué SDK mínimo declara?</summary>

<code>com.example.suma.MainActivity</code>; SDK mínimo 24.

</details>
## Paso 3 — El manifiesto binario en detalle

```bash
aapt2 dump xmltree --file AndroidManifest.xml build/app.apk | head -12
```

**Antes de ejecutarlo.** El manifiesto binario guarda atributos con identificadores numéricos. ¿Qué forma tiene `xmltree`?

**Qué deberías ver.**

```text
N: android=http://schemas.android.com/apk/res/android (line=2)
  E: manifest (line=2)
    A: http://schemas.android.com/apk/res/android:compileSdkVersion(0x01010572)=33
    A: package="com.example.suma" (Raw: "com.example.suma")
      E: uses-sdk (line=0)
        A: http://schemas.android.com/apk/res/android:minSdkVersion(0x0101020c)=24
        A: http://schemas.android.com/apk/res/android:targetSdkVersion(0x01010270)=33
      E: application (line=4)
        A: http://schemas.android.com/apk/res/android:label(0x01010001)="Suma"
```

`xmltree` muestra el árbol con etiquetas (`E:`) y atributos (`A:`), y cada atributo de `android:` lleva su identificador de recurso (`0x0101020c` para `minSdkVersion`). Ese identificador es lo que hace el formato binario: en lugar de cadenas largas, números.

Para el análisis, ahí se buscan los permisos, los servicios y receptores exportados, `android:debuggable` y `android:allowBackup`. En este APK no hay ninguno de esos atributos: es un manifiesto mínimo.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué son los números entre paréntesis en los atributos del manifiesto?</summary>

Los identificadores de recurso de Android (ID del atributo en &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;android.R.attr&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;).

</details>
## Paso 4 — `apktool`: el APK desmontado

```bash
apktool d -f -o build/out build/app.apk
ls build/out
sed -n '1,10p' build/out/apktool.yml
```

**Antes de ejecutarlo.** `apktool` convierte el APK en una carpeta con el manifiesto legible y el smali. ¿Qué carpetas produce?

**Qué deberías ver.**

```text
AndroidManifest.xml
apktool.yml
lib
original
res
smali
```

```text
apkFileName: app.apk
compressionType: false
doNotCompress:
- resources.arsc
isFrameworkApk: false
packageInfo:
  forcedPackageId: '127'
  renameManifestPackage: null
sdkInfo:
  minSdkVersion: '24'
  targetSdkVersion: '33'
```

`AndroidManifest.xml` en texto, `smali/` con el bytecode en forma de ensamblador, `res/` con los recursos decodificados, `lib/` con las bibliotecas copiadas y `original/` con el manifiesto original. `apktool.yml` guarda lo que necesita para reconstruir el APK: la versión, los SDK y si los ficheros van comprimidos.

Ese es el punto de partida para leer o modificar una app: se trabaja sobre `build/out` y al final se reconstruye con `apktool b`.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué carpeta de `apktool` contiene el bytecode en forma de ensamblador?</summary>

<code>smali/</code>.

</details>
## Paso 5 — El DEX

```bash
dexdump -d build/classes.dex | grep -E "Class descriptor|name +: " | head -8
```

**Antes de ejecutarlo.** El DEX es el bytecode de Dalvik. ¿Qué clases y métodos declara este?

**Qué deberías ver.**

```text
  Class descriptor  : 'Lcalc/Suma;'
      name          : '<clinit>'
      name          : 'main'
      name          : 'suma'
      name          : 'sumaNativo'
```

Una clase, `calc.Suma`, con cuatro métodos: `<clinit>` (el constructor estático que llama a `System.loadLibrary`), `main`, `suma` y `sumaNativo`. `dexdump -d` muestra además el código de cada uno (`add-int v0, p0, p1` para `suma`), lo que es el equivalente a `javap -c` en el ABI de Android.

Aquí el DEX no esconde nada: no hay ofuscación y los nombres son los del fuente. En un APK real se encontrarían decenas de `classes*.dex`, nombres como `a.a.b` y más capas; el método de lectura es el mismo, pero se automatiza con `apktool` + `dexdump` o con un decompilador Java.

Ese `-d` es importante: sin él, `dexdump` muestra solo la estructura de las clases; con él, añade el bytecode con las instrucciones y los registros, que es lo que se lee para entender qué hace un método.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos métodos tiene la clase `calc.Suma` y cuáles son?</summary>

Cuatro: &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;&amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;clinit&amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;main&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;suma&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;sumaNativo&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>
## Paso 6 — El nativo

```bash
readelf -h build/lib/arm64-v8a/libsuma.so | grep -E "Class|Type|Machine"
nm -D build/lib/arm64-v8a/libsuma.so | grep Java
```

**Antes de ejecutarlo.** El APK trae un `.so`. ¿Es una biblioteca normal de Linux o de Android?

**Qué deberías ver.**

```text
  Class:                             ELF64
  Type:                              DYN (Shared object file)
  Machine:                           AArch64
0000000000000264 T Java_calc_Suma_sumaNativo
```

Un ELF64 `DYN` para AArch64: la misma cabecera que un `.so` de Linux. La diferencia está en la parte de abajo: la función exportada es `Java_calc_Suma_sumaNativo`, el símbolo JNI que corresponde a `sumaNativo` en `calc.Suma`. El DEX llama a esa función y la función es la que hace la suma en nativo.

Ese es el puente que se estudia en 08.1/04 y en 03/07: el `native` del smali y el `Java_*` del `.so`. Y es la razón de que el APK haya que abrirlo en dos sitios distintos: los métodos que pueden estar en Java son los que tienen código `cil managed`/bytecode en el DEX, y los que no tienen cuerpo (`native`) remiten al `.so`.

Ese símbolo es también la respuesta a «¿dónde está la lógica?»: si el método `native` existe en el DEX y el símbolo `Java_*` en el `.so`, la implementación está en el `.so`; si el símbolo no existe, la biblioteca puede estar registrando sus métodos con `JNINativeMethod` y `RegisterNatives`, y hay que buscar `JNI_OnLoad`.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué nombre espera JNI para un método `sumaNativo` de la clase `calc.Suma`?</summary>

<code>Java_calc_Suma_sumaNativo</code>.

</details>
## Lo que acabas de aprender

Un APK se abre en cuatro pasos: `unzip -l` para ver capas, `aapt2` para el manifiesto y los SDK, `apktool` para trabajarlo como proyecto legible y `dexdump`/`nm` para el DEX y el nativo. El manifiesto dice qué actividad arranca y qué permisos pide; el DEX dice qué clases hay en Java; el `.so` dice qué funciones nativas existen y a qué método JNI corresponden.

Con eso, el siguiente paso en una app desconocida es decidir qué capa leer primero y, si hay código nativo, pasar a 08.1/04 para el puente JNI. La lógica importante suele estar en el `.so` cuando existe, aunque no siempre es así: el análisis de los permisos y de las actividades también cuenta.

## Ejercicios

1. Extrae el APK con `unzip -d build/extraido build/app.apk` y compara el manifiesto con el de `apktool`.
2. Añade un segundo método `native` en `Suma.smali` y comprueba cómo cambia `dexdump`.
3. Ejecuta `unzip -v build/app.apk` y mira qué ficheros están comprimidos y cuáles no.

## Para profundizar

- [Android en la página 03/07](../03-arm-aarch64/07-android.md) para construir el APK desde cero.
- Documentación de Android sobre estructura de un APK y AXML.
- `aapt2(1)`, `apktool(1)`, `dexdump(1)`.

## Fuentes

- Salidas capturadas con apktool 2.7.0, aapt2, dexdump (android-sdk-build-tools) y binutils sobre `labs/android/build/app.apk`.
