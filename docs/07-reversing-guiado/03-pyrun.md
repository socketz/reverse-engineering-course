# Python compilado: `.pyc`, bytecode y `dis`

**Nivel:** principiante · **Duración:** 3 h · **Prerrequisitos:** 07/01, 05/04

```text
$ od -An -tx1 -N16 clave.pyc
f3 0d 0d 0a 00 00 00 00 a7 eb 37 6b dc 01 00 00
$ python3 clave.py pyrev!
Correcto
$ python3 -c "import importlib.util; print(importlib.util.MAGIC_NUMBER.hex())"
f30d0d0a
```

Un `.pyc` no es un ejecutable: es un contenedor con los metadatos de compilación y el `code object` serializado. No hay ofuscación por defecto: los nombres siguen ahí y el bytecode se lee con el módulo `dis` del propio Python. Esta página escribe un crackme en Python, lo compila, lo lee y recupera su clave.

## Qué vas a saber hacer

- Reconocer un `.pyc` por su cabecera y su versión.
- Ver los nombres que sobreviven en un `.pyc`.
- Cargar el `code object` con `marshal` y desensamblarlo con `dis`.
- Leer un bucle y un `if` en bytecode de Python.
- Recuperar la constante objetivo y resolver la clave.

## El artefacto

`labs/pyrun/clave.py` es el reto en fuente; `clave.pyc` es el binario.

```bash
cd labs/pyrun
python3 clave.py pyrev!
python3 - <<'EOF'
import py_compile
py_compile.compile("clave.py", cfile="clave.pyc", doraise=True)
EOF
python3 clave.pyc malo
```

Salida:

```text
Correcto
Incorrecto
```

El fuente está en [assets/codigo/clave.py](../assets/codigo/clave.py).

## Paso 1 — La cabecera del `.pyc`

```bash
od -An -tx1 -N16 clave.pyc
python3 -c "import importlib.util; print(importlib.util.MAGIC_NUMBER.hex())"
```

**Antes de ejecutarlo.** Un `.pyc` empieza por una magia que identifica la versión de Python. ¿Coincide con la del intérprete actual?

**Qué deberías ver.**

```text
f3 0d 0d 0a 00 00 00 00 a7 eb 37 6b dc 01 00 00
f30d0d0a
```

Los cuatro primeros bytes (`f3 0d 0d 0a`) son la magia de esta versión de Python (3.13). Los siguientes cuatro son flags (cero), los cuatro siguientes son el `mtime` del fuente y los cuatro últimos el tamaño del `.py`. En total, 16 bytes de cabecera. A partir de ahí va el `code object` serializado con `marshal`.

La magia importa: un `.pyc` de otra versión no se puede cargar y, si hay que desensamblarlo, hace falta un intérprete de esa versión o una herramienta que conozca su bytecode. Es la primera cosa que se mira, igual que la `major version` de un `.class` en 05/04.

Para extraer el `code object` a mano se salta esa cabecera: `open("clave.pyc","rb").read()[16:]` y `marshal.loads`. Hay una trampa si se usa la cabecera equivocada, porque en Python 3.6 y anteriores la cabecera era de 12 bytes y no llevaba flags. En un `.pyc` antiguo, restar 16 bytes dejaría el primer byte fuera y `marshal` fallaría con «bad marshal data». Por eso conviene mirar la magia antes de decidir el desplazamiento.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué contiene la cabecera de 16 bytes además de la magia?</summary>

Los flags, el &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;mtime&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; del fuente y el tamaño del &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.py&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, 12 bytes además de la magia.

</details>
## Paso 2 — Qué sobrevive en un `.pyc`

```bash
strings -n 4 clave.pyc | head -12
```

**Antes de ejecutarlo.** El fuente tiene nombres como `valida`, `OBJETIVO`, `acc` y `Correcto`. ¿Siguen en el fichero compilado?

**Qué deberías ver.**

```text
OBJETIVO
	enumerate
ord)
+   	
clave.py
validar
__main__
uso: clave.py <clave>
Correcto
Incorrecto)
```

Los nombres de funciones, variables globales y cadenas siguen ahí: el `code object` los necesita para ejecutarse (`LOAD_GLOBAL OBJETIVO`) y `marshal` los guarda como texto. Los nombres de variables locales (`s`, `acc`, `i`, `ch`) también viajan en la tabla de nombres del código.

Eso hace que `strings` siga siendo útil en un `.pyc`, aunque no resuelva el reto: da el nombre de la función de validación y de la constante objetivo. Para obtener el valor de esa constante hay que desensamblar.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `strings` ve `OBJETIVO` y `Correcto` en un `.pyc`?</summary>

Porque el bytecode usa &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;LOAD_GLOBAL OBJETIVO&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; con el nombre y &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;marshal&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; guarda los nombres como texto.

</details>
## Paso 3 — Cargar el `code object` y desensamblarlo

```bash
python3 - <<'EOF'
import marshal, dis
data = open("clave.pyc", "rb").read()
code = marshal.loads(data[16:])
for c in code.co_consts:
    if hasattr(c, "co_name") and c.co_name == "valida":
        dis.dis(c)
EOF
```

**Antes de ejecutarlo.** `marshal.loads` sobre los bytes tras la cabecera devuelve un `code object`. ¿Qué muestra `dis.dis`?

**Qué deberías ver.**

```text
  5           RESUME                   0

  6           LOAD_GLOBAL              1 (len + NULL)
              LOAD_FAST                0 (s)
              CALL                     1
              LOAD_GLOBAL              1 (len + NULL)
              LOAD_GLOBAL              2 (OBJETIVO)
              CALL                     1
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_FALSE        1 (to L1)
```

Cada línea es una instrucción de la máquina de pila de Python: cargar un global, cargar un local, llamar, comparar. El número de la izquierda (`5`, `6`, …) es la línea del fuente, así que el listado va anotado con la estructura del original. `COMPARE_OP 119 (bool(!=))` es el `!=`, y `POP_JUMP_IF_FALSE` es el salto si la comparación es falsa: el `if len(s) != len(OBJETIVO): return False`.

Más abajo, en el bucle, el reconocimiento es directo:

```text
 10           LOAD_FAST                1 (acc)
              LOAD_CONST               3 (13)
              BINARY_OP                5 (*)
              LOAD_GLOBAL              7 (ord + NULL)
              LOAD_FAST                3 (ch)
              CALL                     1
              BINARY_OP                0 (+)
              LOAD_CONST               4 (255)
              BINARY_OP                1 (&)
              STORE_FAST               1 (acc)
```

`acc * 13 + ord(ch) & 255`: exactamente el `acc = (acc * 13 + ord(ch)) & 0xff` del fuente. Los nombres `acc` y `ch` aparecen en el propio listado de bytecode.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué instrucción corresponde a `!=` y cuál a la suma?</summary>

<code>COMPARE_OP</code> con <code>bool(!=)</code>; <code>BINARY_OP 0 (+)</code>.

</details>
## Paso 4 — La constante objetivo

```bash
python3 - <<'EOF'
import marshal
data = open("clave.pyc", "rb").read()
code = marshal.loads(data[16:])
for c in code.co_consts:
    if isinstance(c, tuple) and len(c) == 6:
        print("OBJETIVO:", [hex(x) for x in c])
EOF
```

**Antes de ejecutarlo.** La lista `OBJETIVO` se construye al importar o ejecutar. ¿Dónde quedan sus valores en el `.pyc`?

**Qué deberías ver.**

```text
OBJETIVO: ['0x70', '0x29', '0x87', '0x40', '0xb6', '0x5f']
```

Los valores están en `co_consts`, la tabla de constantes del módulo, como una tupla de seis enteros. En la ejecución normal, el código del módulo hace `BUILD_LIST` a partir de esa tupla y la asigna a `OBJETIVO`; el `.pyc` guarda la tupla, no la lista.

Ese detalle es importante al automatizar: los valores numéricos llegan a `co_consts` como constantes, mientras que la lista en sí es un objeto en tiempo de ejecución. Por eso `isinstance(c, tuple)` funciona aquí y no encontraría ninguna lista.

En un `.pyc` real de un proyecto, `co_consts` es además el sitio donde aparecen los literales numéricos y las cadenas cortas, incluso de funciones que no se llaman desde `__main__`. Recorrer `co_consts` de forma recursiva, entrando en cada `code object` anidado, es la forma de listar todas las constantes del fichero sin ejecutarlo.

<details class="checkpoint">
<summary>Checkpoint: ¿Dónde están los bytes de la constante objetivo y en qué forma?</summary>

En &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;co_consts&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, como una tupla de seis enteros; la lista se construye al ejecutar.

</details>
## Paso 5 — Resolver la clave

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
python3 clave.py pyrev!
```

**Antes de ejecutarlo.** La fórmula es `objetivo[i] = (acc * 13 + ord(ch)) mod 256`. ¿Cómo se despeja el carácter?

**Qué deberías ver.**

```text
pyrev!
Correcto
```

`ord(ch) = (objetivo[i] - 13 * acc) & 0xff`, con `acc` igual al `objetivo[i-1]` anterior. Es la misma inversión que en 07/02, con `13` en lugar de `7` y la máscara `& 0xff` en vez del truncado a `unsigned char`.

La comprobación con `python3 clave.py pyrev!` cierra el reto. Y si se quisiera más: `python3 clave.pyc pyrev!` da el mismo resultado, porque el `.pyc` contiene exactamente la misma lógica.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el acumulador se actualiza con el valor de la tabla y no con el carácter?</summary>

Porque el acumulador tras cada vuelta es exactamente &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;objetivo[i]&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>
## Paso 6 — Herramientas: `dis`, decompiladores y límites

```bash
python3 -c "import dis; print(dis.__doc__.splitlines()[0])"
python3 -c "import importlib.util; print(importlib.util.find_spec('uncompyle6'))"
python3 -c "import importlib.util; print(importlib.util.find_spec('pycdc'))"
```

**Antes de ejecutarlo.** ¿Qué hay instalado para descompilar Python?

**Qué deberías ver.**

```text
Disassembler of Python byte code into mnemonics.
None
None
```

`dis` es el desensamblador de la biblioteca estándar y funciona siempre. Los decompiladores que reconstruyen el fuente (`uncompyle6`, `decompyle3`, `pycdc`) no están instalados en este contenedor: son paquetes externos y PyPI está bloqueado por el proxy. `dis` cubre la lectura: con un listado de bytecode y la tabla de constantes se llega a la clave sin decompilado.

Un tercer caso son los ejecutables empaquetados: `pyinstaller` o `py2exe` meten el intérprete y el bytecode dentro de un binario. Ahí el `.pyc` está embebido y hay que extraerlo (herramientas como `pyinstxtractor`), pero una vez extraído el análisis es el de esta página. Y si el Python está congelado con `Nuitka` o compilado a C, lo que queda es código nativo y se aplica el módulo 02.

Hay un límite que conviene conocer: el bytecode cambia entre versiones de Python. Un `.pyc` de 3.13 no se lee con el `dis` de 3.9, y la solución es tener el intérprete que lo generó o una herramienta que implemente ese formato. En un análisis con varios ficheros de versiones distintas, lo práctico es instalar varios intérpretes en entornos separados antes de empezar.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué herramienta de la biblioteca estándar permite leer bytecode de Python?</summary>

<code>dis</code>.

</details>
Un detalle práctico: `dis.dis` acepta un `code object`, una función o un módulo, no el contenido de un fichero. Por eso hay que hacer `marshal.loads` a mano cuando se parte del `.pyc` y no del fuente.

## Lo que acabas de aprender

Un `.pyc` empieza por una magia de versión, lleva una cabecera de 16 bytes y un `code object` serializado con `marshal`. Dentro se conservan los nombres de funciones y variables, las cadenas y la tabla de constantes. `dis` muestra el bytecode con los nombres y las líneas del fuente, y a partir de ahí es el mismo trabajo de siempre: leer el bucle, identificar la comparación, invertir la fórmula y verificar.

Con eso, un reto en Python no tiene secretos por la herramienta sino por la lectura: las operaciones son las que dicen las instrucciones `BINARY_OP` y `COMPARE_OP`, y la tabla de constantes da todos los datos que el programa usa.

## Ejercicios

1. Cambia la clave de `clave.py` por otra de seis caracteres, recompila y resuelve solo con `dis`.
2. Desensambla el módulo completo (`dis.dis(code)`) y localiza el `if len(sys.argv) != 2`.
3. Busca la cadena `uso: clave.py <clave>` en `co_consts` y explica por qué está ahí.

## Para profundizar

- Documentación de `dis`, `marshal` y `py_compile` en la biblioteca estándar.
- [Crackme propio](01-crackme-propio.md) y [Leyendo el bucle](02-leyendo-codigo.md).
- [Java](../05-lenguajes/04-java-bytecode.md) para comparar dos máquinas de pila.

## Fuentes

- Salidas capturadas con Python 3.13 sobre `labs/pyrun/clave.py` y `clave.pyc`.
