# Java: bytecode, constant pool y `javap`

**Nivel:** intermedio · **Duración:** 4 h · **Prerrequisitos:** 03/07, 05/03

```text
$ java JavaDemo
perro 3
$ od -An -tx1 -N8 Perro.class
 ca fe ba be 00 00 00 41
$ javap -c -p Perro
  public java.lang.String nombre();
    Code:
       0: ldc           #7                  // String perro
       2: areturn
```

Un `.class` empieza por `CA FE BA BE` y la versión 65 (Java 21). Dentro no hay código nativo: hay bytecode para una máquina de pila y una tabla de constantes. Esta página compila la misma jerarquía que en C++ y en C#, la ejecuta y la lee con `javap`, y la compara con el formato Dalvik de Android.

## Qué vas a saber hacer

- Reconocer un `.class` por su magia y su versión.
- Leer el bytecode de un método con `javap -c`.
- Interpretar la tabla de constantes con `javap -v`.
- Distinguir `invokevirtual`, `invokespecial`, `invokestatic` e `invokedynamic`.
- Explicar qué cambia entre el bytecode JVM y el `dex` de Android.

## El artefacto

`labs/calc/JavaDemo.java` tiene las clases `Animal`, `Perro` y `JavaDemo`.

```bash
cd labs/calc
javac -g JavaDemo.java
java JavaDemo
ls -l *.class
```

Salida:

```text
perro 3
-rw-r--r-- 1 root root  348 Animal.class
-rw-r--r-- 1 root root 1108 JavaDemo.class
-rw-r--r-- 1 root root  410 Perro.class
```

El fuente está en [assets/codigo/JavaDemo.java](../assets/codigo/JavaDemo.java).

## Paso 1 — La cabecera del `.class`

```bash
od -An -tx1 -N8 Perro.class
javap -v Perro | grep -E "minor version|major version"
```

**Antes de ejecutarlo.** Un `.class` no es un ejecutable: es un fichero que lee la máquina virtual. ¿Qué lleva en los primeros bytes?

**Qué deberías ver.**

```text
 ca fe ba be 00 00 00 41
  minor version: 0
  major version: 65
```

`CAFEBABE` es la magia; `0000` la versión menor y `0041` (65) la mayor, que corresponde a Java 21. La máquina virtual rechaza un `.class` con una versión mayor que la que soporta, y esa es la primera comprobación al analizar un fichero de origen desconocido: si la versión es 52 (Java 8) o 65 (Java 21), dice mucho de la herramienta con la que se compiló.

Después de la versión viene la tabla de constantes, luego los flags de la clase, la clase base, las interfaces, los campos y los métodos. `javap -v` muestra todo eso en orden.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué significa `major version: 65`?</summary>

Que el &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.class&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; fue compilado para Java 21 (versión mayor 65).

</details>

## Paso 2 — El bytecode de un método

```bash
javap -c -p Perro
```

**Antes de ejecutarlo.** `Perro.nombre()` devuelve `"perro"`. ¿Cuántas instrucciones necesita?

**Qué deberías ver.**

```text
  public java.lang.String nombre();
    Code:
       0: ldc           #7                  // String perro
       2: areturn

  public int ladridos();
    Code:
       0: iconst_3
       1: ireturn
```

Dos instrucciones: `ldc #7` carga la constante número 7 de la tabla (la cadena `"perro"`) en la pila de operandos y `areturn` devuelve la referencia que hay arriba. `ladridos` usa `iconst_3` (entero 3 en un byte) e `ireturn`.

El bytecode de la JVM es una máquina de pila, como el CIL: no hay registros, cada instrucción toma sus operandos de la pila y deja el resultado. El número a la izquierda (`0`, `2`) es el offset en bytes dentro del método; `ldc` ocupa dos bytes porque lleva el índice de la constante, y `areturn` uno.

El constructor que no se escribió también está:

```bash
javap -c -p Perro | sed -n '/Perro();/,/return/p'
```

**Qué deberías ver.**

```text
  Perro();
    Code:
       0: aload_0
       1: invokespecial #1                  // Method Animal."<init>":()V
       4: return
```

`aload_0` carga `this` y `invokespecial` llama al constructor de la clase base, `Animal`. `invokespecial` es la llamada no virtual: se usa para constructores, métodos privados y `super`.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué hace `ldc` y qué recibe como operando?</summary>

Carga una constante de la tabla de constantes en la pila de operandos; el operando es el índice de la entrada.

</details>

## Paso 3 — La tabla de constantes

```bash
javap -v Perro | sed -n '/Constant pool:/,/^$/p' | head -14
strings Perro.class | head -5
```

**Antes de ejecutarlo.** `ldc #7` apunta a una tabla. ¿Qué hay en la entrada 7?

**Qué deberías ver.**

```text
   #1 = Methodref          #2.#3          // Animal."<init>":()V
   #2 = Class              #4             // Animal
   #3 = NameAndType        #5:#6          // "<init>":()V
   #4 = Utf8               Animal
   #5 = Utf8               <init>
   #6 = Utf8               ()V
   #7 = String             #8             // perro
   #8 = Utf8               perro
   #9 = Class              #10            // Perro
  #10 = Utf8               Perro
```

La tabla tiene entradas de varios tipos y cada una se referencia por su número de índice: `Methodref` (clase + nombre y tipo), `Class`, `NameAndType`, `Utf8` (la cadena real) y `String` (que apunta a un `Utf8`). La entrada 7 es un `String` que apunta a la 8, `Utf8 "perro"`. Por eso `strings Perro.class` encuentra `perro` aunque el bytecode solo tenga un índice.

Esa tabla es el equivalente exacto de la tabla de símbolos de un ELF y de la de metadatos de un assembly .NET: nombres de clases, métodos, campos y cadenas, todos referenciados por índice. En un `.class` ofuscado los nombres son `a`, `b`, pero la estructura sigue ahí.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `strings Perro.class` encuentra `perro` si el bytecode solo tiene `ldc #7`?</summary>

Porque la cadena está en la tabla de constantes como &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;Utf8&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;strings&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; la lee del fichero.

</details>

## Paso 4 — `main`: objetos y llamadas virtuales

```bash
javap -c -p JavaDemo | sed -n '/public static void main/,/return/p'
```

**Antes de ejecutarlo.** `main` crea un `Perro`, lo guarda como `Animal`, llama a `nombre`, hace un cast y llama a `ladridos`. ¿Qué instrucciones usa?

**Qué deberías ver.**

```text
       0: new           #7                  // class Perro
       3: dup
       4: invokespecial #9                  // Method Perro."<init>":()V
       7: astore_1
       8: getstatic     #10                 // Field java/lang/System.out:Ljava/io/PrintStream;
      11: aload_1
      12: invokevirtual #16                 // Method Animal.nombre:()Ljava/lang/String;
      15: aload_1
      16: checkcast     #7                  // class Perro
      19: invokevirtual #22                 // Method Perro.ladridos:()I
      22: invokedynamic #26,  0             // InvokeDynamic #0:makeConcatWithConstants:(Ljava/lang/String;I)Ljava/lang/String;
      27: invokevirtual #30                 // Method java/io/PrintStream.println:(Ljava/lang/String;)V
      30: return
```

`new` crea el objeto, `dup` duplica la referencia para que quede una para el constructor y otra para guardar, `invokespecial` llama al constructor, `astore_1` guarda en la variable local 1 (`a`). `getstatic` carga `System.out` y `aload_1` carga `a`. `invokevirtual` llama a `Animal.nombre` de forma virtual: la JVM busca la implementación en la clase real del objeto. `checkcast` comprueba que sea `Perro` y `invokevirtual` llama a `Ladridos`.

La línea 22 es la interesante: `invokedynamic` con `makeConcatWithConstants`. Desde Java 9, la concatenación de cadenas no se compila a `StringBuilder` sino a una llamada dinámica que el runtime resuelve una vez y luego reutiliza. En un `.class` moderno, ver `invokedynamic` donde se esperaba `StringBuilder` es lo normal, no una señal de ofuscación.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué diferencia hay entre `invokespecial` e `invokevirtual`?</summary>

<code>invokespecial</code> llama sin despacho virtual (constructores, privados, <code>super</code>); <code>invokevirtual</code> despacha según la clase real del objeto.

</details>

## Paso 5 — Los cuatro `invoke`

```bash
javap -c -p JavaDemo | grep -oE "invoke(virtual|special|static|dynamic)" | sort | uniq -c
javap -c -p Perro | grep -oE "invoke(virtual|special|static|dynamic)" | sort | uniq -c
```

**Antes de ejecutarlo.** Hay cuatro instrucciones `invoke*`. ¿Cuántas aparecen en este programa?

**Qué deberías ver.**

```text
      1 invokedynamic
      2 invokespecial
      3 invokevirtual
```

```text
      1 invokespecial
```

`invokevirtual` es la llamada virtual a un método de instancia, la que pasa por la tabla de métodos del objeto; hay tres en `JavaDemo`, una por cada llamada de `main`. Uno de los dos `invokespecial` es el constructor `Perro.<init>` y el otro es el `<init>` implícito de `JavaDemo`. `invokespecial` es la llamada no virtual: constructores, métodos privados y `super`. `invokestatic` llama a métodos estáticos y no aparece aquí porque `main` no llama a ninguno; `invokedynamic` es la llamada cuyo destino se resuelve en tiempo de ejecución y se usa para lambdas y para la concatenación de cadenas.

Para el análisis, la diferencia importa: `invokevirtual` puede acabar en cualquier implementación de la jerarquía, mientras `invokespecial` va a la clase que se indica. Un hook o un cambio de comportamiento en una app suele buscar los `invokevirtual` de métodos clave.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué instrucción se usa para llamar a un método estático?</summary>

<code>invokestatic</code>.

</details>

## Paso 6 — De JVM a Dalvik

```bash
javap -c -p Perro | sed -n '/ladridos/,/ireturn/p'
cat labs/android/build/out/smali/calc/Suma.smali 2>/dev/null | grep -A4 "suma(II)I"
```

**Antes de ejecutarlo.** Android no ejecuta bytecode JVM: ejecuta `dex`. ¿Qué cambia?

**Qué deberías ver.**

```text
  public int ladridos();
    Code:
       0: iconst_3
       1: ireturn
```

```text
.method public static suma(II)I
    .locals 1

    add-int v0, p0, p1

    return v0
.end method
```

El bytecode JVM es de pila; el `dex` es de registros. En `Suma.smali` no hay pila: `add-int v0, p0, p1` toma los parámetros de registros (`p0`, `p1`) y deja el resultado en `v0`. Las instrucciones se llaman distinto (`iadd` en JVM, `add-int` en Dalvik), pero la operación es la misma. `iconst_3`/`ireturn` se convierte en `const/4 v0, 3` y `return v0`.

Las herramientas también cambian: `javap` para `.class`, `dexdump` y `baksmali`/`apktool` para `dex`. Y el contenedor de Android es un APK (03/07), no un `.jar` como en el escritorio: el `dex` va dentro de `classes.dex` y el código nativo, si lo hay, en `lib/<abi>/*.so`.

En un APK real, el `dex` puede tener varios ficheros (`classes2.dex`, `classes3.dex`) cuando la app supera el límite de métodos, y las clases pueden estar ofuscadas con nombres de una letra. La estructura de constantes y de métodos sigue siendo la misma que aquí.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué diferencia hay entre el bytecode JVM y el `dex` en cuanto a máquina?</summary>

La JVM es una máquina de pila; Dalvik es una máquina de registros.

</details>

## Lo que acabas de aprender

Un `.class` empieza por `CAFEBABE`, lleva la versión del compilador, una tabla de constantes y métodos con bytecode de pila. `javap -c` muestra el código y `javap -v` la tabla de constantes; `invokevirtual`, `invokespecial`, `invokestatic` e `invokedynamic` dicen cómo se llama a cada método, y `invokedynamic` aparece en la concatenación de cadenas desde Java 9.

Android usa `dex`, una máquina de registros, con las mismas ideas pero otras instrucciones y otras herramientas de análisis: `dexdump`, `baksmali` y `apktool`.

## Ejercicios

1. Añade un método estático `crear()` que devuelva un `Perro` y localiza el `invokestatic`.
2. Cambia la concatenación a `new StringBuilder().append(...)` y comprueba que desaparece el `invokedynamic`.
3. Compila con `javac --release 8` y compara la versión mayor del `.class` y la forma de concatenar.

## Para profundizar

- Especificación de la máquina virtual Java (JVMS), capítulos 4 y 6.
- `javap(1)`, `javac(1)`.
- [Android](../03-arm-aarch64/07-android.md) para el `dex` y el APK.

## Fuentes

- JVMS 21, formato del fichero `.class` e instrucciones.
- Salidas capturadas con OpenJDK 21 (`javac`, `java`, `javap`) sobre `labs/calc/JavaDemo.java`.
