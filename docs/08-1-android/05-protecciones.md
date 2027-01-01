# Protecciones: anti-root, anti-debug y certificate pinning

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 08.1/01, 08.1/04

```text
$ aapt2 dump xmltree --file res/xml/network_security_config.xml build/app.apk | head -8
E: network-security-config (line=2)
    E: domain-config (line=3)
        E: domain (line=4)
          A: includeSubdomains=true
            T: 'example.com'
        E: pin-set (line=5)
          A: expiration="2030-01-01" (Raw: "2030-01-01")
            E: pin (line=6)
              A: digest="SHA-256" (Raw: "SHA-256")
$ strings -n 5 build/classes.dex | grep -E "su$|frida|debuggable"
/system/xbin/su
frida-server
ro.debuggable
```

Un APK puede llevar protecciones en tres sitios: en el manifiesto (qué se declara), en los recursos (pinning, configuración de red) y en el código (comprobaciones de root, depurador o emulador). Esta página las añade al APK del laboratorio y muestra cómo se leen; lo que no se puede ejecutar en un dispositivo se queda como indicador estático, no como prueba.

## Qué vas a saber hacer

- Leer el atributo `networkSecurityConfig` del manifiesto.
- Decodificar un `pin-set` y explicar qué fija.
- Buscar indicadores de anti-root y anti-debug en el DEX.
- Leer una comprobación de entorno en smali.
- Distinguir lo que se verifica estáticamente de lo que necesita un dispositivo.

## El artefacto

`labs/android/` tiene ahora `res/xml/network_security_config.xml`, el manifiesto lo referencia y `Suma.smali` incluye un método `compruebaEntorno()` con cadenas de indicadores.

```bash
cd labs/android
bash build.sh
apktool d -f -o build/out build/app.apk
```

Salida (resumen):

```text
...
I: Copying assets and libs...
```

## Paso 1 — El manifiesto declara la configuración de red

```bash
grep -n "networkSecurityConfig" build/out/AndroidManifest.xml
```

**Antes de ejecutarlo.** El atributo `android:networkSecurityConfig` apunta a un recurso. ¿A cuál?

**Qué deberías ver.**

```text
2:    <application android:label="Suma" android:networkSecurityConfig="@xml/network_security_config">
```

El atributo está en `<application>` y referencia `@xml/network_security_config`, que es `res/xml/network_security_config.xml`. Ese fichero es el que decide qué conexiones permite la app y qué certificados acepta.

En un APK real, si este atributo no está, se aplica la configuración por defecto de Android; si está, conviene abrirlo: es donde se ve si la app acepta certificados de usuario (lo que permite interceptar con un proxy) o si los rechaza.

<details class="checkpoint">
<summary>Checkpoint: ¿En qué elemento del manifiesto está el atributo y a qué recurso apunta?</summary>

En &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;&amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;application&amp;amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, apunta a &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;@xml/network_security_config&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>
## Paso 2 — El `pin-set`

```bash
cat build/out/res/xml/network_security_config.xml
```

**Antes de ejecutarlo.** El fichero tiene un `domain-config` con un `pin-set`. ¿Qué dominio y qué pin fija?

**Qué deberías ver.**

```text
<?xml version="1.0" encoding="utf-8"?>
<network-security-config>
    <domain-config>
        <domain includeSubdomains="true">example.com</domain>
        <pin-set expiration="2030-01-01">
            <pin digest="SHA-256">47DEQpj8HBSa+/TImW+5JCeuQeRkm5NMpJWZG3hSuFU=</pin>
        </pin-set>
    </domain-config>
</network-security-config>
```

`domain-config` limita la regla a `example.com` y sus subdominios. `pin-set` fija los hashes de las claves públicas aceptadas para ese dominio, con una fecha de caducidad (`expiration`). El `pin` es un SHA-256 en base64 de la clave pública del servidor (SPKI), no del certificado: si el servidor renueva el certificado con la misma clave, el pin sigue valiendo.

Ese mecanismo es lo que impide interceptar el tráfico con un proxy aunque se instale un certificado de usuario: la app no confía en el certificado del proxy, sino en el hash de la clave del servidor. Para analizar el tráfico de una app con pinning hay que quitar la comprobación (parchear el código o el recurso) o usar un instrumento que la desactive, siempre en un dispositivo propio y con una app propia o autorizada.

La fecha `expiration` no es decorativa: si el pin caduca y el servidor cambia de clave, la app deja de conectar. Por eso los equipos ponen dos o tres pines (clave actual y de reserva) y una fecha lejana. En el análisis, un `pin-set` con un solo pin y fecha corta es una pista de configuración descuidada.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué hashea el pin: el certificado o la clave pública?</summary>

La clave pública (SPKI), no el certificado.

</details>
## Paso 3 — Los indicadores en el DEX

```bash
strings -n 5 build/classes.dex | grep -E "su$|frida|debuggable"
```

**Antes de ejecutarlo.** Las comprobaciones de root y de depurador suelen llevar cadenas con rutas y nombres. ¿Aparecen en el DEX?

**Qué deberías ver.**

```text
/system/xbin/su
frida-server
ro.debuggable
```

Tres cadenas que son indicadores típicos: la ruta de `su`, el nombre del servidor de Frida y una propiedad del sistema que dice si el build es depurable. En un APK real se buscan además `magisk`, `busybox`, `xposed`, `test-keys`, `adb`, `ptrace` y nombres de paquetes de superusuario.

Que aparezcan esas cadenas no prueba en absoluto que la app haga la comprobación: hay que leer el código que las usa. Pero es el primer filtro: si no están, probablemente no hay anti-root; si están, se busca el método que las referencia.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué tres indicadores aparecen en el DEX y qué tipo de comprobación sugiere cada uno?</summary>

La ruta de &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;su&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; (root), el nombre de Frida (instrumentación) y una propiedad de depuración.

</details>
## Paso 4 — La comprobación en smali

```bash
sed -n '/compruebaEntorno/,/end method/p' build/out/smali/calc/Suma.smali
```

**Antes de ejecutarlo.** El método carga las tres cadenas. ¿Qué hace con ellas?

**Qué deberías ver.**

```text
.method public static compruebaEntorno()Z
    .locals 3

    const-string v0, "/system/xbin/su"

    const-string v1, "frida-server"

    const-string v2, "ro.debuggable"

    const/4 v0, 0x0

    return v0
.end method
```

Carga las tres cadenas en `v0`, `v1` y `v2` y devuelve `0` (falso). Es una comprobación de demostración: no lee el sistema de ficheros ni las propiedades, solo deja los indicadores en el DEX para que se puedan encontrar con `strings`. En una app real, cada cadena iría seguida de una llamada a `File.exists`, `System.getProperty` o `Runtime.exec`, y el resultado decidiría si la app sigue o se cierra.

Ese patrón —cargar una cadena y llamar a algo— es lo que se busca con `grep` en smali: `const-string` seguido de `invoke-virtual` hacia `File.exists` o `Runtime.exec`. Y la respuesta a «¿qué hace si detecta root?» está en el `if` que sigue.

Ese método es también un recordatorio de que `strings` no basta: las cadenas aparecen aunque la comprobación no exista. El paso siguiente siempre es leer quién las referencia, con `grep` en smali o con `axt` en el DEX si se tiene una herramienta que lo soporte.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué devuelve `compruebaEntorno()` y por qué no es una comprobación real?</summary>

Devuelve &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;; no lee el sistema ni ejecuta nada, solo carga las cadenas.

</details>
## Paso 5 — Lo que dice el manifiesto sobre depuración

```bash
aapt2 dump badging build/app.apk | grep -cE "debuggable|allowBackup"
aapt2 dump badging build/app.apk | head -3
```

**Antes de ejecutarlo.** `android:debuggable` y `android:allowBackup` son atributos del manifiesto. ¿Están declarados?

**Qué deberías ver.**

```text
0
package: name='com.example.suma' versionCode='' versionName='' platformBuildVersionName='13.0.0' platformBuildVersionCode='33' compileSdkVersion='33' compileSdkVersionCodename='13.0.0'
sdkVersion:'24'
targetSdkVersion:'33'
```

Cero apariciones: el manifiesto no declara ninguno de los dos. Eso no significa que la app sea segura: significa que no los pide explícitamente. `debuggable` por defecto es falso en release y `allowBackup` depende de la versión; en un APK real conviene mirar el valor efectivo con `aapt2 dump xmltree` y no fiarse de la ausencia.

En un APK de pruebas, `android:debuggable="true"` es una señal clara de que se puede adjuntar un depurador sin repackaging. Y `allowBackup="true"` permite sacar datos de la app con `adb backup` en versiones antiguas.

Un APK que no declara `networkSecurityConfig` usa la configuración por defecto, que en Android moderno rechaza certificados de usuario.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué significa que `debuggable` no aparezca en el manifiesto?</summary>

Que no se pide explícitamente; el valor efectivo depende de la versión y del build.

</details>
## Paso 6 — Lo que no se puede verificar aquí

```bash
ls build/lib/arm64-v8a/
python3 -c "print('sin dispositivo ni frida: las comprobaciones dinamicas no se ejecutan aqui')"
```

**Antes de ejecutarlo.** ¿Qué parte de estas protecciones se puede comprobar en este contenedor?

**Qué deberías ver.**

```text
libsuma.so
sin dispositivo ni frida: las comprobaciones dinamicas no se ejecutan aqui
```

Lo verificable aquí es estático: el manifiesto, el recurso de pinning, las cadenas del DEX y el smali. Lo que necesita un dispositivo o un emulador —comprobar si la app detecta root de verdad, si se puede adjuntar Frida, si el pinning bloquea un proxy— no se puede ejecutar en este contenedor. Y Frida no está instalado (PyPI bloqueado), así que la instrumentación queda como práctica para un dispositivo propio.

La lista de indicadores que se busca en un APK real es: `su`, `magisk`, `busybox`, `xposed`, `frida`, `test-keys`, `ro.debuggable`, `ro.secure`, `ptrace`, `android:debuggable`, `network_security_config` con o sin `certificates src="user"`, y comprobaciones de firma (`PackageManager.getPackageInfo` con `GET_SIGNATURES`). Cada uno se busca con `strings`, `grep` en smali o `aapt2`, y cada uno se confirma leyendo el código que lo usa.

Esa división es la misma que en las páginas de 04 sobre `/proc` y `ptrace`: hay cosas que se ven desde el propio fichero y otras que solo se ven ejecutando el proceso. Un informe honesto dice cuál de las dos se ha hecho.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué se puede verificar estáticamente y qué necesita un dispositivo?</summary>

Estático: manifiesto, recursos, cadenas y smali. Dinámico: detección de root, Frida, pinning en ejecución.

</details>
## Lo que acabas de aprender

Las protecciones de una app están repartidas: el manifiesto declara la configuración de red y la depuración, el recurso de pinning fija qué claves se aceptan, y el código contiene las comprobaciones de entorno con sus indicadores. `aapt2`, `apktool` y `strings` las encuentran; leer el código que las usa dice qué hacen.

Lo que no se puede hacer sin un dispositivo o emulador es comprobar el comportamiento dinámico: si la app detecta root, si Frida se adjunta, si el pinning corta el proxy. Eso se practica en un móvil propio o un emulador, y con una app propia o autorizada.

## Ejercicios

1. Añade al `pin-set` un segundo `pin` y comprueba que `aapt2 dump xmltree` lo muestra.
2. Cambia `compruebaEntorno` para que devuelva `1` si encuentra `su` en una ruta y compruébalo con `dexdump`.
3. Busca en `build/out/smali` todas las apariciones de `const-string` y anota las que son rutas o propiedades.

## Para profundizar

- [Del DEX al `.so`](04-nativo-jni.md) y [Un reto propio en APK](03-reto-propio.md).
- Documentación de Android sobre Network Security Configuration.
- OWASP MASTG para la lista de controles de seguridad móvil.

## Fuentes

- Salidas capturadas con apktool 2.7.0, aapt2 y dexdump sobre `labs/android/build/app.apk`.
