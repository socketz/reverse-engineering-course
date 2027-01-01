# IL2CPP y `global-metadata.dat`: código sin nombres

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 08.2/01, 05/03, 01

```text
$ xxd global-metadata.dat | head -2
00000000: af1b b1fa 1800 0000 0500 0000 1000 0000  ................
00000010: 0400 0000 5375 6d61 0c00 0000 4d61 696e  ....Suma....Main
$ python3 parse_metadata.py global-metadata.dat
magic=0xfab11baf version=24 cadenas=5 tabla_en=16
  0: Suma
  1: MainActivity
  2: sumaNativo
  3: valida
  4: calcularDano
$ nm /workspace/tmp/calc_strip
nm: /workspace/tmp/calc_strip: no symbols
```

Unity compila C# a IL, y con IL2CPP ese IL se traduce a C++ y luego a nativo. El resultado es un `libil2cpp.so` (Android) o `GameAssembly.dll` (Windows) sin nombres de métodos: solo direcciones. Los nombres viven en `global-metadata.dat`, un fichero con magia `0xFAB11BAF`. Esta página lee su cabecera y explica por qué cambia el análisis.

## Qué vas a saber hacer

- Explicar qué hace IL2CPP con el código C#.
- Reconocer la magia `0xFAB11BAF` y leer la cabecera.
- Listar las cadenas de un `global-metadata.dat` de laboratorio.
- Explicar qué se recupera con los metadatos y qué no.
- Demostrar con `nm` y `strip` qué significa «código sin nombres».

## Paso 1 — Qué es IL2CPP

```bash
python3 -c "print('C# -> IL -> C++ -> nativo; nombres en global-metadata.dat')"
```

**Antes de ejecutarlo.** ¿Dónde está la lógica de un juego Unity con IL2CPP y dónde los nombres?

**Qué deberías ver.**

```text
C# -> IL -> C++ -> nativo; nombres en global-metadata.dat
```

Con Mono, el código C# se ejecuta como IL interpretada por una máquina virtual, y las DLL gestionadas conservan todos los nombres. Con IL2CPP, el IL se convierte en C++ y se compila con el compilador nativo: la lógica queda en `libil2cpp.so` o `GameAssembly.dll`, y los nombres de clases, métodos y campos se trasladan a `global-metadata.dat`.

Ese traslado de nombres es lo que hace que un juego IL2CPP se parezca tanto a un binario C++ normal compilado con optimizaciones: hay funciones, no hay nombres. Y es justo lo que convierte a `global-metadata.dat` en la pieza clave que devuelve el contexto al analista.

Ese cambio de modelo de ejecución tiene una consecuencia práctica inmediata: las herramientas que funcionaban con Mono (decompiladores de DLL, `monodis`) no sirven con IL2CPP, porque no hay IL que leer. Lo que hay es código nativo compilado y un fichero de metadatos aparte.

<details class="checkpoint">
<summary>Checkpoint: ¿En qué fichero están los nombres en un juego IL2CPP?</summary>

En &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;global-metadata.dat&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>
## Paso 2 — La magia

```bash
xxd global-metadata.dat | head -1
```

**Antes de ejecutarlo.** Los primeros cuatro bytes son la magia en little-endian. ¿Qué valor es?

**Qué deberías ver.**

```text
00000000: af1b b1fa 1800 0000 0500 0000 1000 0000  ................
```

`af 1b b1 fa` en little-endian es `0xFAB11BAF`, la magia de `global-metadata.dat`. Después, `18 00 00 00` es la versión 24 y `05 00 00 00` el número de cadenas de este fichero de laboratorio.

Esa magia es lo primero que se busca al abrir un fichero de assets desconocido: si empieza por `AF 1B B1 FA`, es un `global-metadata.dat`; si no, no lo es.

Esa magia aparece también en los ficheros de metadatos de juegos comerciales, y por eso es un indicador que se busca con `grep -l` o con un editor hexadecimal al inventariar un directorio de assets.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué bytes tiene la magia en el fichero y a qué valor corresponde?</summary>

<code>af 1b b1 fa</code>, que corresponde a <code>0xFAB11BAF</code>.

</details>
## Paso 3 — La cabecera del laboratorio

```bash
python3 parse_metadata.py global-metadata.dat
```

**Antes de ejecutarlo.** El parser lee magia, versión, número de cadenas y offset de la tabla. ¿Cuántas cadenas hay y dónde empieza la tabla?

**Qué deberías ver.**

```text
magic=0xfab11baf version=24 cadenas=5 tabla_en=16
  0: Suma
  1: MainActivity
  2: sumaNativo
  3: valida
  4: calcularDano
```

Cinco cadenas, tabla en el offset 16. Cada cadena va precedida de su longitud en 4 bytes (`04 00 00 00` + `Suma`), y el parser valida que la longitud no supera 256 y que cabe en el fichero.

En un `global-metadata.dat` real la cabecera es mucho mayor: decenas de campos con offsets y contadores para literales de cadena, cadenas, tipos, métodos, campos, parámetros, genéricos, imágenes y tablas de rangos. El laboratorio guarda solo cuatro campos para que se vea la forma, y el parser no abre un fichero real.

Ese formato de longitud más bytes es exactamente el mismo que usa Unreal para sus `FString` y el que usan casi todos los contenedores binarios conocidos de este módulo del curso de reversing libre y gratuito escrito en castellano: leer una cadena es leer su longitud y luego copiar esos bytes. El parser de laboratorio lo hace con `struct.unpack_from` y comprueba que la longitud declarada no se sale del fichero.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántas cadenas declara la cabecera y en qué offset empieza la tabla?</summary>

Cinco cadenas; la tabla empieza en el offset 16.

</details>
## Paso 4 — Qué se recupera con los metadatos

```bash
python3 -c "
nombres = ['Suma', 'MainActivity', 'sumaNativo', 'valida', 'calcularDano']
for i, n in enumerate(nombres):
    print(f'{i}: {n}')"
```

**Antes de ejecutarlo.** Con los metadatos se conocen nombres de clases y métodos. ¿Qué falta para saber qué dirección ejecuta cada uno?

**Qué deberías ver.**

```text
0: Suma
1: MainActivity
2: sumaNativo
3: valida
4: calcularDano
```

Los metadatos dan los nombres de las clases y los métodos, pero no las direcciones de código. Para unir nombre y dirección hacen falta dos cosas más: la tabla de definiciones de métodos (que dice qué método tiene qué índice) y la tabla de registro de código (que dice en qué dirección está el código de cada método). Herramientas como Il2CppDumper (licencia PENDIENTE DE VERIFICAR) leen las dos y reconstruyen la correspondencia.

Con esa correspondencia en la mano, `libil2cpp.so` deja de ser código anónimo: se puede buscar `Suma::calcularDano`, ver su tamaño y seguir sus llamadas. Sin ella, solo hay direcciones y hay que deducir qué hace cada función leyendo el ensamblador.

Ese trabajo de unir nombre y dirección es justo el que hacen las herramientas libres de la comunidad, y es también el mismo que se puede hacer a mano en un build propio: buscar el índice del método en los metadatos, luego su dirección en la tabla de registro y poner un breakpoint allí.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos tablas, además de los nombres, hacen falta para unir nombre y dirección?</summary>

La tabla de definiciones de métodos y la de registro de código.

</details>
## Paso 5 — Código sin nombres, demostrado con `nm`

```bash
nm /workspace/tmp/calc_strip
nm -D /workspace/tmp/calc_strip | grep -c " T "
```

**Antes de ejecutarlo.** `calc` se compiló con símbolos y luego se le pasó `strip`. ¿Qué queda?

**Qué deberías ver.**

```text
nm: /workspace/tmp/calc_strip: no symbols
0
```

Sin tabla de símbolos, `nm` no encuentra absolutamente nada y `nm -D` no muestra ninguna función de texto. El binario sigue ejecutándose exactamente igual: los nombres solo servían al analista y al enlazador, no al procesador. Eso es exactamente lo que hace IL2CPP con el código C#: quitar los nombres del binario y dejarlos aparte.

La diferencia es que en un binario ELF los nombres se pueden recuperar a veces por otras vías (firmas, RTTI, cadenas), mientras que en IL2CPP los nombres están en un fichero aparte con formato propio que hay que parsear con calma.

Ese experimento con `calc` es sin duda la mejor forma de explicar IL2CPP sin Unity: el binario funciona sin nombres, y el analista es el que pierde contexto. Los metadatos son el fichero que devuelve ese contexto.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué un binario sin símbolos se ejecuta igual?</summary>

Porque los nombres solo los usan el enlazador y el analista, no la ejecución.

</details>
## Paso 6 — Ética y límites

```bash
python3 -c "print('solo builds propios: no se dumpean metadatos de juegos de terceros')"
```

**Antes de ejecutarlo.** ¿Sobre qué metadatos se practica?

**Qué deberías ver.**

```text
solo builds propios: no se dumpean metadatos de juegos de terceros
```

El laboratorio usa un `global-metadata.dat` generado por nosotros. Extraer metadatos de un juego ajeno para publicar nombres de métodos o hacer trampas en línea no es parte del curso. Un build propio con IL2CPP, o un proyecto open source bien elegido, da exactamente el mismo formato sin ningún problema legal.

Y aquí no hay `libil2cpp.so` real: no hay Unity instalado. Lo que se practica es la lectura de la cabecera y la idea de la correspondencia; el volcado completo de metadatos queda para quien tenga un build propio.

Esa limitación se dice en voz alta: este módulo enseña a leer la cabecera y a entender la correspondencia, no a volcar un juego. Quien tenga un build propio con IL2CPP puede continuar con las herramientas de la comunidad sobre su propio fichero.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué parte de IL2CPP se puede practicar en este contenedor y cuál no?</summary>

Se puede practicar la lectura de cabecera y cadenas; no el volcado completo, porque no hay &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;libil2cpp.so&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; real.

</details>
## Lo que acabas de aprender

IL2CPP convierte C# en C++ nativo y separa los nombres en `global-metadata.dat`, que empieza por `0xFAB11BAF`. Los metadatos dan nombres, pero para obtener direcciones hacen falta las tablas de definiciones de métodos y de registro de código. Sin nombres, el binario es código anónimo que se ejecuta igual.

El laboratorio reproduce la cabecera y la tabla de cadenas; un fichero real tiene muchas más tablas y el parser habría que ampliarlo para leerlas todas.

## Cómo se corrige

La lectura de la cabecera se corrige comprobando la magia antes que nada: si no es `0xFAB11BAF`, el fichero no es un `global-metadata.dat` y no tiene sentido seguir. Después se valida que la tabla de cadenas cae dentro del fichero y que cada longitud es razonable; sin esas comprobaciones, un fichero truncado o manipulado provoca excepciones.

El ejercicio de truncar a 20 bytes se corrige con la comprobación `p + 4 > len(d)` y con la de longitud: el parser debe decir «cadena truncada» o «longitud invalida», no un traceback. Y el de cambiar la magia se corrige con el mensaje que imprime el valor encontrado.

## Ejercicios

1. Añade una cadena a `hacer_metadata.py` y comprueba que el parser la lista.
2. Cambia la magia por otro valor y mira el mensaje del parser.
3. Trunca el fichero a 20 bytes y explica qué comprobación lo detecta.

## Para profundizar

- [Unity y AssetBundle](02-unity-assetbundle.md) y [Arquitectura de un motor](01-arquitectura-de-motor.md).
- [.NET y CIL](../05-lenguajes/03-dotnet-cil.md) para el bytecode de origen.
- Documentación comunitaria de IL2CPP (verificar licencia de cada fuente).

## Fuentes

- Salidas capturadas con Python 3.13, `xxd`, `nm` y `strip` sobre `labs/assets/` y `labs/calc/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
