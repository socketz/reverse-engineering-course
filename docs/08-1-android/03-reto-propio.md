# Un reto propio en APK: clave en smali y parcheo con `apktool b`

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 08.1/01, 08.1/02, 07/02

```text
$ dexdump -d build/classes.dex | grep -A6 "calc.Suma.valida"
00033c: 6e10 0600 0600  |0000: invoke-virtual {v6}, Ljava/lang/String;.length:()I
000342: 0a00            |0003: move-result v0
000344: 1261            |0004: const/4 v1, #int 6 // #6
000346: 3310 1b00       |0005: if-ne v0, v1, 0020 // +001b
$ python3 -c "o=[0x70,0x29,0x87,0x40,0xb6,0x5f]; a=0; r=[]
for t in o: r.append(chr((t-13*a)&0xff)); a=t
print(''.join(r))"
pyrev!
```

Un APK con un método `valida(String)` escrito en smali: comprueba que la cadena mide 6 y recorre un acumulador de 8 bits con la tabla en un campo estático. Es el mismo reto de 07/02, pero en el bytecode de Android. Esta página lo lee con `dexdump`, resuelve la clave y lo parchea quitando una instrucción, reconstruyendo el APK con `apktool b`.

## Qué vas a saber hacer

- Leer un método `valida(String)` en smali y en `dexdump`.
- Localizar una tabla de enteros en `fill-array-data`.
- Invertir la fórmula del acumulador.
- Parchear un `if-ne` y reconstruir el APK.
- Verificar el parche comparando el DEX antes y después.

## El artefacto

`labs/android/smali/calc/Suma.smali` contiene ahora la clase con `valida`, la tabla `OBJ`, `suma`, `sumaNativo` y `<clinit>`.

```bash
cd labs/android
bash build.sh
apktool d -f -o build/out build/app.apk
```

Salida (resumen):

```text
APK: build/app.apk
...
I: Using Apktool 2.7.0-dirty on build/app.apk
I: Copying assets and libs...
```

## Paso 1 — El método `valida`

```bash
sed -n '/valida/,/end method/p' build/out/smali/calc/Suma.smali | head -18
```

**Antes de ejecutarlo.** `valida(String)` devuelve un booleano. ¿Qué comprueba primero?

**Qué deberías ver.**

```text
.method public static valida(Ljava/lang/String;)Z
    .locals 6

    invoke-virtual {p0}, Ljava/lang/String;->length()I

    move-result v0

    const/4 v1, 0x6

    if-ne v0, v1, :cond_1

    const/4 v1, 0x0

    const/4 v2, 0x0
```

`invoke-virtual {p0}, String->length()` llama al método `length` del objeto `p0` (la cadena) y `move-result v0` recoge el entero. `const/4 v1, 0x6` carga 6 y `if-ne v0, v1, :cond_1` salta a la rama falsa si la longitud no es 6. Después, `v1` y `v2` se ponen a cero: son el índice y el acumulador del bucle.

Ese patrón —`invoke-virtual`, `move-result`, `const`, `if-ne`— es el mismo que en Java se ve como `s.length() != 6`. La diferencia es que aquí no hay nombres de variables: `v0`, `v1`, `v2` y `p0`.

Ese `.locals 6` dice que el método usa seis registros locales (`v0`–`v5`) y que el parámetro `p0` es el séptimo, `v6`. Por eso `dexdump` muestra `invoke-virtual {v6}` donde el smali dice `{p0}`: son el mismo registro con dos nombres.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué método de <code>String</code> se llama y qué registro recoge el resultado?</summary>

<code>String.length()</code>; el resultado se recoge en <code>v0</code>.

</details>

## Paso 2 — El bucle, instrucción a instrucción

```bash
sed -n '/:goto_0/,/return v0/p' build/out/smali/calc/Suma.smali | head -24
```

**Antes de ejecutarlo.** El bucle recorre los seis caracteres. ¿Qué operaciones hace con cada uno?

**Qué deberías ver.**

```text
    :goto_0
    const/4 v5, 0x6

    if-ge v1, v5, :cond_0

    invoke-virtual {p0, v1}, Ljava/lang/String;->charAt(I)C

    move-result v3

    mul-int/lit8 v2, v2, 0xd

    add-int/2addr v2, v3

    and-int/lit16 v2, v2, 0xff

    sget-object v4, Lcalc/Suma;->OBJ:[I

    aget v4, v4, v1

    if-ne v2, v4, :cond_1

    add-int/lit8 v1, v1, 0x1

    goto :goto_0
```

Seis pasos por vuelta: `charAt(i)` carga el carácter en `v3`; `mul-int/lit8 v2, v2, 0xd` multiplica el acumulador por 13; `add-int/2addr v2, v3` suma el carácter; `and-int/lit16 v2, v2, 0xff` lo trunca a 8 bits; `sget-object` y `aget` cargan `OBJ[i]`; y `if-ne` sale si no coincide. Después incrementa el índice y vuelve.

Eso es exactamente `acc = (acc * 13 + c) & 0xff` comparado con `OBJ[i]`. La tabla está en el campo estático `OBJ`, que se inicializa en `<clinit>` con `fill-array-data`.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué instrucción trunca el acumulador a 8 bits?</summary>

<code>and-int/lit16 v2, v2, 0xff</code>.

</details>

## Paso 3 — La tabla en `<clinit>`

```bash
sed -n '/array_0/,/end array-data/p' build/out/smali/calc/Suma.smali
```

**Antes de ejecutarlo.** `OBJ` es un `int[]` de seis elementos. ¿Dónde están los valores?

**Qué deberías ver.**

```text
    :array_0
    .array-data 4
        0x70 0x29 0x87 0x40 0xb6 0x5f
    .end array-data
```

La directiva `.array-data 4` declara enteros de 4 bytes con esos valores. En `<clinit>`, `new-array v0, v0, [I` crea el array, `fill-array-data v0, :array_0` lo rellena y `sput-object` lo guarda en `OBJ`. Es la forma de tener una tabla constante en smali sin depender de recursos.

Los seis bytes son la tabla de acumuladores, no la clave. Con la fórmula del paso 2 y esta tabla, la clave se calcula.

La tabla también se puede ver con `dexdump` en el bloque de datos, pero el smali la muestra ya en forma de enteros, que es más cómodo.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué instrucción rellena el array con los valores de <code>:array_0</code>?</summary>

<code>fill-array-data</code>.

</details>

## Paso 4 — Resolver la clave

```bash
python3 - <<'EOF'
o = [0x70, 0x29, 0x87, 0x40, 0xb6, 0x5f]
acc = 0
r = []
for t in o:
    r.append(chr((t - 13 * acc) & 0xff))
    acc = t
print("".join(r))
EOF
```

**Antes de ejecutarlo.** La fórmula es `t = (acc * 13 + c) & 0xff`. ¿Qué clave sale?

**Qué deberías ver.**

```text
pyrev!
```

Seis caracteres: `pyrev!`. La inversión es la misma de 07/02 y 07/03, con 13 en lugar de 7. Aquí no hay `./clave.py` que ejecutar: el APK no se puede instalar en este contenedor (no hay ART ni dispositivo) y no está firmado. La comprobación es doble: el cálculo y la lectura del método, que coinciden en la fórmula y en la tabla.

En un dispositivo real, `adb install` del APK firmado y una llamada a `valida("pyrev!")` cerrarían el círculo. Aquí, la verificación es estática: la fórmula leída en el DEX y la tabla de `OBJ` son los datos del problema.

Ese detalle de que `acc` se actualice con el valor de la tabla es el mismo que en 07/02: si se actualizara con el carácter calculado, el segundo carácter saldría mal. La lectura del smali tiene que ser literal: `aget v4, v4, v1` carga la tabla, y lo que se compara es `v2` con `v4`.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué la clave tiene seis caracteres?</summary>

Porque la tabla tiene seis elementos y la longitud se comprueba contra 6.

</details>

## Paso 5 — Parchear el `if-ne`

```bash
cp -r build/out build/out_parcheado
python3 - <<'EOF'
p = "build/out_parcheado/smali/calc/Suma.smali"
lines = open(p).read().splitlines(True)
out = [l for l in lines if "if-ne v2, v4" not in l]
assert len(out) == len(lines) - 1
open(p, "w").write("".join(out))
EOF
apktool b --use-aapt2 build/out_parcheado -o build/patched.apk
```

**Antes de ejecutarlo.** `if-ne v2, v4, :cond_1` es la comparación que decide. ¿Qué pasa si se elimina?

**Qué deberías ver.**

```text
I: Copying unknown files/dir...
I: Built apk into: build/patched.apk
```

Sin la comparación, el bucle nunca sale por la rama falsa: acumula los seis caracteres y devuelve `true`. El APK reconstruido está en `build/patched.apk`. `--use-aapt2` es necesario en este entorno porque el `aapt` de Debian falla al recomprimir recursos («First type is not attr!»); `apktool` usa `aapt2` y termina bien.

Ese parche es de una sola línea en smali: es exactamente la ventaja de trabajar con el proyecto desmontado en vez de con bytes sueltos del DEX.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué instrucción se elimina y qué efecto tiene sobre el retorno de <code>valida</code>?</summary>

<code>if-ne v2, v4, :cond_1</code>; sin ella, el bucle termina y devuelve <code>true</code>.

</details>

## Paso 6 — Verificar el parche

```bash
apktool d -f -o build/out_p build/patched.apk
unzip -p build/patched.apk classes.dex > /tmp/p.dex
dexdump -d /tmp/p.dex | grep -c "if-ne v2, v4"
sed -n '/valida/,/end method/p' build/out_p/smali/calc/Suma.smali | grep -E "if-|aget"
```

**Antes de ejecutarlo.** ¿Cómo se comprueba que el parche está en el DEX y no solo en el smali?

**Qué deberías ver.**

```text
0
    if-ne v0, v1, :cond_1
    if-ge v1, v5, :cond_0
    aget v4, v4, v1
```

Cero apariciones de `if-ne v2, v4`: el DEX reconstruido ya no tiene la comparación. El `if-ne` de la longitud y el `if-ge` del bucle siguen ahí, y `aget` sigue cargando la tabla (que ya no se usa para comparar). El APK se ha desmontado, modificado, reconstruido y vuelto a desmontar; el resultado es coherente.

Ese ciclo completo —desmontar, cambiar, reconstruir y verificar— es exactamente el mismo que se hace con un APK real para quitar una comprobación de licencia o un anti-debug, con la diferencia de que en un APK real hay que volver a firmar para instalarlo y aquí no hay dispositivo.

Ese `grep -c` es la prueba: si el DEX reconstruido no tuviera el cambio, el contador daría uno y habría que revisar si `apktool b` usó el directorio correcto o si el fichero `smali` editado era otro.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué se desmonta el APK parcheado en vez de fiarse del smali editado?</summary>

Porque el smali editado no es el APK: hay que comprobar que el DEX reconstruido contiene el cambio.

</details>

## Lo que acabas de aprender

Un reto en APK se lee igual que uno en C: buscar la función que valida, leer la comprobación, localizar la tabla y despejar la fórmula. La diferencia es el ensamblador: registros `v`/`p`, `invoke-virtual` con `move-result`, `if-ne` con etiquetas y `fill-array-data` para las tablas. El parcheo se hace en smali y se reconstruye con `apktool b --use-aapt2`.

Sin dispositivo, la verificación es estática: `dexdump` antes y después del parche, y la coincidencia entre la fórmula leída y la clave calculada con la tabla.

## Ejercicios

1. Cambia la tabla a una clave de seis caracteres distinta y resuelve el reto con el mismo método.
2. Añade una comprobación de que el primer carácter es una letra y mira cómo cambia `valida`.
3. Parchea `valida` para que devuelva `true` sin bucle y compruébalo con `dexdump`.

## Para profundizar

- [DEX y smali](02-dex-y-smali.md) y [Anatomía de un APK](01-anatomia-apk.md).
- [Leyendo el bucle](../07-reversing-guiado/02-leyendo-codigo.md) para la versión en C.
- `apktool(1)`, `dexdump(1)`.

## Fuentes

- Salidas capturadas con apktool 2.7.0, dexdump y Python 3.13 sobre `labs/android/`.
