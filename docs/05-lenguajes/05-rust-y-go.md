# Rust y Go: dos formas de dejar huella

**Nivel:** intermedio · **Duración:** 4 h · **Prerrequisitos:** 05/01, 05/02

```text
$ ./rust_demo
suma=7
$ ./go_demo
suma= 7
$ file rust_demo go_demo
rust_demo: ELF 64-bit LSB pie executable, x86-64, ... dynamically linked
go_demo:   ELF 64-bit LSB executable, x86-64, ... statically linked
```

Los dos compilan a ELF x86-64 y los dos imprimen lo mismo. Pero Rust deja símbolos con hash y secciones DWARF, y Go deja una tabla de funciones (`gopclntab`) y un bloque con su versión de compilador. Esta página compila un programa mínimo en cada lenguaje y busca las huellas que permiten reconocerlos.

## Qué vas a saber hacer

- Reconocer un binario de Rust por sus símbolos y su sección `.debug_*`.
- Reconocer uno de Go por `.gopclntab` y `.go.buildinfo`.
- Leer `go version -m` y explicar qué información da.
- Entender el prólogo de Go (`CMPQ SP, 0x10(R14)`).
- Explicar por qué Rust conserva el hash en el nombre.

## Los artefactos

`labs/calc/rust_demo.rs` y `labs/calc/go_demo.go` hacen lo mismo: una estructura `Punto` con dos enteros y un método `suma`.

```bash
cd labs/calc
rustc -g rust_demo.rs -o rust_demo
./rust_demo
GOCACHE=/tmp/gocache go build -o go_demo go_demo.go
./go_demo
```

Salida:

```text
suma=7
suma= 7
```

Los fuentes están en [assets/codigo/rust_demo.rs](../assets/codigo/rust_demo.rs) y [assets/codigo/go_demo.go](../assets/codigo/go_demo.go).

## Paso 1 — Tamaño y enlazado

```bash
ls -l rust_demo go_demo | awk '{print $5, $9}'
file rust_demo go_demo
```

**Antes de ejecutarlo.** Los dos son programas de veinte líneas. ¿Cuánto pesan?

**Qué deberías ver.**

```text
2208858 go_demo
11401648 rust_demo
rust_demo: ELF 64-bit LSB pie executable, x86-64, version 1 (SYSV), dynamically linked, interpreter /lib64/ld-linux-x86-64.so.2
go_demo:   ELF 64-bit LSB executable, x86-64, version 1 (SYSV), statically linked, BuildID[sha1]=...
```

Rust pesa 11 MB porque se compiló con `-g` y lleva DWARF completo; sin `-g` baja a menos de 4 MB. Go pesa 2,2 MB y es **estático**: incluye su runtime, el planificador de goroutines y el recolector de basura dentro del ejecutable. Esa diferencia de modelo explica casi todo lo demás: Rust usa la libc del sistema, Go trae la suya.

Para el análisis, un binario de Go se reconoce por ser estático y grande para lo que hace; uno de Rust, por ser PIE dinámico y por sus secciones de depuración. Las dos señales son orientativas y conviene confirmarlas con los símbolos antes de dar el lenguaje por cierto. Ninguno de los dos es una prueba definitiva: hay Rust estático y Go dinámico con `CGO_ENABLED=1`, y los símbolos mandan sobre el tamaño.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `go_demo` es estático y `rust_demo` no?</summary>

Porque Go enlaza su runtime, el planificador y el GC dentro del ejecutable; Rust usa la libc del sistema.

</details>

## Paso 2 — Símbolos de Rust

```bash
nm rust_demo | grep -m3 "Punto"
nm -C rust_demo | grep -E "Punto|rust_demo::main"
```

**Antes de ejecutarlo.** Rust usa mangling parecido al de C++. ¿Cómo se ve `Punto::suma`?

**Qué deberías ver.**

```text
0000000000008b90 t _ZN9rust_demo5Punto4suma17h9f5c6c2f412f813cE
0000000000008b90 t rust_demo::Punto::suma
0000000000008bc0 t rust_demo::main
```

El nombre sigue el esquema Itanium (`_ZN...E`) con el módulo `rust_demo`, el tipo `Punto`, el método `suma` y un sufijo `17h9f5c6c2f412f813c` que es un hash de la firma y del crate. Ese hash es la diferencia con C++: permite que dos versiones de la misma función coexistan sin colisión de símbolos, y hace que el nombre cambie entre compilaciones aunque el código no.

`nm -C` deshace el mangling y muestra `rust_demo::Punto::suma`. En un binario de Rust real se ven además `core::`, `alloc::` y `std::` por todas partes: son las bibliotecas estándar, compiladas dentro del ejecutable. Que aparezcan nombres como `core::panicking::panic` es una señal de Rust, y también lo es la cadena `panicked at` en `.rodata`.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué aporta el hash `17h...` al nombre de una función Rust?</summary>

Un hash de la firma y del crate que evita colisiones entre versiones.

</details>

## Paso 3 — Símbolos de Go

```bash
go tool nm go_demo | grep -E "main\.main|main\.Punto" | head -5
nm go_demo | grep -m3 "main\.main"
```

**Antes de ejecutarlo.** Go no usa mangling de C++. ¿Cómo se llaman sus funciones en el binario?

**Qué deberías ver.**

```text
  491ac0 T main.main
```

```text
000000000000491ac0 T main.main
```

`main.main` es el paquete `main` y la función `main`, con un punto en vez de `::`. `Punto.Suma` no aparece: el compilador la ha inlineado en `main` (es un método de dos líneas). En un binario de Go se ven `runtime.main`, `runtime.morestack`, `fmt.Println` y nombres de paquete con puntos, todos ellos sin hash alguno en el nombre completo de la función compilada final del módulo.

Go también incluye la ruta del paquete: si el módulo se llama `example.com/calc`, las funciones aparecen como `example.com/calc.Punto.Suma`. Eso da información sobre el origen del binario que Rust no da (Rust solo da el nombre del crate).

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `Punto.Suma` no aparece en `go tool nm`?</summary>

Porque el compilador la inlineó en &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;main&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;; no hay símbolo propio.

</details>

## Paso 4 — Las secciones de Go

```bash
readelf -SW go_demo | grep -E "gopclntab|go.buildinfo|noptrdata|\.text"
go version -m go_demo
```

**Antes de ejecutarlo.** Go necesita saber, en tiempo de ejecución, qué función está en cada dirección para las trazas y el pánico. ¿Dónde guarda eso?

**Qué deberías ver.**

```text
  [ 1] .text             PROGBITS        0000000000401000 001000 090b71 00  AX  0   0 32
  [ 6] .gopclntab        PROGBITS        00000000004dd880 0dd880 075960 00   A  0   0 32
  [ 7] .go.buildinfo     PROGBITS        0000000000554000 154000 000130 00  WA  0   0 16
```

```text
go_demo: go1.24.4
	path	command-line-arguments
	build	-buildmode=exe
	build	-compiler=gc
	build	CGO_ENABLED=1
```

`.gopclntab` es la tabla de funciones de Go: asocia direcciones con nombres de función, fichero y línea. De ahí salen las trazas de pánico y el perfilado. `.go.buildinfo` guarda la versión del compilador y las opciones de compilación, y `go version -m` lo lee directamente.

Esa información es oro para el análisis: dice con qué versión de Go se compiló, si se usó CGO, qué módulos y versiones se enlazaron y con qué banderas. En un binario de malware escrito en Go, `go version -m` suele dar la versión exacta y a veces el módulo de origen.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué información guarda `.go.buildinfo`?</summary>

La versión de Go y las opciones de compilación (y los módulos enlazados).

</details>

## Paso 5 — El prólogo de Go

```bash
go tool objdump -s "main\.main" go_demo | head -10
```

**Antes de ejecutarlo.** Go usa su propio ensamblador (sintaxis Plan 9) y tiene pilas que crecen. ¿Qué hace al entrar en una función?

**Qué deberías ver.**

```text
TEXT main.main(SB) /workspace/reverse-engineering-course/labs/calc/go_demo.go
  go_demo.go:11		0x491ac0		493b6610		CMPQ SP, 0x10(R14)
  go_demo.go:11		0x491ac4		766d			JBE 0x491b33
  go_demo.go:11		0x491ac6		55			PUSHQ BP
  go_demo.go:11		0x491ac7		4889e5			MOVQ SP, BP
  go_demo.go:11		0x491aca		4883ec48		SUBQ $0x48, SP
```

Las dos primeras instrucciones son la comprobación de pila: comparan `SP` con un límite guardado en `0x10(R14)` (el registro de goroutine) y saltan a `runtime.morestack` si no hay sitio. Esa es la razón de que las pilas de Go puedan crecer: cada función comprueba y, si hace falta, pide más.

Después viene el prólogo normal (`PUSHQ BP`, `MOVQ SP, BP`, `SUBQ $0x48, SP`). `go tool objdump` muestra la línea de fuente de cada instrucción, lo que hace el listado mucho más legible que `objdump`. La sintaxis es Plan 9: el orden de operandos es origen, destino, y los registros se escriben `AX`, `SP`, `R14`.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué hace `CMPQ SP, 0x10(R14)` y por qué solo aparece en Go?</summary>

Compara la pila actual con el límite de la goroutine y salta a &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;runtime.morestack&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; si no hay sitio; solo existe en Go porque sus pilas crecen.

</details>

## Paso 6 — Las huellas de Rust en el código

```bash
objdump -d -M intel rust_demo | sed -n '/Punto4suma.*>:/,/ret/p' | head -10
strings rust_demo | grep -m2 "panicked at"
readelf -S rust_demo | grep -c "debug_"
```

**Antes de ejecutarlo.** Rust comprueba el desbordamiento en modo debug. ¿Cómo se ve?

**Qué deberías ver.**

```text
0000000000008b90 <_ZN9rust_demo5Punto4suma17h9f5c6c2f412f813cE>:
    8b90:	48 83 ec 18         	sub    rsp,0x18
    8b94:	48 89 7c 24 10      	mov    QWORD PTR [rsp+0x10],rdi
    8b99:	8b 07               	mov    eax,DWORD PTR [rdi]
    8b9b:	03 47 04            	add    eax,DWORD PTR [rdi+0x4]
    8b9e:	89 44 24 0c         	mov    DWORD PTR [rsp+0xc],eax
    8ba2:	0f 90 c0            	seto   al
    8ba5:	70 09               	jo     8bb0 <_ZN9rust_demo5Punto4suma17h9f5c6c2f412f813cE+0x20>
```

```text
thread '' panicked at :
8
```

`jo` salta si la suma desbordó; el código del salto llama a la rutina de pánico. Eso es la comprobación de desbordamiento de Rust en modo debug: en release desaparece. La cadena `panicked at` y el nombre del fichero fuente (`rust_demo.rs`) están en `.rodata`, y las secciones `.debug_*` (8 en este binario) llevan la información DWARF: tipos, líneas, variables.

Para el revés, un binario de Rust compilado en release pierde las comprobaciones pero conserva los nombres de pánico y, si no se hizo `strip`, los símbolos. Con `strip` los símbolos desaparecen, pero `.gopclntab` de Go **no** se elimina con `strip` porque el runtime lo necesita: por eso un binario de Go sin símbolos sigue mostrando nombres de funciones en las trazas.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué información de Rust sobrevive a un `strip`?</summary>

Las cadenas de pánico y los nombres de fichero fuente en &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.rodata&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;; los símbolos y el DWARF desaparecen.

</details>

## Lo que acabas de aprender

Rust y Go compilan a ELF nativo, pero dejan huellas distintas. Rust usa mangling con hash (`_ZN...17h...E`), enlaza dinámicamente con la libc y conserva DWARF si se compila con `-g`. Go es estático, usa nombres con puntos (`main.main`), guarda la tabla de funciones en `.gopclntab` y la versión del compilador en `.go.buildinfo`, y sus funciones empiezan comprobando la pila de la goroutine.

Reconocer el lenguaje antes de analizar ahorra tiempo: en Go se buscan `.gopclntab` y `go version -m`; en Rust, `nm -C` con nombres `core::` y `std::` y las cadenas de pánico en `.rodata`.

## Ejercicios

1. Compila `rust_demo.rs` con `-O` y compara el tamaño y las secciones `.debug_*`.
2. Compila `go_demo.go` con `-ldflags="-s -w"` y comprueba si `go tool nm` sigue mostrando nombres.
3. Busca en `rust_demo` la cadena `rust_demo.rs` y explica por qué está.

## Para profundizar

- Documentación de Rust sobre name mangling y sobre `rustc` en modo debug/release.
- `go tool nm`, `go tool objdump`, `go version -m` y la documentación de `runtime`.
- [C++ en el binario](01-cpp-para-reversing.md) para comparar el mangling.

## Fuentes

- Salidas capturadas con rustc 1.85.1 y Go 1.24.4 sobre `labs/calc/rust_demo.rs` y `go_demo.go`.
