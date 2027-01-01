# Ejercicios del módulo 05: cinco cálculos entre lenguajes

**Nivel:** intermedio · **Duración:** 2 h · **Prerrequisitos:** 05/01 a 05/06

```text
$ c++filt _ZNK5Perro6nombreEv
Perro::nombre() const
$ gdb -q -batch -ex "p sizeof(Perro)" ./cpp_demo | tail -1
$1 = 8
$ javap -c -p JavaDemo | grep -c invokevirtual
3
```

Un símbolo mangleado, un tamaño de objeto y un recuento de llamadas virtuales. Son tres preguntas que se hacen al abrir un binario de un lenguaje desconocido, y las tres se responden con las herramientas de este módulo. Esta página las resuelve sobre los artefactos ya compilados.

## Qué vas a saber hacer

- Desmanglar un símbolo de C++ y otro de Rust.
- Calcular el tamaño de un objeto con vtable.
- Contar llamadas virtuales en C++ y en Java.
- Leer una entrada de la tabla de constantes de un `.class`.
- Localizar un símbolo JNI en una biblioteca.

## Paso 1 — Desmanglar

```bash
c++filt _ZNK5Perro6nombreEv
c++filt _ZN9rust_demo5Punto4suma17h9f5c6c2f412f813cE
nm -C rust_demo | grep Punto
```

**Antes de ejecutarlo.** El primer símbolo es C++, el segundo es Rust. ¿Los desmangla igual la misma herramienta?

**Qué deberías ver.**

```text
Perro::nombre() const
rust_demo::Punto::suma::h9f5c6c2f412f813c
0000000000008b90 t rust_demo::Punto::suma
```

`c++filt` desmangla el símbolo de C++ a la perfección. El de Rust lo desmangla a medias: deja el hash `::h9f5c6c2f412f813c` como si fuera parte del nombre, porque el demangler de C++ no conoce la convención de Rust. `nm -C` sí lo hace bien y muestra `rust_demo::Punto::suma` sin el hash.

Esa diferencia importa al buscar: si se usa `c++filt` sobre un binario de Rust, los nombres llevan el hash y las búsquedas por nombre exacto fallan. Con `nm -C` o con `rustfilt` (si está instalado) se obtiene el nombre limpio.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `c++filt` deja el hash en el nombre de Rust?</summary>

Porque el demangler de C++ no conoce la convención de Rust y trata el hash como un identificador más.

</details>

## Paso 2 — El tamaño de un objeto con vtable

```bash
gdb -q -batch -ex "p sizeof(Animal)" -ex "p sizeof(Perro)" ./cpp_demo 2>&1 | tail -2
gdb -q -batch -ex "p sizeof(struct grande)" ./arm_abi 2>&1 | tail -1
```

**Antes de ejecutarlo.** `Animal` no tiene campos, solo métodos virtuales. ¿Cuánto ocupa?

**Qué deberías ver.**

```text
$1 = 8
$2 = 8
$1 = 24
```

`Animal` ocupa 8 bytes: el vptr. `Perro` también 8, porque añade métodos pero ningún campo. `struct grande` de ARM64 ocupa 24: tres `long` de 8 bytes, sin vptr porque no es C++.

Ese cálculo se hace al revés cuando se lee un listado: si un objeto se reserva con `malloc(8)` y se le escribe un puntero al principio, es un objeto polimórfico de una sola tabla. Si se reservan 24, es una estructura de tres campos o un objeto con dos campos y vptr.

Ese cálculo también sirve para detectar objetos polimórficos en un listado: si una función reserva 8 bytes y escribe un puntero a una tabla al principio, es un objeto con vtable; si reserva 24 y escribe tres campos, es una estructura. La reserva dice el tamaño y el primer almacén dice si hay vtable.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos bytes ocupa un objeto de una clase con vptr y dos `int`?</summary>

16 bytes: 8 del vptr y 8 de los dos &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;int&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Paso 3 — Contar llamadas virtuales

```bash
objdump -d -M intel cpp_demo | grep -cE "call +rdx"
javap -c -p JavaDemo | grep -c invokevirtual
```

**Antes de ejecutarlo.** `cpp_demo` tiene tres llamadas virtuales en el fuente (`nombre` dos veces y `ladridos`). ¿Cuántas hay en el binario?

**Qué deberías ver.**

```text
5
3
```

Cinco `call rdx` en C++: las tres del fuente más las llamadas a los destructores virtuales en los `delete` (dos objetos). En Java, tres `invokevirtual`: `Animal.nombre`, `Perro.ladridos` y `PrintStream.println`.

La diferencia entre contar en el fuente y contar en el binario es la lección: el compilador añade llamadas que no están escritas (destructores, constructores, comprobaciones) y el optimizador puede quitar otras. Contar en el binario es lo que se hace al analizar, y hay que saber qué se espera antes de contar.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué hay cinco `call rdx` si en el fuente hay tres llamadas virtuales?</summary>

Porque los dos &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;delete&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; llaman a los destructores virtuales a través de la vtable.

</details>

## Paso 4 — La tabla de constantes

```bash
javap -v Perro | grep -E "^ +#[0-9]+ = String"
javap -c -p Perro | sed -n '/nombre/,/areturn/p' | head -4
```

**Antes de ejecutarlo.** `ldc #7` carga una constante. ¿Qué entrada es la 7?

**Qué deberías ver.**

```text
   #7 = String             #8             // perro
  public java.lang.String nombre();
    Code:
       0: ldc           #7                  // String perro
       2: areturn
```

La entrada 7 es un `String` que apunta a la 8 (`Utf8 "perro"`). El bytecode solo lleva el índice; el texto está en la tabla. Si se cambia el índice en el bytecode, la función devuelve otra cadena, y esa es una forma de parchear un `.class` sin tocar la tabla.

En un `.class` real, las cadenas de la tabla de constantes son un buen sitio para buscar: mensajes de error, URLs, nombres de clases. `javap -v` las lista todas.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué tipo de entrada es `#7` y a cuál apunta?</summary>

Un &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;String&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; que apunta a la entrada &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;Utf8&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; con el texto.

</details>

## Paso 5 — El símbolo JNI

```bash
nm -D labs/android/build/lib/arm64-v8a/libsuma.so | grep Java
```

**Antes de ejecutarlo.** El smali declara `sumaNativo` en `calc.Suma`. ¿Qué símbolo debe exportar la biblioteca?

**Qué deberías ver.**

```text
0000000000000264 T Java_calc_Suma_sumaNativo
```

El nombre se construye con `Java_`, el paquete y la clase con guiones bajos, y el método. La dirección `0x264` es el offset en la biblioteca. Si el método estuviera sobrecargado, el nombre llevaría la firma (`__II`); si la biblioteca registrara sus métodos con `RegisterNatives`, no habría ningún símbolo `Java_*`.

Ese es el mismo cálculo que se hizo en 03/07 y en 05/06, y se repite porque es la pregunta que se hace al analizar un APK: dónde está la lógica, en smali o en el `.so`. El símbolo dice que está en el `.so`.

En un APK real se buscan todos los `Java_` de todos los `.so` y se cruzan con los métodos `native` del smali; los que no tienen pareja son métodos que usan `RegisterNatives` o que están en una biblioteca que no se carga. Ese cruce es la forma de saber qué parte de la app está en Java y qué parte en C.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué prefijo lleva todo símbolo JNI y qué separa el paquete de la clase?</summary>

El prefijo &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;Java_&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y el guion bajo entre paquete y clase.

</details>

## Cómo se corrige

Cada ejercicio tiene una comprobación posible con una herramienta, y esa es la que vale. Para el desmangle, se ejecuta `c++filt` y se compara con `nm -C`; si no coinciden, está bien preguntarse por qué (Rust deja el hash en `c++filt`). Para el tamaño de un objeto, `gdb` con `p sizeof(...)` sobre el binario que lo usa, no una cuenta a mano sin comprobar.

Para los recuentos de llamadas hay que fijar primero el patrón. En C++ `-O0`, una llamada virtual se ve como `call rdx` solo si el compilador usa `rdx` como registro temporal; con otro código generado puede ser `rax`, `rcx` o un registro concreto. Un patrón más robusto es buscar el par `mov rax,[rax]` seguido de `call` indirecto, o usar `objdump -d | grep -c "call.*\*"` en formato AT&T. En Java, `javap` da la instrucción por nombre y el recuento es exacto.

Para la tabla de constantes, `javap -v` es la fuente; si el `.class` está ofuscado, los índices siguen siendo válidos. Y para el símbolo JNI, `nm -D` sobre la biblioteca y `grep` del nombre calculado; si el nombre no aparece, la biblioteca usa `RegisterNatives`.

Lo que se pide en estos ejercicios no es memorizar las respuestas sino saber dónde mirar. Cada uno de los cinco tiene una herramienta distinta y una comprobación distinta, y esa variedad es la del módulo: no hay una sola herramienta que lea los cinco lenguajes.

## Ejercicios propuestos

1. Desmangla `_ZN5PerroC1Ev` y di qué es.
2. Calcula cuántos bytes ocupa un objeto de una clase con vptr, un `int` y un `long`.
3. Cuenta los `invokespecial` de `JavaDemo` y explica cada uno.
4. Localiza en `javap -v Perro` la entrada `Utf8` de la clase base.
5. Escribe el nombre JNI de un método `resta` de la clase `calc.Suma` que recibe dos `int` y devuelve un `int`.

## Soluciones

1. `Perro::Perro()`: el constructor (`C1` es la variante *complete*).
2. 8 (vptr) + 4 (`int`) + 4 de relleno + 8 (`long`) = 24 bytes.
3. Dos: el constructor de `Perro` y el `<init>` implícito de `JavaDemo`.
4. `#4 = Utf8 Animal`, referenciada desde `#2 = Class #4`.
5. `Java_calc_Suma_resta__II` (con firma porque podría haber sobrecargas; sin firma sería `Java_calc_Suma_resta`).

## Lo que acabas de aprender

Las cinco preguntas de esta página son las que se hacen al abrir un binario de un lenguaje desconocido: cómo se llama esto, cuánto ocupa, cuántas llamadas virtuales hay, qué constante usa y qué símbolo exporta. Cada una se responde con una herramienta distinta y con una comprobación que no depende de adivinar.

Con eso, el módulo 05 deja de ser una lista de lenguajes y pasa a ser un método: identificar, medir, contar y comprobar. El mismo método sirve para un lenguaje que no esté en la tabla, porque lo que se busca no es el nombre del lenguaje sino las huellas que deja el compilador.

## Tabla de herramientas del módulo

Cinco lenguajes, cinco herramientas distintas y una misma pregunta: qué es este binario.

| Lenguaje | Marca en el fichero | Herramienta | Qué leer |
|---|---|---|---|
| C | ELF/PE sin más | `objdump`, `nm` | símbolos corrientes |
| C++ | `_ZN...E`, vtables, `typeinfo` | `nm -C`, `c++filt` | clases y despacho |
| .NET | `mscoree.dll`, CIL | `monodis` | IL y metadatos |
| Java | `CAFEBABE`, constant pool | `javap` | bytecode y constantes |
| Rust | `_ZN...17h...E`, `.debug_*` | `nm -C` | módulos y pánico |
| Go | `.gopclntab`, `.go.buildinfo` | `go tool nm` | paquetes y versión |
| Android | `classes.dex`, smali | `dexdump`, `apktool` | bytecode Dalvik |

La tabla no cubre todo: un binario de Rust sin símbolos es casi indistinguible de uno de C; uno de Go ofuscado con garble puede perder los nombres de paquete; y un Unity IL2CPP es código nativo con nombres a veces parciales. Por eso la regla es acumular evidencia: tamaño, enlazado, secciones, símbolos, cadenas y convenciones de llamada. Con dos o tres coincidencias la identificación es sólida; con una sola es una hipótesis.

## Para profundizar

- [C++ en el binario](01-cpp-para-reversing.md), [Java](04-java-bytecode.md) y [Rust y Go](05-rust-y-go.md).
- `c++filt(1)`, `nm(1)`, `javap(1)`.
- [Android](../03-arm-aarch64/07-android.md) para JNI.

## Fuentes

- Salidas capturadas con GCC 14.2.0, GDB 16.3, OpenJDK 21 y binutils sobre `labs/calc` y `labs/android`.
