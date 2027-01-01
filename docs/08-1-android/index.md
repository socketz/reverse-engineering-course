# 08.1 — Android y apps móviles

**Nivel:** intermedio · **Duración:** 12 h · **Prerrequisitos:** 03 (ARM), 05 (Java/CIL), 06 (herramientas)

Un APK es un ZIP con cuatro capas: manifiesto binario, bytecode, recursos y código nativo. La lógica importante casi nunca está donde parece, y ahí empieza el trabajo: pasar del DEX al `.so`, del `.so` a la función, y de la función a la comprobación que decide.

## Objetivos

1. Diseccionar un APK: manifiesto, DEX, recursos y bibliotecas nativas.
2. Leer smali y el decompilado Java, y saber cuándo el DEX no es el final.
3. Explicar el puente JNI y localizar la función nativa que decide algo.
4. Instrumentar una app **propia** con Frida sin repackaging.
5. Reconocer anti-root, anti-debug, anti-tamper y certificate pinning.

## 1. Anatomía de un APK

```
app.apk (ZIP)
├── AndroidManifest.xml     AXML binario (no es XML legible)
├── classes.dex             bytecode Dalvik (puede haber classes2.dex…)
├── resources.arsc          tabla de recursos compilada
├── lib/
│   ├── arm64-v8a/*.so      nativo 64 bits (el que interesa)
│   ├── armeabi-v7a/*.so    nativo 32 bits
│   └── x86_64/*.so         emulador
├── assets/                 datos arbitrarios (modelos, configuraciones)
└── META-INF/               firma (v1/v2/v3)
```

Primer comando, siempre:

```bash
unzip -l app.apk | head -30
```

Si hay `lib/arm64-v8a/`, la lógica pesada probablemente esté ahí. Si solo hay DEX, es una app de negocio normal.

## 2. DEX, ART y smali

- **DEX**: bytecode Dalvik basado en **registros** (`v0`, `p0`), no en pila como la JVM.
- **ART**: ejecuta el DEX con AOT + JIT; deja artefactos `oat`/`vdex` en el dispositivo.
- **smali**: representación textual del DEX. Se lee mejor que el bytecode y peor que Java.

```bash
jadx-gui app.apk                 # intenta Java
apktool d app.apk -o app_dec     # smali + recursos + manifiesto legible
```

`jadx` acierta mucho y falla en lo de siempre: genéricos, lambdas y código ofuscado. Cuando el Java decompilado no compila mentalmente, baja a smali.

## 3. JNI: el puente

Una función nativa se exporta con nombre derivado:

```
Java_com_ejemplo_validadora_Licencia_validate
```

Si la app usa `RegisterNatives`, ese símbolo **no aparece** en la tabla de exportación: se registra en runtime. Señales de ello: `JNI_OnLoad` presente y ninguna función `Java_*`.

Localizarla:

```bash
readelf -Ws lib/arm64-v8a/libvalidadora.so | grep -i java_
# o en Ghidra: Symbol Tree → Functions → buscar "Java_"
```

## 4. Frida

Instrumentación en runtime, sin tocar el APK:

```bash
# dispositivo o emulador propio con frida-server
adb push frida-server /data/local/tmp/ && adb shell "/data/local/tmp/frida-server &"
frida-ps -U
frida -U -f com.ejemplo.validadora -l hook.js --no-pause
```

Hook en Java:

```javascript
Java.perform(function () {
  var L = Java.use('com.ejemplo.validadora.Licencia');
  L.validate.overload('java.lang.String').implementation = function (s) {
    console.log('validate(' + s + ')');
    return true;              // solo en TU app
  };
});
```

Hook en nativo:

```javascript
var f = Module.findExportByName('libvalidadora.so',
          'Java_com_ejemplo_validadora_Licencia_validate');
Interceptor.attach(f, {
  onEnter: function (args) { console.log('arg:', Memory.readUtf8String(args[2])); },
  onLeave: function (ret) { console.log('ret:', ret); }
});
```

Frida necesita un dispositivo con `frida-server` y, en la práctica, root o un emulador de pruebas. Es potente y deja rastro: muchas apps lo detectan.

## 5. Protecciones típicas

| Protección | Cómo se ve | Cómo se detecta desde el análisis |
|---|---|---|
| Ofuscación de nombres | `a.b.c()` por todas partes (R8/ProGuard) | Mapeo ausente; cadenas y flujo como única guía |
| Anti-root | `su`, `test-keys`, rutas de Magisk | Cadenas y comprobaciones de `build.tags` |
| Anti-debug | `TracerPid` en `/proc/self/status`, `ptrace` | Lectura de `/proc/self/status` |
| Anti-tamper | hash de la firma del APK | `getPackageInfo` + `GET_SIGNATURES` |
| Pinning | hash del certificado en el cliente | `CertificatePinner`, `TrustManager` propio |
| Integridad Play | Play Integrity API | Llamadas a Google Play Services |

Ninguna es invulnerable ni definitiva; el objetivo del analista es **saber qué hay** y documentarlo.

## 6. Ética

Solo apps **propias** o de **F-Droid** con código abierto. Analizar apps de Play Store sin permiso choca con el EULA y con derechos de autor, y modificar apps ajenas para saltarse pagos es otra cosa. El laboratorio se hace con tu propio APK.

## Laboratorio guiado

**1. Crea la app (Android Studio + NDK)**

Java:

```java
package com.ejemplo.validadora;
public class Licencia {
    static { System.loadLibrary("validadora"); }
    public native boolean validate(String clave);
    public boolean comprobar(String clave) { return validate(clave); }
}
```

C (NDK):

```c
#include <jni.h>
#include <string.h>
JNIEXPORT jboolean JNICALL
Java_com_ejemplo_validadora_Licencia_validate(JNIEnv *env, jobject thiz, jstring s) {
    const char *c = (*env)->GetStringUTFChars(env, s, 0);
    jboolean ok = (strcmp(c, "CLAVE-DE-PRUEBA") == 0);
    (*env)->ReleaseStringUTFChars(env, s, c);
    return ok;
}
```

**2. Compila el APK de release** y examínalo: `unzip -l`, `jadx-gui`, `apktool d`.

**3. Localiza en smali** la clase `Licencia` y la declaración `native validate`.

**4. Abre `lib/arm64-v8a/libvalidadora.so` en Ghidra** y encuentra `Java_..._validate`: verás `strcmp` y la cadena.

**5. Hookea con Frida** en el emulador: `validate` devuelve `true` y la app se desbloquea. Documenta el guion.

**6. Añade anti-root y anti-debug** a tu app (`build.tags`, `TracerPid`), comprueba que se disparan en el emulador y escribe cómo se detectarían en un análisis defensivo.

**7. Compara con una app open source** de F-Droid que tenga `.so`: estructura, ofuscación y superficie.

**8. Informe de 2–3 páginas**: anatomía, punto de decisión, protección observada y detección.

## Ejercicios

1. ¿Diferencia entre `classes.dex` y `lib/arm64-v8a/*.so`?
2. ¿Por qué `RegisterNatives` complica el análisis?
3. ¿Qué pierde un atacante si ofuscas con R8 y añades pinning?
4. ¿Cómo detectaría un emulador desde la app, y qué haría un atacante para evitarlo? Explícalo, no lo implementes.
5. ¿Por qué el pinning protege el canal y no la lógica?

### Soluciones

1. El DEX es bytecode gestionado; el `.so` es código máquina AArch64.
2. Porque la función nativa no aparece en la tabla de exportación: hay que seguir `JNI_OnLoad` y la tabla de métodos.
3. Nombres legibles y análisis pasivo del tráfico; gana tiempo, no seguridad.
4. Comprobando `Build.FINGERPRINT`, sensores o `ro.kernel.qemu`; la evasión pasa por ocultar esas señales (no se implementa aquí).
5. Porque el pinning autentica el servidor; la decisión de negocio sigue en el cliente.

## Autoevaluación

1. **¿Qué es AXML?** → Manifiesto en binario; se decodifica con apktool/aapt2.
2. **¿Dónde vive la lógica nativa?** → En `lib/<abi>/*.so`, no en el DEX.
3. **¿Qué permite Frida que no permite jadx?** → Ver y modificar estado en ejecución.
4. **¿Qué detecta un anti-tamper?** → Que el APK cambió (firma/hash).
5. **¿Por qué no se analizan APK de Play Store?** → EULA y derechos de autor; se analiza lo propio o lo libre.
6. **¿Qué ABI se analiza primero?** → `arm64-v8a`.

## Checklist de dominio

- **Puedo explicar**: APK, DEX/ART, JNI, Frida y protecciones.
- **Puedo hacer**: decompilar, localizar la función nativa y hookear mi app.
- **Puedo demostrar**: informe con el punto de decisión y la captura de Frida.

**Criterio de avance:** localizar y documentar la función nativa que decide la licencia en tu propia app.

## Tiempo estimado

| Tarea | Horas |
|---|---|
| Anatomía, DEX y smali | 3 |
| JNI y Ghidra sobre el `.so` | 4 |
| Frida | 3 |
| Protecciones e informe | 2 |

## Fuentes

- [jadx](https://github.com/skylot/jadx) (Apache-2.0), [Frida](https://frida.re/) (**licencia a verificar**), Android NDK (documentación oficial).
- apktool y OWASP MASTG: **licencias PENDIENTE DE VERIFICAR**.
- Traducción propia de [ARM: inmediatos y movimiento](../traducciones/rp2350-arm/cap-08.md) (Apache-2.0) para la parte de A32/Thumb.
- Contenido original del curso bajo CC BY-NC-SA 4.0.

## Mapa del módulo

- [01 · Anatomía de un APK](01-anatomia-apk.md) — **disponible**: manifiesto, DEX, recursos y `.so`.
- [02 · DEX y smali](02-dex-y-smali.md) — **disponible**: registros, bucles e `invoke-static`.
- [03 · Un reto propio en APK](03-reto-propio.md) — **disponible**: `valida` en smali, clave y parcheo.
- [04 · Del DEX al `.so`](04-nativo-jni.md) — **disponible**: JNI, símbolos y verificación en host.
- [05 · Anti-root, anti-debug y pinning](05-protecciones.md) — **disponible**: pinning, indicadores y límites.
- [06 · Ejercicios](06-ejercicios.md) — **disponible**: cinco cuentas sobre el APK.
