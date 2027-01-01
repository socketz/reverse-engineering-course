# Anatomía de un módulo del kernel (LKM)

**Nivel:** avanzado · **Duración:** 3 h · **Prerrequisitos:** 01/05, 04/05, 04/08

```text
$ file hola.ko
hola.ko: ELF 64-bit LSB relocatable, x86-64, version 1 (SYSV), BuildID[sha1]=b6115efe69491ede670e5a96879b26b6752fe6ca, with debug_info, not stripped
$ modinfo hola.ko
filename:       /workspace/reverse-engineering-course/labs/kernel/hola.ko
description:    modulo de ejemplo del curso
author:         curso de reverse engineering
license:        GPL
depends:        
name:           hola
retpoline:      Y
vermagic:       6.12.107+deb13-amd64 SMP preempt mod_unload modversions
$ nm hola.ko | grep -E " (init_module|cleanup_module|__this_module)$"
0000000000000000 D __this_module
0000000000000010 T cleanup_module
0000000000000010 T init_module
```

Un módulo del kernel (LKM, *loadable kernel module*) es un ELF **relocatable** que se enlaza contra el kernel en tiempo de carga. Esta página compila uno propio (`labs/kernel/hola.c`), lo inspecciona con `file`, `modinfo`, `readelf` y `objdump`, y explica qué hace el kernel con él al cargarlo.

> **Aviso — carga no verificada en este contenedor.** El contenedor no tiene `CAP_SYS_MODULE` y sus cabeceras son 6.12 mientras el kernel en ejecución es 6.8: el módulo compila y se analiza, pero `insmod` se rechaza. La carga se hace en tu VM con cabeceras de tu kernel; los comandos van marcados como pendientes de verificar en tu máquina.

## Qué vas a saber hacer

- Compilar un módulo contra las cabeceras del kernel.
- Leer `modinfo` y explicar `vermagic`, `license` y `depends`.
- Distinguir `.init.text`, `.exit.text` y `.modinfo`.
- Entender por qué `hola_init` aparece como `init_module`.
- Leer las relocaciones de `printk` y del parámetro del módulo.

Un módulo no es un programa: no tiene `main`, no tiene `_start` y no se ejecuta por sí solo nunca: lo carga el kernel a petición del administrador del sistema. El kernel llama a su función de inicio cuando alguien lo carga y a la de salida cuando lo descarga; entre medias, el módulo solo existe como código cargado en memoria del kernel.

## Paso 1 — Compilar el módulo

```bash
cd labs/kernel
cat Makefile
make -s
ls -l hola.ko
file hola.ko
```

**Antes de ejecutarlo.** El Makefile usa `obj-m := hola.o` y `make -C $(KDIR) M=$(PWD) modules`. ¿Qué tipo de fichero esperas que salga?

**Qué deberías ver.**

```text
KDIR ?= /usr/src/linux-headers-6.12.107+deb13-amd64
PWD := $(shell pwd)
obj-m := hola.o

all:
	$(MAKE) -C $(KDIR) M=$(PWD) modules

clean:
	$(MAKE) -C $(KDIR) M=$(PWD) clean
-rw-r--r-- 1 root root 308040 Jan  1 22:17 hola.ko
hola.ko: ELF 64-bit LSB relocatable, x86-64, version 1 (SYSV), BuildID[sha1]=b6115efe69491ede670e5a96879b26b6752fe6ca, with debug_info, not stripped
```

Un ELF **relocatable** (no ejecutable, no shared object): tiene secciones y símbolos, pero las direcciones son relativas y las llamadas al kernel quedan como relocaciones. El kernel lo enlaza al cargarlo.

El tamaño (308 KB) es casi todo `debug_info`; el código real son 62 bytes en `.init.text` y 32 en `.exit.text`.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué tipo de ELF es un `.ko` y por qué no es un ejecutable?</summary>

Relocatable: sus direcciones son relativas y las llamadas al kernel son relocaciones que se resuelven al cargar.

</details>

## Paso 2 — `modinfo`

```bash
modinfo hola.ko
```

**Antes de ejecutarlo.** `modinfo` lee la sección `.modinfo`. ¿Qué campos esperas ver?

**Qué deberías ver.**

```text
filename:       /workspace/reverse-engineering-course/labs/kernel/hola.ko
description:    modulo de ejemplo del curso
author:         curso de reverse engineering
license:        GPL
depends:        
name:           hola
retpoline:      Y
vermagic:       6.12.107+deb13-amd64 SMP preempt mod_unload modversions
```

`vermagic` es la firma del kernel exacto para el que se compiló: versión exacta, SMP, preempt, `mod_unload` y `modversions`. El kernel compara esa cadena con la suya y rechaza el módulo si no coincide (`version magic ... should be ...`).

`license: GPL` no es decorativa: sin ella, el módulo no puede usar símbolos exportados solo para GPL, y el kernel lo marca como *tainted* en sus avisos.

`depends` vacío significa que no usa símbolos de otros módulos; `retpoline: Y` indica que se compiló con la mitigación de Spectre, que el compilador añade por defecto.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué comprueba el kernel con `vermagic` y qué pasa si no coincide?</summary>

Compara la cadena de versión del kernel; si no coincide, rechaza la carga con un error de &amp;amp;amp;amp;amp;amp;amp;lt;em&amp;amp;amp;amp;amp;amp;amp;gt;version magic&amp;amp;amp;amp;amp;amp;amp;lt;/em&amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

Ese `vermagic` es la primera defensa contra módulos ajenos: un binario compilado para 6.12 no carga en 6.8 aunque el código sea válido, porque las estructuras internas del kernel cambian de una versión a otra y un puntero mal interpretado es un fallo grave.

## Paso 3 — Las secciones que importan

```bash
readelf -SW hola.ko | grep -E "\.init\.text|\.exit\.text|\.modinfo|\.text "
```

**Antes de ejecutarlo.** El módulo tiene código de inicialización, código de salida y metadatos. ¿En qué secciones caen?

**Qué deberías ver.**

```text
  [ 1] .text             PROGBITS        0000000000000000 000040 000000 00  AX  0   0  1
  [ 2] .init.text        PROGBITS        0000000000000000 000040 00003e 00  AX  0   0 16
  [ 3] .rela.init.text   RELA            0000000000000000 028da8 000078 18   I 55   2  8
  [ 4] .exit.text        PROGBITS        0000000000000000 000080 000020 00  AX  0   0 16
  [ 5] .rela.exit.text   RELA            0000000000000000 028e20 000030 18   I 55   4  16
  [10] .modinfo          PROGBITS        0000000000000000 0000e3 0000ed 00   A  0   0  1
```

`.text` mide 0 bytes porque el módulo no tiene funciones comunes, solo el arranque, y `.init.text` mide `0x3e` (62 bytes) y `.exit.text` `0x20` (32 bytes). El código de inicialización se libera cuando el módulo termina de cargarse: el kernel puede reutilizar esa memoria. El de salida solo se usa al descargar.

`.modinfo` (`0xed` = 237 bytes) contiene las cadenas de `modinfo`; `.rela.init.text` y `.rela.exit.text` son las tablas de relocaciones de esas dos secciones, y son las que hacen que el módulo sea relocalizable.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el código de inicialización está en una sección aparte?</summary>

Porque el kernel libera esa memoria cuando el módulo ha terminado de inicializarse.

</details>

## Paso 4 — Los símbolos: `hola_init` es `init_module`

```bash
nm hola.ko | grep -E " (init_module|cleanup_module|__this_module)$"
nm hola.ko | grep -E "hola_(init|exit)"
```

**Antes de ejecutarlo.** En el fuente la función se llama `hola_init`. ¿Con qué nombre aparece en el `.ko`?

**Qué deberías ver.**

```text
0000000000000000 D __this_module
0000000000000010 T cleanup_module
0000000000000010 T init_module
0000000000000000 t __pfx_hola_init
0000000000000010 t hola_init
0000000000000010 t hola_exit
```

`module_init(hola_init)` genera un alias: la función queda como símbolo local `hola_init` y además como `init_module`, que es el nombre que el kernel busca. Lo mismo con `module_exit` y `cleanup_module`.

`__this_module` es la estructura que el kernel rellena con los metadatos del módulo al cargarlo; `__pfx_hola_init` es el prefijo de 16 `nop` que usa la mitigación de retpoline.

Ese alias es la razón por la que en un módulo real sin símbolos se busca `init_module` y no el nombre que tenía la función en el fuente.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué hace `module_init` con el nombre de la función?</summary>

Crea un alias con el nombre &amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;gt;init_module&amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;gt; que es el que el kernel busca al cargar.

</details>

## Paso 5 — El desensamblado y las relocaciones

```bash
objdump -dr -j .init.text hola.ko | sed -n '/<init_module>:/,/^$/p'
```

**Antes de ejecutarlo.** El bucle llama a `pr_info` y lee `veces`. ¿Cómo aparecen esa llamada y esa variable?

**Qué deberías ver.**

```text
0000000000000010 <init_module>:
  10:	f3 0f 1e fa         	endbr64
  14:	e8 00 00 00 00      	call   19 <init_module+0x9>
			15: R_X86_64_PLT32	__fentry__-0x4
  19:	53                  	push   %rbx
  1a:	31 db               	xor    %ebx,%ebx
  1c:	39 1d 00 00 00 00   	cmp    %ebx,0x0(%rip)        # 22 <init_module+0x12>
			1e: R_X86_64_PC32	.data-0x4
  22:	7e 12               	jle    36 <init_module+0x26>
  24:	ff c3               	inc    %ebx
  26:	48 c7 c7 00 00 00 00 	mov    $0x0,%rdi
			29: R_X86_64_32S	.rodata.str1.8
  2d:	89 de               	mov    %ebx,%esi
  2f:	e8 00 00 00 00      	call   34 <init_module+0x24>
			30: R_X86_64_PLT32	_printk-0x4
  34:	eb e6               	jmp    1c <init_module+0xc>
```

Las llamadas y las direcciones están a cero; debajo, `objdump` muestra la relocación que las rellenará: `R_X86_64_PLT32 _printk-0x4` para la llamada, `R_X86_64_PC32 .data-0x4` para `veces` y `R_X86_64_32S .rodata.str1.8` para la cadena del formato.

El bucle es `cmp` contra `veces`, `jle` para salir del bucle, `inc %ebx` y `jmp` de vuelta al `cmp`. `endbr64` al principio es la instrucción de aterrizaje indirecto que exige CET en este kernel, y `call __fentry__` es el gancho de `ftrace`: cada función del kernel empieza así para que se pueda trazar con ese mecanismo.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué es `R_X86_64_PLT32 _printk-0x4` y cuándo se rellena?</summary>

Es una relocación de llamada relativa a &amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;gt;_printk&amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;gt;; se rellena cuando el kernel enlaza el módulo.

</details>

## Paso 6 — Cargar en tu VM (pendiente de verificar aquí)

```bash
python3 -c "
print('sudo insmod hola.ko veces=3')
print('dmesg | tail -4')
print('lsmod | grep hola')
print('sudo rmmod hola')"
```

**Antes de ejecutarlo.** En una VM con las cabeceras de su kernel, `insmod` carga el módulo y `dmesg` muestra los mensajes de `pr_info`. ¿Qué deberías ver?

**Qué deberías ver.**

```text
sudo insmod hola.ko veces=3
dmesg | tail -4
lsmod | grep hola
sudo rmmod hola
```

En la VM: `dmesg` muestra tres líneas `hola desde el kernel: ronda 1`, `ronda 2`, `ronda 3`; `lsmod` lista `hola`; `rmmod` imprime `adios desde el kernel`. En este contenedor `insmod` falla por falta de `CAP_SYS_MODULE` y por `vermagic` distinto, y eso también es una lección: el kernel no carga lo que no reconoce y no da privilegios a quien no los tiene.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos cosas impiden cargar el módulo en este contenedor?</summary>

La falta de &amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;gt;CAP_SYS_MODULE&amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;gt; y un &amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;gt;vermagic&amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;gt; que no coincide con el kernel en ejecución.

</details>

## Lo que acabas de aprender

Un `.ko` es un ELF relocatable con secciones propias: `.init.text` (se libera al cargar), `.exit.text`, `.modinfo` (con `vermagic` y licencia) y relocaciones a símbolos del kernel como `_printk`. `module_init` renombra la función a `init_module`, que es lo que el kernel busca.

Y el análisis es el mismo que en un binario de usuario: secciones, símbolos, relocaciones y desensamblado; lo que cambia es quién enlaza y qué privilegios tiene el código resultante.

## Ejercicios

1. Cambia `veces` a `long` y mira cómo cambia el `cmp` del bucle.
2. Añade un segundo `module_param` de tipo `charp` y búscalo en `.modinfo`.
3. Compila con `KDIR` del kernel en ejecución de tu VM y compara `vermagic`.

## Para profundizar

- [PLT, GOT e IAT](../01-binarios/05-elf.md) y [protecciones](../04-sistemas-operativos/08-protecciones.md).
- Documentación del kernel sobre módulos (`Documentation/kbuild/modules.rst`).

## Fuentes

- Salidas capturadas con GCC 14.2.0, binutils 2.44, `kmod` y cabeceras de Linux 6.12.107 sobre `labs/kernel/hola.c`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
