# Ejercicios del módulo 12: cinco verificaciones sobre kernel

**Nivel:** avanzado · **Duración:** 2 h · **Prerrequisitos:** 12/01 a 12/04

```text
$ nm hola.ko | grep -E " T (init_module|cleanup_module)$"
0000000000000010 T cleanup_module
0000000000000010 T init_module
$ modinfo hola.ko | grep vermagic
vermagic:       6.12.107+deb13-amd64 SMP preempt mod_unload modversions 
$ python3 -c "print(hex((0x8000<<16)|(0x800<<2)))"
0x80002000
$ python3 modulos.py /workspace/tmp/proc_oculto.txt | sed -n 1,2p
en /proc/modules: 85 en /sys/module/*/sections: 86
ocultos: 1 ['bluetooth']
$ llvm-readelf -S bpf_demo.o | grep " socket"
  [ 3] socket            PROGBITS        0000000000000000 000040 000090 00  AX  0   0  8
```

Cerrar el módulo es hacer cinco cuentas con los artefactos ya compilados en las páginas anteriores: los alias de `hola.ko`, su `vermagic`, la aritmética de un `CTL_CODE`, la comparación de vistas de módulos y el tamaño de un programa BPF. Todas con salida real de este contenedor, y todas reproducibles en una VM propia.

## Qué vas a saber hacer

- Leer los alias que crea `module_init` en un `.ko`.
- Interpretar el `vermagic` de un módulo.
- Calcular y decodificar un código de control.
- Comparar dos vistas del kernel para detectar un módulo oculto.
- Deducir el número de instrucciones de un objeto BPF por su tamaño.

## Paso 1 — Los alias de `hola.ko`

```bash
cd labs/kernel
nm hola.ko | grep -E " T (init_module|cleanup_module)$"
nm hola.ko | grep -E "hola_(init|exit)"
```

**Antes de ejecutarlo.** El fuente tiene `hola_init` y `hola_exit`. ¿Con qué nombres salen?

**Qué deberías ver.**

```text
0000000000000010 T cleanup_module
0000000000000010 T init_module
0000000000000000 t __pfx_hola_exit
0000000000000000 t __pfx_hola_init
0000000000000010 t hola_exit
0000000000000010 t hola_init
```

`init_module` y `cleanup_module` son globales (`T`) y apuntan al mismo offset que las funciones locales (`t`). `module_init` crea ese alias para que el kernel los encuentre por nombre.

Ese detalle explica por qué un módulo sin tabla de símbolos locales sigue teniendo esos dos símbolos globales y visibles: son el contrato de carga y descarga.

Esa doble pareja de símbolos se ve en cualquier `.ko`: los nombres locales son los del fuente y los globales son los alias que el kernel busca. Si un módulo aparece sin ellos, o está corrupto, o no se compiló como módulo.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué símbolos globales busca el kernel para cargar y descargar un módulo?</summary>

<code>init_module</code> y <code>cleanup_module</code>.

</details>

## Paso 2 — El `vermagic`

```bash
modinfo hola.ko | grep vermagic
```

**Antes de ejecutarlo.** La cadena tiene versión del kernel y varios indicadores. ¿Cuántos campos son?

**Qué deberías ver.**

```text
vermagic:       6.12.107+deb13-amd64 SMP preempt mod_unload modversions 
```

Cinco campos: versión exacta (`6.12.107+deb13-amd64`), `SMP`, `preempt`, `mod_unload` y `modversions`. El kernel compara la cadena entera con la suya; si cambia un indicador de compilación, no carga.

Esa comparación es también una defensa: un módulo de otra versión no puede escribir en las estructuras de esta sin provocar fallos.

Esa cadena no se adivina: sale del Makefile del kernel y cambia con la configuración. El campo `name` del `modinfo` es `hola`, igual que el del fichero sin extensión del fichero, como exige el cargador al buscar el símbolo por su nombre exacto del módulo cargado. Copiarla en un `if` del usuario es una forma rápida de saber si el módulo cargaría en el kernel actual.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué pasa si el módulo se compila sin `modversions` y el kernel lo tiene?</summary>

Que el kernel rechaza la carga: la cadena &amp;amp;amp;lt;code&amp;amp;amp;gt;vermagic&amp;amp;amp;lt;/code&amp;amp;amp;gt; no coincide.

</details>

## Paso 3 — El `CTL_CODE`

```bash
python3 -c "print(hex((0x8000<<16)|(0x800<<2)))"
x86_64-w64-mingw32-objdump -d ioctl_demo.exe | sed -n '/<despachar>:/,/^$/p' | grep "cmp.*0x80002000"
```

**Antes de ejecutarlo.** El macro desplaza el dispositivo 16 bits y la función 2. ¿Qué código sale?

**Qué deberías ver.**

```text
0x80002000
  1400014b6:	3d 00 20 00 80       	cmp    $0x80002000,%eax
```

El valor calculado coincide con el `cmp` del desensamblado. Ese es el puente entre el macro del fuente y el binario: el número que se calcula a mano es el que aparece en la comparación.

Si el `cmp` no aparece, el `switch` puede haberse convertido en una tabla de saltos o el IOCTL no se usa en esa función.

Ese número se calcula en el análisis para convertir un IOCTL desconocido en un caso identificable y con nombre: si se ve un `cmp` con una constante de la forma `0x80xxxxxx`, se decodifica con la misma aritmética y se sabe qué función del driver se llama.

<details class="checkpoint">
<summary>Checkpoint: ¿Cómo se comprueba que un `CTL_CODE` calculado a mano es el del binario?</summary>

Buscando el &amp;amp;amp;lt;code&amp;amp;amp;gt;cmp&amp;amp;amp;lt;/code&amp;amp;amp;gt; con esa constante en el desensamblado del despachador.

</details>

## Paso 4 — El módulo oculto

```bash
python3 modulos.py /workspace/tmp/proc_oculto.txt | sed -n 1,2p
```

**Antes de ejecutarlo.** El fichero es `/proc/modules` sin la línea de `bluetooth`. ¿Qué ve el detector?

**Qué deberías ver.**

```text
en /proc/modules: 85 en /sys/module/*/sections: 86
ocultos: 1 ['bluetooth']
```

85 frente a 86: falta un módulo en `/proc/modules` que `/sys/module/*/sections` sí tiene. El detector lo nombra y el analista puede investigar.

Esa es la firma de un rootkit que engancha la lectura de `/proc/modules`; el nombre del módulo oculto es lo primero que se busca en `/sys/module`.

Esa comparación se puede automatizar en un script que lea `/proc/modules` y el árbol de `/sys` y avise en cuanto las cifras difieran; el laboratorio lo hace con una función que compara dos conjuntos de nombres y tarda menos de un segundo.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos cifras se comparan y qué significa que no coincidan?</summary>

85 en &amp;amp;amp;lt;code&amp;amp;amp;gt;/proc/modules&amp;amp;amp;lt;/code&amp;amp;amp;gt; y 86 en &amp;amp;amp;lt;code&amp;amp;amp;gt;/sys/module/*/sections&amp;amp;amp;lt;/code&amp;amp;amp;gt;; falta un módulo en la lista de &amp;amp;amp;lt;code&amp;amp;amp;gt;/proc&amp;amp;amp;lt;/code&amp;amp;amp;gt;, que es la vista que se manipula.

</details>

## Paso 5 — Las instrucciones del filtro BPF

```bash
llvm-readelf -S bpf_demo.o | grep " socket"
python3 -c "print(0x90, 0x90//8)"
llvm-objdump -d --no-show-raw-insn bpf_demo.o | grep -cE "^ +[0-9a-f]+:"
```

**Antes de ejecutarlo.** La sección `socket` mide `0x90` bytes y cada instrucción BPF ocupa 8. ¿Cuántas son?

**Qué deberías ver.**

```text
  [ 3] socket            PROGBITS        0000000000000000 000040 000090 00  AX  0   0  8
144 18
17
```

`0x90` = 144 bytes y 144 / 8 = 18 posiciones de instrucción. El desensamblado muestra 17 líneas porque `r1 = 0x0 ll` ocupa dos posiciones (16 bytes), y la instrucción siguiente salta del 5 al 7. Esa cuenta sirve para presupuestar el verificador: los programas BPF tienen límite de instrucciones y de tamaño.

Y explica por qué el tamaño de un objeto BPF es un dato de análisis: uno de 10.000 instrucciones puede hacer cosas que uno de 18 no puede ni por asomo.

Ese dato de tamaño se lee también en la salida de `file` y en la cabecera del ELF: un objeto BPF pequeño se analiza a mano en minutos, uno grande pide herramientas.

<details class="checkpoint">
<summary>Checkpoint: ¿Cómo se calcula el número de instrucciones de un objeto BPF?</summary>

Tamaño de la sección dividido entre 8.

</details>

## Paso 6 — El taint

```bash
cat /proc/sys/kernel/tainted
python3 -c "
v = 4097
print([b for b in (0,1,2,9,12) if v & (1<<b)])"
```

**Antes de ejecutarlo.** El sistema está limpio; el valor 4097 es un ejemplo. ¿Qué bits enciende?

**Qué deberías ver.**

```text
0
[0, 12]
```

El sistema está en `0`. El ejemplo 4097 (`0x1001`) enciende el bit 0 (módulo con licencia propietaria) y el 12 (oops previo). Un `tainted` distinto de cero en un servidor que no debería haber cambiado es una señal para investigar su origen antes de hacer otra cosa.

Ese contador se lee sin privilegios y se guarda en los registros de monitorización; un salto del 0 a otro valor en un servidor que no cambió nada merece una revisión antes de seguir.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué bits enciende 4097 y qué significa el bit 0?</summary>

Los bits 0 y 12; el bit 0 indica un módulo con licencia propietaria.

</details>

## Antes de empezar

Las cinco pruebas usan artefactos que ya están en `labs/kernel/`: `hola.ko` compilado contra las cabeceras 6.12, `ioctl_demo.exe` compilado con MinGW y `bpf_demo.o` compilado con clang. Si se borraron con `make clean`, se regeneran con `make` y con los comandos de las páginas 12/01 y 12/04.

No hace falta ser root ni cargar nada: todo se responde leyendo ficheros y ejecutando programas en modo usuario. Esa es la parte del módulo que se puede practicar en cualquier contenedor, y la que se lleva a un análisis real como primer rastrillo antes de pedir una VM.

## Cómo se corrige cada prueba

Cada prueba tiene una salida literal: los alias en `0x10`, la cadena de `vermagic`, el `cmp` con `0x80002000`, la diferencia 85/86 y las 18 posiciones de instrucción. Si una cifra no coincide con la salida de la página, el artefacto está mal compilado o la cuenta está mal hecha.

Las pruebas que dependen del entorno —`vermagic`, número de módulos, taint— cambian en tu máquina; lo que no cambia es el método de comprobación ni la forma de anotar el resultado.

## Ejercicios propuestos

1. Compila `hola.ko` con `-DDEBUG` y compara el tamaño de `.init.text`.
2. Cambia el IOCTL de escribir a la función `0x802` y busca el nuevo `cmp`.
3. Filtra dos módulos del fichero y comprueba que el detector lista los dos.
4. Cuenta las instrucciones de un filtro BPF que devuelva siempre 1.

## Soluciones

1. `.init.text` crece con los `pr_debug`; se mide con `readelf -SW`.
2. `0x80002008`; el `cmp` aparece junto al de `0x80002000`.
3. El detector devuelve `ocultos: 2` con los dos nombres.
4. Un `mov r0, 1; exit` son dos instrucciones: 16 bytes.

## Lo que acabas de aprender

Las cinco pruebas son cinco miradas al mismo objeto: un artefacto que se ejecuta en el kernel. Los alias de `hola.ko` dicen cómo lo carga el kernel, el `vermagic` dice para qué kernel se compiló, el `CTL_CODE` dice qué interfaz expone, la comparación de vistas dice si alguien lo está escondiendo y el tamaño del objeto BPF dice cuánto código lleva.

Ninguna de las cinco requiere cargar nada en el kernel: se resuelven con `nm`, `modinfo`, aritmética, dos listados y `llvm-readelf`. Ese es el punto del módulo: analizar código privilegiado desde fuera.

## Para profundizar

- [Anatomía de un LKM](01-anatomia-lkm.md), [IOCTL](02-ioctl-despachador.md), [rootkits](03-rootkits-deteccion.md) y [eBPF](04-ebpf.md).
- Documentación del kernel sobre módulos y BPF.

## Fuentes

- Salidas capturadas con GCC 14.2.0, MinGW-w64 12.0.0, clang 19.1.7, LLVM 19 y binutils 2.44 sobre `labs/kernel/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
