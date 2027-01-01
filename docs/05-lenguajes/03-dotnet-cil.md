# .NET y CIL: un PE que no es código nativo

**Nivel:** intermedio · **Duración:** 4 h · **Prerrequisitos:** 01/06, 05/01

```text
$ file cil_demo.exe
cil_demo.exe: PE32 executable for MS Windows 4.00 (console), Intel i386 Mono/.Net assembly, 3 sections
$ mono cil_demo.exe
perro 3
$ monodis cil_demo.exe | sed -n '/method line 4/,/Perro::Nombre/p' | tail -6
        // Method begins at RVA 0x2067
        // Code size 6 (0x6)
        .maxstack 8
        IL_0000:  ldstr "perro"
        IL_0005:  ret
```

Un `.exe` de .NET tiene la misma cabecera PE que uno de Windows, pero su sección `.text` no contiene código x86: contiene bytecode CIL y metadatos. Esta página compila un programa C# con `mcs`, lo ejecuta con `mono`, mira la cabecera y lee el IL con `monodis`.

## Qué vas a saber hacer

- Reconocer un assembly .NET por su cabecera y su punto de entrada.
- Explicar qué hace el stub `jmp [IAT]` del PE gestionado.
- Leer IL: `ldstr`, `callvirt`, `castclass`, `box`.
- Distinguir `call` de `callvirt` en CIL.
- Saber cuándo el IL desaparece (NativeAOT, IL2CPP).

## El artefacto

`labs/calc/cil_demo.cs` es la misma jerarquía que `cpp_demo.cpp`, en C#.

```bash
cd labs/calc
mcs -out:cil_demo.exe cil_demo.cs
mono cil_demo.exe
```

Salida:

```text
perro 3
```

El fuente está en [assets/codigo/cil_demo.cs](../assets/codigo/cil_demo.cs).

## Paso 1 — Un PE con otro contenido

```bash
file cil_demo.exe
ls -l cil_demo.exe
```

**Antes de ejecutarlo.** El fichero se llama `.exe` y empieza por `MZ`. ¿Qué esperas que diga `file`?

**Qué deberías ver.**

```text
cil_demo.exe: PE32 executable for MS Windows 4.00 (console), Intel i386 Mono/.Net assembly, 3 sections
3584
```

`file` reconoce PE32, i386 y, al final, «Mono/.Net assembly». El tamaño es de 3,5 kB: no hay CRT, ni libc, ni código de arranque de Windows. La sección `.text` contiene el IL y las tablas de metadatos, y la ejecución la hace el runtime (Mono aquí, .NET Framework o .NET en Windows).

Para el análisis, eso cambia el plan por completo: no se desensambla con `objdump` en busca de `mov`/`call`, sino que se lee IL con `monodis`, `ildasm` o un descompilador como ILSpy. `objdump` sobre este fichero da basura porque interpreta el IL como si fuera x86.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `objdump -d` sobre un assembly .NET no muestra código útil?</summary>

Porque &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.text&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; contiene IL y metadatos, no instrucciones x86; el desensamblador las interpreta como si lo fueran.

</details>

## Paso 2 — El punto de entrada es un salto a la DLL

```bash
objdump -p cil_demo.exe | grep -E "AddressOfEntryPoint|ImageBase|DLL Name"
objdump -d -M intel --start-address=0x40240e --stop-address=0x402416 cil_demo.exe | tail -3
```

**Antes de ejecutarlo.** El PE tiene un punto de entrada. Si el código está en IL, ¿qué puede haber ahí?

**Qué deberías ver.**

```text
AddressOfEntryPoint	0000240e
ImageBase		00400000
	DLL Name: mscoree.dll
```

```text
0040240e <.text+0x40e>:
  40240e:	ff 25 00 20 40 00   	jmp    DWORD PTR ds:0x402000
```

`ImageBase + AddressOfEntryPoint = 0x40240e`, y en esa dirección hay un único `jmp` a través de la IAT en `0x402000`. La DLL importada es `mscoree.dll`, el *shim* de .NET: la entrada de la IAT es `_CorExeMain`, que arranca el runtime y le pasa el assembly. Es el mismo esquema de IAT que se vio en 01/06, con una sola función importada y sin código nativo propio.

Ese stub es lo que permite que un `.exe` de .NET se ejecute con doble clic en Windows: el cargador de Windows lo trata como un PE normal, salta a `_CorExeMain` y el CLR toma el control. En Linux, `mono` hace el mismo trabajo sin pasar por el stub.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué función de `mscoree.dll` está en la IAT que usa el punto de entrada?</summary>

<code>_CorExeMain</code>.

</details>

## Paso 3 — La tabla de métodos

```bash
monodis --method cil_demo.exe
```

**Antes de ejecutarlo.** El assembly tiene tres clases. ¿Qué información da la tabla de métodos?

**Qué deberías ver.**

```text
Method Table (1..7)
########## .Animal
1: instance default void '.ctor' ()  (param: 1 impl_flags: cil managed )
2: instance default string Nombre ()  (param: 1 impl_flags: cil managed )
########## .Perro
3: instance default void '.ctor' ()  (param: 1 impl_flags: cil managed )
4: instance default string Nombre ()  (param: 1 impl_flags: cil managed )
5: instance default int32 Ladridos ()  (param: 1 impl_flags: cil managed )
########## .Program
6: instance default void '.ctor' ()  (param: 1 impl_flags: cil managed )
7: default void Main ()  (param: 1 impl_flags: cil managed )
```

Siete métodos, numerados: cada uno tiene un token de metadatos que el IL usa para llamarlo. Los constructores `.ctor` aparecen aunque no se escriban, y `Main` es `default void` (estático, sin parámetros). `impl_flags: cil managed` indica que el cuerpo es IL, no código nativo.

En un assembly ofuscado los nombres pueden ser `a`, `b`, `c`, pero los tokens y la estructura de clases siguen ahí. Herramientas como `monodis --typedef` dan la tabla de tipos con su clase base y el primer método de cada una.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos métodos tiene el assembly y cuántos son constructores?</summary>

Siete métodos, tres de ellos constructores (&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.ctor&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; de &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;Animal&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;Perro&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;Program&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;).

</details>

## Paso 4 — IL de un método virtual

```bash
monodis cil_demo.exe | sed -n '/method line 4/,/end of method Perro::Nombre/p' | tail -8
```

**Antes de ejecutarlo.** `Perro.Nombre()` devuelve la cadena `"perro"`. ¿Cuántas instrucciones IL necesita?

**Qué deberías ver.**

```text
        // Method begins at RVA 0x2067
        // Code size 6 (0x6)
        .maxstack 8
        IL_0000:  ldstr "perro"
        IL_0005:  ret
```

Dos instrucciones: `ldstr` carga la cadena desde el heap de usuario del assembly y `ret` devuelve el valor que está en la pila de evaluación. `.maxstack 8` es la profundidad máxima de esa pila; `.locals init` declara variables locales si las hay.

El IL es una máquina de pila: no hay registros, cada instrucción toma sus operandos de la pila y deja el resultado en ella. Eso lo hace más fácil de leer que el ensamblador, pero también más fácil de ofuscar con instrucciones equivalentes (`ldc.i4.3` frente a `ldc.i4 3`, `br` frente a `br.s`).

`Ladridos` es aún más corto:

```bash
monodis cil_demo.exe | sed -n '/method line 5/,/end of method Perro::Ladridos/p' | tail -6
```

**Qué deberías ver.**

```text
        // Code size 2 (0x2)
        .maxstack 8
        IL_0000:  ldc.i4.3
        IL_0001:  ret
```

`ldc.i4.3` es la forma corta de cargar el entero 3: una instrucción de un byte para los valores de -1 a 8.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué hace `ldstr` y de dónde saca la cadena?</summary>

Carga una cadena desde el heap &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;#US&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; de metadatos y la deja en la pila de evaluación.

</details>

## Paso 5 — `Main`: `callvirt` frente a `call`

```bash
monodis cil_demo.exe | sed -n '/method line 7/,/end of method Program::Main/p' | head -26
```

**Antes de ejecutarlo.** `Main` crea un `Perro`, lo guarda como `Animal`, llama a `Nombre`, hace un cast y llama a `Ladridos`. ¿Cómo se ve en IL?

**Qué deberías ver.**

```text
        // Method begins at RVA 0x207c
        .entrypoint
        // Code size 44 (0x2c)
        .maxstack 3
        .locals init (
                class Animal    V_0)
        IL_0000:  newobj instance void class Perro::'.ctor'()
        IL_0005:  stloc.0
        IL_0006:  ldloc.0
        IL_0007:  callvirt instance string class Animal::Nombre()
        IL_000c:  ldstr " "
        IL_0011:  ldloc.0
        IL_0012:  castclass Perro
        IL_0017:  callvirt instance int32 class Perro::Ladridos()
        IL_001c:  box [mscorlib]System.Int32
        IL_0021:  call string string::Concat(object, object, object)
        IL_0026:  call void class [mscorlib]System.Console::WriteLine(string)
        IL_002b:  ret
```

`newobj` crea el objeto, `stloc.0` lo guarda en la local `V_0` de tipo `Animal`, `ldloc.0` lo carga y `callvirt` llama a `Nombre` de forma virtual: el runtime busca la implementación en la tabla de métodos del objeto, como la vtable de C++. `castclass Perro` comprueba el tipo en tiempo de ejecución y lanza `InvalidCastException` si no es `Perro`; después `callvirt` llama a `Ladridos`.

`box [mscorlib]System.Int32` convierte el entero en objeto para pasarlo a `Concat(object, object, object)`. Esa conversión es la que hace que el IL parezca verboso: cada paso entre tipos de valor y de referencia necesita una instrucción explícita.

`callvirt` no significa «virtual» en todos los casos: el compilador lo usa también para métodos no virtuales de clases, porque comprueba que el objeto no sea nulo. `call` se reserva para métodos estáticos y para llamadas explícitas a la implementación base.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué diferencia hay entre `call` y `callvirt` en CIL?</summary>

<code>callvirt</code> hace una llamada virtual y comprueba que el objeto no sea nulo; <code>call</code> llama directamente a una dirección concreta.

</details>

## Paso 6 — Metadatos, cadenas y cuándo no hay IL

```bash
monodis --assembly cil_demo.exe | head -6
strings -el cil_demo.exe | grep -E "perro|animal"
```

**Antes de ejecutarlo.** Las cadenas del IL están en el fichero. ¿En qué codificación?

**Qué deberías ver.**

```text
Assembly Table
Name:          cil_demo
Hash Algoritm: 0x00008004
Version:       0.0.0.0
Flags:         0x00000000
```

```text
animal
perro
```

Las cadenas viven en el heap `#US` de metadatos en UTF-16, por eso `strings -el` (little-endian de 16 bits) las encuentra y `strings` normal no. La tabla de assembly da nombre y versión; con `monodis --typedef` se ven las clases y sus clases base.

Y hay dos casos en los que el IL no está: **NativeAOT** compila el assembly a código nativo y deja un PE sin CLR header, y **IL2CPP** (Unity) traduce el IL a C++ y luego a nativo, con lo que el resultado es un binario normal con símbolos a veces legibles. En los dos, el análisis vuelve a ser el de los módulos 01 y 02, y `monodis` no sirve. La primera comprobación es ver si el PE importa `mscoree.dll` o tiene un CLR header; si no, no es un assembly gestionado.

<details class="checkpoint">
<summary>Checkpoint: ¿Cómo se distingue un assembly .NET de un binario NativeAOT?</summary>

Porque el gestionado importa &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;mscoree.dll&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y tiene CLR header; el NativeAOT no.

</details>

## Lo que acabas de aprender

Un assembly .NET es un PE con un stub que salta a `_CorExeMain` de `mscoree.dll`; el código está en IL, una máquina de pila con instrucciones como `ldstr`, `callvirt`, `castclass` y `box`, y los metadatos dan nombres, tipos y tokens. `monodis` lee las dos cosas, y `strings -el` encuentra las cadenas UTF-16.

Si el binario no importa `mscoree.dll` o no tiene CLR header, entonces no es gestionado: será NativeAOT, IL2CPP o simplemente código nativo sin más capas de runtime gestionado por encima de él mismo en memoria.

## Ejercicios

1. Añade un campo `int edad` a `Perro` y mira cómo cambia el `.ctor`.
2. Cambia `Nombre` a no virtual y comprueba si `Main` usa `call` o `callvirt`.
3. Ejecuta `monodis --typedef cil_demo.exe` y localiza la clase base de `Perro`.

## Para profundizar

- ECMA-335, *Common Language Infrastructure*: instrucciones CIL y formato de metadatos.
- `monodis(1)`, `mcs(1)`, `mono(1)`.
- [C++ en el binario](01-cpp-para-reversing.md) para comparar la llamada virtual.

## Fuentes

- ECMA-335 (CLI), particiones de metadatos e instrucciones.
- Salidas capturadas con Mono 6.12 (`mcs`, `monodis`, `mono`) sobre `labs/calc/cil_demo.exe`.
