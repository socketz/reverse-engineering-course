# Marshaling: el puente entre lenguajes como punto de interrupción

**Nivel:** intermedio · **Duración:** 4 h · **Prerrequisitos:** 05/03, 05/04, 03/07

```text
$ nm -D libmate.so | grep " T "
0000000000001149 T hacer_punto
0000000000001190 T llenar
0000000000001120 T saludo
0000000000001119 T suma
0000000000001129 T suma_long
$ python3 -c "import ctypes; l=ctypes.CDLL('./libmate.so'); print(l.suma(2**31-1,1))"
-2147483648
```

Una biblioteca compartida con cinco funciones C. Desde Python, `ctypes` la llama sin generar código; desde C#, `DllImport` hace lo mismo a través del runtime. Esta página construye la biblioteca, la llama desde los dos lados y muestra dónde se rompe la correspondencia de tipos: un `int` que desborda, un puntero que se trunca, una estructura que hay que describir dos veces.

## Qué vas a saber hacer

- Listar las funciones exportadas de una biblioteca compartida.
- Llamarlas desde Python con `ctypes` declarando tipos.
- Explicar qué pasa si no se declara el tipo de retorno.
- Pasar cadenas, arrays y estructuras entre C y Python.
- Reconocer un `pinvokeimpl` en un assembly .NET.

## Los artefactos

`labs/calc/mate.c` se compila como biblioteca; `labs/calc/pinvoke.cs` la llama desde C#.

```bash
cd labs/calc
gcc -O0 -g -fPIC -shared mate.c -o libmate.so
nm -D libmate.so | grep " T "
mcs -out:pinvoke.exe pinvoke.cs
mono pinvoke.exe
```

Salida:

```text
suma=42
saludo=hola desde C
```

Los fuentes están en [assets/codigo/mate.c](../assets/codigo/mate.c) y [assets/codigo/pinvoke.cs](../assets/codigo/pinvoke.cs).

## Paso 1 — Qué exporta la biblioteca

```bash
nm -D libmate.so | grep " T "
```

**Antes de ejecutarlo.** Una `.so` puede exportar cualquier función. ¿Cuáles están disponibles para quien la cargue?

**Qué deberías ver.**

```text
0000000000001149 T hacer_punto
0000000000001190 T llenar
0000000000001120 T saludo
0000000000001119 T suma
0000000000001129 T suma_long
```

Las cinco funciones son símbolos globales de texto (`T`), visibles para cualquiera que haga `dlopen`. Si se compilara con `-fvisibility=hidden`, no aparecerían en `nm -D` y no se podrían llamar desde fuera, aunque siguieran en el binario.

Eso es lo primero que hay que comprobar en el análisis: una aplicación que usa una biblioteca nativa la busca por nombre de función. Si la biblioteca está ofuscada o las funciones se registran en tiempo de ejecución (JNI, `RegisterNatives`), `nm -D` no basta y hay que mirar los constructores o las tablas.

Por debajo, tanto `ctypes` como P/Invoke acaban llamando a `dlopen` y `dlsym`: abren la biblioteca, buscan el símbolo por nombre y guardan su dirección. Eso significa que el nombre de la función es el punto de unión, y que renombrar una función en la biblioteca rompe la llamada aunque la firma sea idéntica. También significa que una biblioteca puede cargarse en tiempo de ejecución y no aparecer en `ldd` ni en `NEEDED`: solo se ve en el `dlopen` de la traza.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué significa la `T` en la salida de `nm -D`?</summary>

Que el símbolo es global de código (texto).

</details>

## Paso 2 — `ctypes` y la firma

```bash
python3 - <<'EOF'
import ctypes
lib = ctypes.CDLL("./libmate.so")
lib.suma.argtypes = [ctypes.c_int, ctypes.c_int]
lib.suma.restype = ctypes.c_int
print("suma(2147483647,1)=", lib.suma(2**31 - 1, 1))
lib.suma_long.argtypes = [ctypes.c_long, ctypes.c_long]
lib.suma_long.restype = ctypes.c_long
print("suma_long(2**40,1)=", lib.suma_long(2**40, 1))
EOF
```

**Antes de ejecutarlo.** `suma` recibe dos `int` de 32 bits. ¿Qué pasa al sumar `2147483647` y `1`?

**Qué deberías ver.**

```text
suma(2147483647,1)= -2147483648
suma_long(2**40,1)= 1099511627777
```

El resultado de `suma` se desborda a 32 bits y da negativo: es el comportamiento de C con enteros con signo, no un error de Python. `suma_long` usa `c_long` de 64 bits en x86-64 y da el valor correcto. Si no se declara `argtypes`, `ctypes` convierte los argumentos a `c_int` por defecto y llama igual; con `restype` a `c_int`, el resultado se trunca.

Declarar los tipos no es opcional en la práctica: sin `argtypes`, un `long` de 64 bits se pasa como `int` de 32 y la función lee basura en la mitad alta. El tipo de retorno, si no se declara, es `c_int`.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué tipo de retorno asume `ctypes` si no se declara?</summary>

<code>c_int</code>.

</details>

## Paso 3 — El puntero truncado

```bash
python3 - <<'EOF'
import ctypes
lib = ctypes.CDLL("./libmate.so")
print("saludo sin restype:", lib.saludo())
lib.saludo.restype = ctypes.c_char_p
print("saludo con restype:", lib.saludo())
EOF
```

**Antes de ejecutarlo.** `saludo` devuelve un `const char *`. Si `ctypes` cree que devuelve un `int`, ¿qué recibe?

**Qué deberías ver.**

```text
saludo sin restype: -1199689728
saludo con restype: b'hola desde C'
```

Un número. `ctypes` ha leído los 32 bits bajos del puntero y los ha interpretado como `int`; la mitad alta se ha perdido. La dirección real del puntero es de 48 bits, así que el número no sirve para nada. Con `restype = c_char_p`, `ctypes` lee el puntero completo y construye un `bytes`.

Ese es el fallo más común al usar `ctypes` y explica muchos «crashes inexplicables»: no hay error, solo un valor que no es lo que se esperaba. En un análisis, si una función nativa devuelve un puntero y la app lo trata como entero, revisar la declaración de tipos es lo primero.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el resultado sin `restype` es negativo?</summary>

Porque los 32 bits bajos del puntero, leídos como entero con signo, tienen el bit alto a 1.

</details>

## Paso 4 — Cadenas y arrays

```bash
python3 - <<'EOF'
import ctypes
lib = ctypes.CDLL("./libmate.so")
lib.saludo.restype = ctypes.c_char_p
print("saludo=", lib.saludo())
arr = (ctypes.c_int * 4)()
lib.llenar(arr, 4)
print("arr=", list(arr))
EOF
```

**Antes de ejecutarlo.** `llenar(int *arr, int n)` escribe en memoria del llamador. ¿Cómo se le pasa un array desde Python?

**Qué deberías ver.**

```text
saludo= b'hola desde C'
arr= [0, 10, 20, 30]
```

`saludo` devuelve `bytes`, que en Python 3 no se imprime como texto hasta que se decodifica. El array es un objeto `(c_int * 4)()`: un bloque contiguo de 16 bytes que `ctypes` pasa como puntero. `list(arr)` lo convierte en lista Python.

Ahí se ve el *marshaling* en su forma más simple: el lenguaje interpretado no tiene punteros, así que se crea un objeto que representa memoria contigua y se pasa su dirección. Si la función escribiera más de 4 enteros, corrompería memoria fuera del objeto, igual que en C.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué objeto de `ctypes` se usa para pasar un array de enteros a C?</summary>

<code>(ctypes.c_int * n)()</code>.

</details>

## Paso 5 — Estructuras por valor

```bash
python3 - <<'EOF'
import ctypes
lib = ctypes.CDLL("./libmate.so")
class Punto(ctypes.Structure):
    _fields_ = [("x", ctypes.c_int), ("y", ctypes.c_int)]
lib.hacer_punto.argtypes = [ctypes.c_int, ctypes.c_int]
lib.hacer_punto.restype = Punto
p = lib.hacer_punto(3, 4)
print("punto=", p.x, p.y)
EOF
```

**Antes de ejecutarlo.** `hacer_punto` devuelve una `struct` de 8 bytes por valor. ¿Cómo se declara en Python?

**Qué deberías ver.**

```text
punto= 3 4
```

La estructura se describe con `ctypes.Structure` y `_fields_`, y se usa como `restype`. El ABI de retorno de una estructura de 8 bytes la devuelve en `rax` (SysV); `ctypes` lo sabe y construye el objeto `Punto` a partir de los 8 bytes. Si la estructura fuera de 24 bytes, el ABI usaría el puntero oculto y `ctypes` también lo gestionaría, pero la descripción tiene que coincidir exactamente en orden y tamaños.

Esa duplicación de la descripción es una fuente de errores: la biblioteca dice `struct { int x; int y; }` y el script dice lo mismo, pero si alguien cambia el orden en C y no en Python, `p.x` lee `y`. En el análisis de una app que usa bibliotecas nativas, contrastar las dos descripciones es parte del trabajo.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué pasa si la descripción de la estructura en Python no coincide con la de C?</summary>

Que &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;p.x&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; lee el valor del campo que esté en ese offset en la descripción de C; los campos quedan cambiados sin aviso.

</details>

## Paso 6 — P/Invoke en .NET

```bash
monodis pinvoke.exe | grep -A3 "pinvokeimpl" | head -10
```

**Antes de ejecutarlo.** `pinvoke.cs` declara `static extern int Suma(int, int)` con `[DllImport("libmate.so")]`. ¿Cómo se ve eso en el IL?

**Qué deberías ver.**

```text
    .method private static hidebysig pinvokeimpl ("libmate.so" as "suma" winapi )
           default int32 Suma (int32 a, int32 b)  cil managed preservesig
    {
        // Method begins at RVA 0x0
```

`pinvokeimpl` marca el método como una llamada a código nativo: dice la biblioteca (`libmate.so`), el nombre de la función (`suma`) y la convención (`winapi`). El cuerpo no tiene IL (`RVA 0x0`): el runtime busca la función en la biblioteca al primer uso y la llama directamente.

`mono pinvoke.exe` imprime `suma=42` y `saludo=hola desde C`, así que la cadena de llamada funciona en Linux. `Marshal.PtrToStringAnsi` convierte el `IntPtr` devuelto por `saludo` en un `string` de .NET: ese es el marshaling de este lado.

El tercer caso es JNI, que ya se vio en 03/07: el método `native` de Java y el símbolo `Java_...` del `.so`. Los tres siguen el mismo esquema: un contrato de tipos entre dos mundos, y un punto donde el depurador puede parar.

En Windows, `DllImport` busca la biblioteca por nombre con el orden de búsqueda de DLL que se vio en 04/06, y el nombre de la función puede llevar el sufijo de la convención (`Suma@8` en `stdcall`). En Linux, `mono` resuelve `libmate.so` por el mismo mecanismo que el cargador. Esa diferencia explica por qué un `DllImport("kernel32.dll")` no funciona en Linux sin un `mono` que lo emule.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué información da `pinvokeimpl` en el IL?</summary>

La biblioteca, la función y la convención de llamada.

</details>

## Lo que acabas de aprender

El marshaling es un contrato de tipos entre un lenguaje y una biblioteca nativa. `ctypes` lo expresa con `argtypes`/`restype` y describiendo arrays y estructuras; P/Invoke, con `DllImport` y `pinvokeimpl` en el IL. Si el contrato no coincide —un `int` donde hay un `long`, un `int` donde hay un puntero—, el resultado es un valor basura sin ningún error visible.

Para el análisis, esos puentes son los puntos donde se puede poner un breakpoint: la llamada nativa, la conversión de cadena, la estructura que cruza. Y entender el contrato es lo que permite saber qué se está pasando en cada dirección.

## Ejercicios

1. Añade a `mate.c` una función `long suma3(long a, long b, long c)` y llámala desde `ctypes` sin declarar `argtypes`; explica el resultado.
2. Cambia el orden de los campos de `Punto` en Python y comprueba qué lee `p.x`.
3. Añade `[DllImport("libmate.so")] static extern int Suma(int a, int b);` en `pinvoke.cs` y verifica que `mono` lo ejecuta.

## Para profundizar

- Documentación de Python sobre `ctypes` (tipos, estructuras, `argtypes`).
- Documentación de .NET sobre P/Invoke y `DllImport`.
- [Android](../03-arm-aarch64/07-android.md) para JNI.

## Fuentes

- Salidas capturadas con GCC 14.2.0, Python 3.13 y Mono 6.12 sobre `labs/calc/mate.c`.
