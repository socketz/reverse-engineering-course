# C++ en el binario: mangling, vtables y RTTI

**Nivel:** intermedio · **Duración:** 4 h · **Prerrequisitos:** 02/04, 02/07, 01/05

```text
$ ./cpp_demo
perro gato patas=4 ladridos=3
tipo=5Perro
$ nm cpp_demo | grep nombre
000000000040136a W _ZNK4Gato6nombreEv
000000000040134a W _ZNK5Perro6nombreEv
000000000040132a W _ZNK6Animal6nombreEv
```

El fuente dice `nombre()`. El binario dice `_ZNK5Perro6nombreEv`. Entre los dos hay un esquema de nombres, una tabla de punteros a función por clase y, si se pidió, información de tipos en tiempo de ejecución. Esta página construye ese binario y localiza las tres cosas.

## Qué vas a saber hacer

- Leer un símbolo C++ mangleado y comprobarlo con `c++filt`.
- Encontrar y recorrer una vtable en `gdb`.
- Reconocer una llamada virtual frente a una directa en el listado.
- Explicar el RTTI y ver `typeinfo` en `.rodata`.
- Saber distinguir `new`/`delete` de C y qué pasa con `-fno-rtti`.

## El artefacto

`labs/calc/cpp_demo.cpp` tiene una jerarquía de tres clases: `Animal` con métodos virtuales, `Perro` y `Gato` que redefinen uno, y un `main` que usa `typeid`.

```bash
cd labs/calc
g++ -O0 -g -no-pie -fno-pie -Wall cpp_demo.cpp -o cpp_demo
./cpp_demo
```

Salida:

```text
perro gato patas=4 ladridos=3
tipo=5Perro
```

El fuente está en [assets/codigo/cpp_demo.cpp](../assets/codigo/cpp_demo.cpp).

## Paso 1 — Nombre mangleado

```bash
nm cpp_demo | grep nombre
nm -C cpp_demo | grep nombre
c++filt _ZNK5Perro6nombreEv
```

**Antes de ejecutarlo.** En C, una función `nombre` se llama `nombre` en el binario. En C++, ¿cómo se llama?

**Qué deberías ver.**

```text
000000000040136a W _ZNK4Gato6nombreEv
000000000040134a W _ZNK5Perro6nombreEv
000000000040132a W _ZNK6Animal6nombreEv
000000000040136a W Gato::nombre() const
000000000040134a W Perro::nombre() const
000000000040132a W Animal::nombre() const
Perro::nombre() const
```

El nombre mangleado se lee como una receta: `_ZN` abre un nombre anidado, `K` indica método `const`, `5Perro` es una cadena de longitud 5, `6nombre` otra de 6, `E` cierra y `v` dice que no hay parámetros. `c++filt` deshace la receta, y `nm -C` lo hace por cada símbolo.

El mangling existe porque C++ permite sobrecargas: dos funciones con el mismo nombre y distintos parámetros necesitan símbolos distintos en el enlazador. La `W` en la salida indica que el símbolo es débil (*weak*), es decir, definido en línea o en un template y que puede repetirse en varias unidades de compilación sin error de enlace.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué significa la `K` en `_ZNK5Perro6nombreEv`?</summary>

Que el método es &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;const&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Paso 2 — La vtable

```bash
gdb -q -batch -ex "x/8gx 0x402068" -ex "info symbol 0x402068" ./cpp_demo 2>&1 | tail -3
```

**Antes de ejecutarlo.** `Perro` tiene tres métodos virtuales (dos destructores y `nombre`) más `ladridos`. ¿Dónde están sus direcciones?

**Qué deberías ver.**

```text
0x402068 <_ZTV5Perro>:	0x0000000000000000	0x00000000004020e0
0x402078 <_ZTV5Perro+16>:	0x0000000000401436	0x000000000040145e
0x402088 <_ZTV5Perro+32>:	0x000000000040134a	0x000000000040135a
vtable for Perro in section .rodata of /workspace/reverse-engineering-course/labs/calc/cpp_demo
```

La vtable de `Perro` está en `.rodata`, en `0x402068`. Seis entradas de 8 bytes: `0` (offset al inicio de la subclase, cero para herencia simple), `0x4020e0` (el `typeinfo` de la clase), los dos destructores (`0x401436` y `0x40145e`, variantes *complete* y *deleting*) y los dos métodos virtuales propios: `Perro::nombre` en `0x40134a` y `Perro::ladridos` en `0x40135a`.

Los dos destructores aparecen siempre en pares: uno destruye y libera (para `delete`) y otro solo destruye (para el final de un objeto en la pila). El puntero que guarda cada objeto no apunta al inicio de la tabla, sino 16 bytes más allá: así los dos primeros campos (offset y `typeinfo`) quedan accesibles antes del puntero, y el slot 0 de la tabla de métodos es el primer método virtual.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos bytes ocupa la vtable de `Perro` y por qué?</summary>

48 bytes: seis entradas de 8 bytes.

</details>

## Paso 3 — La llamada virtual

```bash
objdump -d -M intel cpp_demo | sed -n '/4011cf:/,/4011e4:/p'
```

**Antes de ejecutarlo.** `a->nombre()` no sabe a qué clase apunta `a`. ¿Cómo se llega a la función?

**Qué deberías ver.**

```text
  4011cf:	48 8b 45 d8         	mov    rax,QWORD PTR [rbp-0x28]
  4011d3:	48 8b 00            	mov    rax,QWORD PTR [rax]
  4011d6:	48 83 c0 18         	add    rax,0x18
  4011da:	48 8b 10            	mov    rdx,QWORD PTR [rax]
  4011dd:	48 8b 45 d8         	mov    rax,QWORD PTR [rbp-0x28]
  4011e1:	48 89 c7            	mov    rdi,rax
  4011e4:	ff d2               	call   rdx
```

Cuatro pasos: cargar el puntero al objeto (`[rbp-0x28]`), cargar el primer campo del objeto, que es el **vptr** (`mov rax,[rax]`), sumar `0x18` al vptr y leer ahí la dirección de la función. `0x18` es el slot 3 contando desde el vptr: destructor complete (0), destructor deleting (8), `nombre` (0x10) y `ladridos` (0x18). La llamada es `call rdx`: indirecta, a la dirección que salió de la tabla.

Ese es el mecanismo que permite que un `Animal *` ejecute `Perro::nombre` o `Gato::nombre` según qué objeto haya en `[rbp-0x28]`, sin que el código de la llamada sepa la clase concreta. En un binario de juego, ese es también el que un anti-cheat mira: una llamada indirecta sobre un puntero a tabla en memoria de solo lectura es la forma habitual de una vtable, y un hook que cambie ese puntero se detecta comparando con el valor esperado.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué valor tiene el offset del slot de `nombre` desde el vptr y por qué no es `0x10`?</summary>

<code>0x10</code> es el slot de <code>nombre</code> contando desde el inicio de la vtable; desde el vptr (que apunta 16 bytes más allá) hay que sumar <code>0x10</code> para <code>nombre</code> y <code>0x18</code> para <code>ladridos</code>.

</details>

## Paso 4 — La llamada directa

```bash
objdump -d -M intel cpp_demo | grep -m1 "5patas"
```

**Antes de ejecutarlo.** `a->patas()` no es virtual. ¿Pasa por la vtable?

**Qué deberías ver.**

```text
  4011f0:	e8 45 01 00 00      	call   40133a <_ZNK6Animal5patasEv>
```

No: es un `call` directo a la dirección del símbolo. El compilador sabe en tiempo de compilación que `patas` es `Animal::patas` y no puede ser redefinida por una subclase, así que la resuelve como una función normal. Eso también significa que cualquier cambio en la implementación de `Animal::patas` afecta a todos los que la llaman, sin pasar por la tabla.

En un listado, la diferencia es la pista: `call 0x40133a` directa es estática; `mov rax,[obj]; mov rax,[rax]; add rax,N; mov rdx,[rax]; call rdx` es virtual. Cuando hay muchas llamadas virtuales seguidas sobre el mismo objeto, el compilador suele cargar el vptr una vez y reutilizarlo para todas, en vez de volver a leerlo cada vez.

Comparar los dos tipos de llamada en el mismo binario es la forma más rápida de entender una jerarquía de clases.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el compilador puede resolver `patas()` directamente y `nombre()` no?</summary>

Porque no es virtual: no puede ser redefinida por una subclase, así que su destino se conoce al compilar.

</details>

## Paso 5 — RTTI: el tipo en tiempo de ejecución

```bash
./cpp_demo | tail -1
gdb -q -batch -ex "info symbol 0x4020e0" -ex "info symbol 0x4020f8" -ex "x/s 0x4020f8" ./cpp_demo 2>&1 | tail -3
```

**Antes de ejecutarlo.** `typeid(*a).name()` devolvió `5Perro`. ¿De dónde sale esa cadena?

**Qué deberías ver.**

```text
tipo=5Perro
typeinfo for Perro in section .rodata
typeinfo name for Perro in section .rodata
0x4020f8:	"5Perro"
```

El objeto `typeinfo` está en `.rodata` en `0x4020e0` y contiene, entre otras cosas, la dirección de una cadena con el nombre mangleado de la clase, `5Perro`. El `5` es la longitud: `typeid(...).name()` devuelve el nombre mangleado, no el nombre de fuente. `main` llama a `typeid` a través de la vtable y del `typeinfo`, y el resultado se imprime tal cual.

El `typeinfo` es lo que usa `dynamic_cast` para comprobar si un puntero apunta a un tipo compatible. En un binario con RTTI se ven las cadenas y su estructura; en uno compilado con `-fno-rtti` no hay `typeinfo` ni `dynamic_cast`, y el código que use `typeid` directamente no compila, como se ve al intentarlo.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué devuelve `typeid(*a).name()` y por qué no es simplemente `Perro`?</summary>

El nombre mangleado de la clase, &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;5Perro&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, con la longitud delante.

</details>

## Paso 6 — `new`, `delete` y qué cambia con la optimización

```bash
objdump -d -M intel cpp_demo | grep -E "_Znwm|_ZdlPvm" | head -4
g++ -O2 -g -no-pie -fno-pie -Wall cpp_demo.cpp -o cpp_demo_o2
objdump -d -M intel cpp_demo_o2 | grep -cE "call.*\[rax\]|call.*rdx"
```

**Antes de ejecutarlo.** `new Perro()` reserva memoria. ¿Cuántos bytes y con qué función?

**Qué deberías ver.**

```text
  401168:	e8 d3 fe ff ff      	call   401040 <_Znwm@plt>
  401194:	e8 b7 fe ff ff      	call   401050 <_ZdlPvm@plt>
```

`_Znwm` es `operator new(unsigned long)` y `_ZdlPvm` es `operator delete(void*, unsigned long)`. El tamaño que se pasa es `0x8`: el objeto solo tiene el vptr, no hay miembros de datos. Con `-O2`, el número de llamadas indirectas en el binario es 6, como en `-O0`: el compilador no puede devirtualizar un `new` que se guarda en un `Animal *` y se usa después, porque el tipo concreto no se conoce en tiempo de compilación en el punto de la llamada. Si el objeto se creara en la pila y nunca escapara, sí podría hacerlo.

Ese es el criterio práctico: una vtable solo se puede eliminar si el compilador prueba que el tipo dinámico es fijo. Por eso el C++ optimizado suele conservar las tablas y las llamadas indirectas.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos argumentos recibe `operator delete(void*, unsigned long)` y por qué el segundo?</summary>

El puntero y el tamaño del bloque; el segundo es el tamaño que se reservó, para que una implementación de &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;delete&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; con tamaño pueda liberar sin consultar metadatos.

</details>

## Lo que acabas de aprender

C++ deja tres huellas en el binario: los nombres mangleados (que `c++filt` deshace), las vtables en `.rodata` con un puntero a `typeinfo` y los métodos virtuales, y el RTTI con las cadenas de nombre de clase. Una llamada virtual es un `call` indirecto a través de `[vptr + offset]`; una no virtual es un `call` directo.

Con eso se puede leer una clase C++ sin fuente: buscar las vtables en `nm -C`, ver qué métodos apunta cada una, seguir el vptr en el listado y decidir si una llamada concreta es virtual o estática.

## Ejercicios

1. Añade un método virtual `sonido()` a `Animal` y a las dos subclases, y localiza su slot en la vtable.
2. Compila con `-fno-rtti` tras quitar el `typeid` y comprueba que ya no hay símbolos `typeinfo`.
3. Escribe una función que reciba `Animal&` y devuelva si es `Perro` con `dynamic_cast`, y mira qué `typeinfo` consulta.

## Para profundizar

- Itanium C++ ABI (mangling y layout de vtables) y `c++filt(1)`.
- [C a ensamblador](../02-x86-64/07-c-a-asm.md) para el punto de partida en C.
- `nm -C`, `objdump --demangle`, `readelf --demangle`.

## Fuentes

- Itanium C++ ABI, secciones de name mangling y de vtables/RTTI.
- Salidas capturadas con GCC 14.2.0 y binutils sobre `labs/calc/cpp_demo`.
