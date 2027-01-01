# 05 — Lenguajes para reversing

**Nivel:** intermedio · **Duración:** 26 h · **Prerrequisitos:** 04

El compilador deja huellas. Un `std::string` no se parece a un `char*`, un assembly .NET se lee casi como C#, y un binario de Go trae los nombres de sus funciones si sabes dónde mirar. Este módulo enseña a reconocer el lenguaje y el compilador antes de perder horas en el decompilado equivocado.

## Objetivos

1. Explicar el pipeline de compilación y cómo cada fase deja rastro.
2. Reconocer C++ en el binario: mangling, vtables, RTTI, STL, excepciones.
3. Analizar un assembly .NET a nivel de CIL y distinguirlo de NativeAOT e IL2CPP.
4. Leer bytecode Java/Android y localizar el puente JNI.
5. Identificar Rust y Go por sus símbolos y metadatos.
6. Explicar marshaling e interop y usarlo como punto de interrupción.

## 1. Pipeline

```
fuente → preprocesador → compilador (IR) → optimizador → generador → ensamblador → enlazador
```

Cada etapa deja huellas:

| Etapa | Huella |
|---|---|
| Preprocesador | macros expandidas, `__FILE__` en cadenas |
| Optimizador | código duplicado, `lea` en lugar de `imul`, llamadas inlineadas |
| Enlazador | PLT/GOT, secciones `.reloc`, símbolos importados |
| Depuración | PDB (MSVC), DWARF (GCC/Clang) |

Niveles de optimización, en la práctica:

- `-O0`: marcos, variables en pila, todo legible.
- `-O2`: marcos eliminados, todo en registros, código reordenado.
- `-Os`: prioriza tamaño; aparecen trucos raros y llamadas compartidas.

**Ninguno de esos cambios es ofuscación.** Confundirlos hace que se busque un packer donde solo hay un `-O2`.

## 2. C y C++

### Name mangling

| Compilador | Símbolo | Herramienta |
|---|---|---|
| GCC/Clang (Itanium) | `_ZN4Game6Player3hitEi` | `c++filt`, `nm -C` |
| MSVC | `?hit@Player@Game@@QEAAXH@Z` | `undname`, `dumpbin /symbols` |

Sin demangle, un binario C++ parece un cementerio de identificadores. Con él, aparecen clases, métodos y firmas.

### Objetos y vtables

```cpp
struct Base { virtual void f(); virtual ~Base(); };
```
El objeto empieza con un puntero a la vtable; la llamada es `call qword ptr [rax+8]`. Ese `call` indirecto sobre un offset pequeño es la firma de un método virtual. En el decompilado suele aparecer como `(*obj->vtable[1])(obj)`.

### RTTI

Con RTTI activo, hay `type_info` con el nombre de la clase. En MSVC se reconoce por cadenas como `.?AVPlayer@Game@@`. Permite reconstruir jerarquías de clases sin símbolos.

### STL

- `std::string`: puntero + tamaño + capacidad (o SSO de 16 bytes en libstdc++). Si el texto es corto, no hay heap.
- `std::vector`: tres punteros (begin, end, capacity).
- `std::map`: árbol rojo-negro; nodos con punteros a padre/izquierda/derecha.
- `std::shared_ptr`: dos punteros (objeto, bloque de control).

Ver tres punteros contiguos que se mueven juntos es, casi siempre, un vector.

### Excepciones

- MSVC: **SEH** con tablas de unwind en `.pdata`/`.xdata`, y `__CxxFrameHandler`.
- GCC/Clang: `__cxa_throw`, `__cxa_begin_catch`, tablas `.gcc_except_table`.

Un `try/catch` no genera `if`: genera tablas. Por eso a veces "no aparece" en el flujo.

## 3. .NET y C#

Un assembly .NET contiene **metadata** (tipos, métodos, firmas) y **CIL**. El JIT compila a nativo en ejecución, así que en disco no hay código máquina (salvo AOT).

- **Herramientas**: ILSpy, dnSpy, `ildasm`, `dotnet-ildasm`.
- **Ventaja para el analista**: se recupera C# casi exacto, con nombres de clases y campos.
- **Ofuscación**: ConfuserEx y similares renombran y cifran; el CIL sigue ahí, pero ilegible.
- **NativeAOT**: compila a nativo; se pierde el CIL y vuelves al ensamblador.
- **IL2CPP** (Unity): C# → C++ → nativo, con `global-metadata.dat` aparte. Es el caso de la mayoría de juegos Unity y se trata en el módulo 08.2.

```csharp
if (x == 5) Console.WriteLine("cinco");
```
```cil
ldarg.0
ldc.i4.5
bne.un.s L1
ldstr "cinco"
call void [System.Console]System.Console::WriteLine(string)
L1: ret
```

## 4. Java y Android

- `.class` → bytecode JVM; `.dex` → bytecode Dalvik/ART (registros).
- `javap -c` muestra el bytecode; `jadx` recupera Java legible; `smali` es la forma textual del DEX.
- En Android, la lógica sensible suele estar en el `.so` nativo (JNI), no en el DEX.

## 5. Rust

- **Mangling v0**: `_RNvNtCs...`; `rustfilt` o `nm` con demangler moderno lo hacen legible.
- **Panic strings**: incluyen rutas del código fuente (`src/main.rs:42`), un regalo para el analista.
- **Sin excepciones**: usa `Result` y `panic`; el flujo de error se ve como ramas, no como tablas.
- **`drop`**: limpieza determinista al salir del ámbito; se traduce en llamadas a `drop_in_place`.
- **Binarios grandes y estáticos** por defecto, con mucho código de biblioteca.

## 6. Go

- **Estático** por defecto, con runtime incluido: binarios de varios MB.
- **`pclntab`**: tabla de funciones con nombres y, a menudo, rutas completas del fuente. `go tool nm`, `go version -m` y `GoReSym` la explotan.
- **Goroutines**: pilas pequeñas y crecimiento dinámico; `runtime.morestack` en los prólogos.
- **Interfaces**: dos punteros (tipo, dato); las llamadas son indirectas.
- **Sin excepciones**: `panic`/`recover` con `runtime.gopanic`.

Reconocer Go en 10 segundos: secciones `go.buildinfo`, cadenas con rutas `runtime.`, y un `main.main` que no parece `main`.

## 7. Swift y Objective-C

- **ObjC**: `objc_msgSend` para todo; los métodos no se llaman, se envían. Los nombres de clase y selector están en `__objc_*`.
- **Swift**: mangling `_$s...`; `rustfilt`-like con `swift demangle`; metadatos en secciones propias.
- Solo se profundiza en la pista P4, por el coste del hardware. Aquí basta reconocerlos.

## 8. Interop: donde se rompe la abstracción

| Frontera | Mecanismo | Pista para el analista |
|---|---|---|
| C# → nativo | P/Invoke (`DllImport`) | `[DllImport]` en metadata; llamada a `LoadLibrary`/`GetProcAddress` |
| Java → nativo | JNI | `Java_...` o `RegisterNatives` |
| C++ → COM | vtable binaria | `CoCreateInstance`, punteros a interfaz |
| C/C++ → C | `extern "C"` | sin mangling, nombre limpio |

Cada frontera es un buen sitio para poner un breakpoint: los datos cambian de representación y los errores aparecen ahí.

## Laboratorio guiado

1. **C++**: clase con método virtual, un `std::vector`, un `std::string` corto y otro largo. Compila con `-O0`, `-O2` y `-Os`.
2. Localiza la vtable: busca el `call [reg+8]` y sigue el puntero.
3. `nm -C binario | head` y `c++filt _ZN...`: comprueba el demangling.
4. Comprueba SSO: imprime `sizeof(std::string)` y observa si hay heap para un texto de 5 caracteres.
5. **C#**: consola con una comprobación de licencia ficticia (`dotnet new console`), ábrela con ILSpy, localiza el método y su IL.
6. Modifica el IL en **tu** assembly con dnSpy y observa el cambio (lectura, no cracking).
7. **Java**: `javac` un `if`, `javap -c`; después abre una app de F-Droid con `jadx` y localiza una comprobación.
8. **Rust**: `rustc -O` el mismo `if`; `nm` y busca `panic` y rutas.
9. **Go**: `go build`; `go tool nm | grep main.` y `go version -m`. Compara tamaño con el binario en C.
10. Tabla final: el mismo `if (x==5)` en C `-O0`, C `-O2`, C++, CIL, bytecode Java, Rust y Go.

## Ejercicios

1. Demangle tres símbolos y di a qué clase pertenecen.
2. Encuentra una vtable y sus tres primeras entradas.
3. ¿Por qué IL2CPP complica el reversing frente a C# puro?
4. Localiza un `std::string` corto y explica por qué no toca el heap.
5. ¿Qué delata a un binario de Go en los primeros 30 segundos?
6. ¿Dónde está la frontera P/Invoke en un assembly .NET?

### Soluciones

1. Con `c++filt` o `undname`; el nombre incluye espacio de nombres, clase y firma.
2. Puntero al inicio del objeto; las entradas son direcciones de métodos, con RTTI antes en MSVC.
3. Porque el C# se convierte a C++ y luego a nativo: se pierden metadatos y nombres salvo que se recupere `global-metadata.dat`.
4. Porque usa SSO: el texto cabe en el buffer interno del objeto.
5. Secciones `go.buildinfo`, cadenas `runtime.*`, `pclntab` y tamaño desproporcionado.
6. En la metadata del método con `[DllImport]`; la llamada nativa aparece como `call` a un stub.

## Autoevaluación

1. **¿Qué es el name mangling?** → Codificación de espacio de nombres y firma para el enlazador.
2. **¿El CIL se ejecuta directamente?** → No; el JIT lo compila (o AOT en algunos escenarios).
3. **¿Qué es IL2CPP?** → Traducción de C# a C++ y compilación nativa, típica de Unity.
4. **¿Qué estructura delata un `std::vector`?** → Tres punteros: inicio, fin, capacidad.
5. **¿Qué es P/Invoke?** → Mecanismo de .NET para llamar funciones nativas.
6. **¿Qué es `pclntab`?** → Tabla de funciones del runtime de Go, con nombres y rutas.
7. **¿Por qué Rust deja rutas del fuente?** → Las cadenas de `panic` incluyen `archivo:línea`.
8. **¿Qué usa ObjC para llamar a un método?** → `objc_msgSend`, despacho dinámico.

## Checklist de dominio

- **Puedo explicar**: pipeline, mangling, vtables, CIL, JNI, IL2CPP, `pclntab`.
- **Puedo hacer**: compilar y analizar el mismo código en C, C++, C#, Java, Rust y Go.
- **Puedo demostrar**: tabla con las seis representaciones del mismo `if`, con capturas.

**Criterio de avance:** identificar lenguaje y compilador probable de un binario opaco en menos de 5 minutos.

## Tiempo estimado

| Tarea | Horas |
|---|---|
| Pipeline y C/C++ | 8 |
| .NET y Java | 6 |
| Rust, Go, Swift | 5 |
| Interop | 2 |
| Laboratorio y tabla comparativa | 4 |
| Ejercicios y autoevaluación | 1 |

## Fuentes

- [R13 free-programming-books](https://github.com/EbookFoundation/free-programming-books) (CC BY 4.0) — mapa de libros; cada libro tiene su licencia.
- Documentación oficial de .NET (CIL, JIT, NativeAOT) y de la JVM — **verificar páginas concretas**.
- Documentación de Rust (`rustc` book) y de Go (`go tool nm`, `runtime`).
- [R14 JavaRush](https://javarush.com/) — **descartado**: plataforma en ruso y centrada en Java/Python; no se usa.
- Contenido original del curso bajo CC BY-NC-SA 4.0.

## Mapa del módulo

- [01 · C++ en el binario](01-cpp-para-reversing.md) — **disponible**: mangling, vtables y RTTI.
- [02 · C, CRT y optimización](02-c-y-optimizacion.md) — **disponible**: `-O0`/`-O2`/`-Os`, inlining y CRT.
- [03 · .NET y CIL](03-dotnet-cil.md) — **disponible**: assembly, metadatos e IL.
- [04 · Java y Dalvik](04-java-bytecode.md) — **disponible**: `javap`, constant pool e `invokedynamic`.
- [05 · Rust y Go](05-rust-y-go.md) — **disponible**: símbolos con hash, `gopclntab` y prólogo de Go.
- [06 · Marshaling e interop](06-marshaling.md) — **disponible**: `ctypes`, P/Invoke y JNI.
- [07 · Ejercicios](07-ejercicios.md) — **disponible**: cinco cálculos entre lenguajes.
