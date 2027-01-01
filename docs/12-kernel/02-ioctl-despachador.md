# IOCTL: el despachador de un driver

**Nivel:** avanzado · **Duración:** 3 h · **Prerrequisitos:** 12/01, 01/06, 02/05

```text
$ gcc -O0 -o ioctl_demo ioctl_demo.c && ./ioctl_demo
leer  -> 8
datos -> AAAAAAAA
leer64-> -1
escrito 5 bytes: hola!AAA
escribir -> 0
raro  -> -3
$ x86_64-w64-mingw32-gcc -O0 -o ioctl_demo.exe ioctl_demo.c
$ x86_64-w64-mingw32-objdump -d ioctl_demo.exe | sed -n '/<despachar>:/,/^$/p' | head -9
00000001400014a4 <despachar>:
   1400014a4:	55                  	push   %rbp
   1400014a5:	48 89 e5            	mov    %rsp,%rbp
   1400014a8:	48 83 ec 20         	sub    $0x20,%rsp
   1400014ac:	48 89 4d 10         	mov    %rcx,0x10(%rbp)
   1400014b0:	48 8b 45 10         	mov    0x10(%rbp),%rax
   1400014b4:	8b 00               	mov    (%rax),%eax
   1400014b6:	3d 00 20 00 80      	cmp    $0x80002000,%eax
   1400014bb:	74 09               	je     1400014c6 <despachar+0x22>
```

Un driver no expone funciones: expone un **despachador** que recibe un código de control (`IOCTL`) y un buffer. Esta página compila ese despachador en `labs/kernel/ioctl_demo.c`, lo ejecuta como programa nativo y lo recompila como PE para leer el `switch` en el desensamblado —el mismo patrón que se ve en un `.sys` real—.

> **Aviso — es un análogo en modo usuario.** El contenedor no tiene WDK ni VM con Windows: el `.exe` es un ejecutable MinGW que imita la firma de un `IRP_MJ_DEVICE_CONTROL`, no un driver. El driver real (`IoDeviceControl`, `IRP`, `ProbeForRead`) se compila y se carga en tu VM con WDK y se marca como pendiente de verificar.

## Qué vas a saber hacer

- Calcular un `CTL_CODE` a mano y decodificar sus campos.
- Leer el `switch` de un despachador en el desensamblado.
- Explicar la relación entre `IOCTL`, `IRP_MJ_DEVICE_CONTROL` y el buffer.
- Reconocer la comprobación de longitud y el camino del error.
- Enumerar los fallos típicos: longitud, método de paso, permisos.

## Paso 1 — El código de control

```bash
cd labs/kernel
python3 -c "
LEER = (0x8000 << 16) | (0 << 14) | (0x800 << 2) | 0
ESC  = (0x8000 << 16) | (0 << 14) | (0x801 << 2) | 0
print(hex(LEER), hex(ESC))
print('disp', hex(LEER >> 16), 'acceso', (LEER >> 14) & 3, 'funcion', (LEER >> 2) & 0xfff, 'metodo', LEER & 3)"
```

**Antes de ejecutarlo.** El macro `CTL_CODE(dev, fn, method, access)` mete cuatro campos en 32 bits. ¿Qué valor sale para `IOCTL_LEER`?

**Qué deberías ver.**

```text
0x80002000 0x80002004
disp 0x8000 acceso 0 funcion 0x800 metodo 0
```

`0x80002000` es `IOCTL_LEER`: dispositivo `0x8000`, acceso 0 (cualquiera), función `0x800` y método 0 (`METHOD_BUFFERED`). El de escribir cambia solo la función (`0x801` → `0x80002004`).

Esos dos números son exactamente los que aparecerán en el `cmp` del desensamblado un par de pasos más abajo. En un driver real salen del macro `CTL_CODE` de `winioctl.h`; aquí están escritos a mano para ver la aritmética completa de los cuatro campos.

<details class="checkpoint">
<summary>Checkpoint: ¿Cómo se decodifica un `CTL_CODE` en sus cuatro campos?</summary>

<code>dispositivo = codigo &gt;&gt; 16</code>, <code>acceso = (codigo &gt;&gt; 14) &amp; 3</code>, <code>funcion = (codigo &gt;&gt; 2) &amp; 0xfff</code>, <code>metodo = codigo &amp; 3</code>.

</details>

## Paso 2 — Ejecutar el despachador

```bash
gcc -O0 -o ioctl_demo ioctl_demo.c && ./ioctl_demo
```

**Antes de ejecutarlo.** El programa prueba leer 8 bytes, leer 64 (mayor que el buffer de 16), escribir 5 y un código `0x1234`. ¿Qué devuelve cada caso?

**Qué deberías ver.**

```text
leer  -> 8
datos -> AAAAAAAA
leer64-> -1
escrito 5 bytes: hola!AAA
escribir -> 0
raro  -> -3
```

Ocho bytes rellenos de `0x41` (`AAAAAAAA`), el caso de 64 rechazado con `-1`, la escritura de `hola!` aceptada y el código desconocido con `-3`.

Ese `-1` es la comprobación de longitud del despachador: si `longitud > sizeof datos`, no copia nada. Sin ella, los 64 bytes desbordarían los 16 del buffer y escribirían en el resto de la estructura y de la pila.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué devuelve el despachador en un código desconocido y qué devuelve cuando la longitud no cabe?</summary>

<code>-3</code> en el desconocido y <code>-1</code> cuando la longitud no cabe.

</details>

## Paso 3 — El mismo código como PE

```bash
x86_64-w64-mingw32-gcc -O0 -o ioctl_demo.exe ioctl_demo.c
file ioctl_demo.exe
x86_64-w64-mingw32-objdump -p ioctl_demo.exe | grep -E "DLL Name" | head -3
```

**Antes de ejecutarlo.** Compilado con MinGW, el mismo fuente sale como PE. ¿De qué DLLs importa?

**Qué deberías ver.**

```text
ioctl_demo.exe: PE32+ executable for Windows 5.02 (console), x86-64, 18 sections
	DLL Name: KERNEL32.dll
	DLL Name: msvcrt.dll
```

Un ejecutable de consola que importa `KERNEL32.dll` y `msvcrt.dll`. Un driver real es también un PE, pero importa `ntoskrnl.exe` y que no usa la consola para nada en absoluto (y a veces `HAL.dll`) y no tiene subsistema de consola.

Esa diferencia de importaciones, que se ve con `objdump -p`, es la primera pista para distinguir un `.exe` de un `.sys` en un volcado de memoria o en un listado de `objdump -p`: el `.sys` arrastra `ntoskrnl.exe` y sus secciones `.text`/`.data` sin `msvcrt`.

<details class="checkpoint">
<summary>Checkpoint: ¿Cómo se distingue un `.sys` de un `.exe` por sus importaciones?</summary>

El &amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;gt;.sys&amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;gt; importa &amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;gt;ntoskrnl.exe&amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;gt;; el &amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;gt;.exe&amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;gt; importa &amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;gt;KERNEL32.dll&amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;gt; y &amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;gt;msvcrt.dll&amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;gt;.

</details>

## Paso 4 — El `switch` en el desensamblado

```bash
x86_64-w64-mingw32-objdump -d ioctl_demo.exe | sed -n '/<despachar>:/,/^$/p' | sed -n '5,16p'
```

**Antes de ejecutarlo.** El `switch` tiene dos casos y un `default`. ¿En qué se convierte?

**Qué deberías ver.**

```text
  1400014b0:	48 8b 45 10          	mov    0x10(%rbp),%rax
  1400014b4:	8b 00                	mov    (%rax),%eax
  1400014b6:	3d 00 20 00 80       	cmp    $0x80002000,%eax
  1400014bb:	74 09                	je     1400014c6 <despachar+0x22>
  1400014bd:	3d 04 20 00 80       	cmp    $0x80002004,%eax
  1400014c2:	74 3f                	je     140001503 <despachar+0x5f>
  1400014c4:	eb 7a                	jmp    140001540 <despachar+0x9c>
  1400014c6:	48 8b 45 10          	mov    0x10(%rbp),%rax
  1400014ca:	8b 40 04             	mov    0x4(%rax),%eax
  1400014cd:	83 f8 10             	cmp    $0x10,%eax
  1400014d0:	76 07                	jbe    1400014d9 <despachar+0x35>
  1400014d2:	b8 ff ff ff ff       	mov    $0xffffffff,%eax
```

Dos `cmp` seguidos con `je`: si el código es `0x80002000` salta al caso de leer, si es `0x80002004` al de escribir, y si no, `jmp` al `default` que devuelve `-3`. En un driver con veinte IOCTL, el compilador cambia esa cadena por una tabla de saltos y el análisis consiste en leerla. No hay tabla de saltos porque solo hay dos casos.

En el caso de leer: carga `p->longitud` (`mov 0x4(%rax),%eax`), la compara con `0x10` y hace `jbe` para seguir; si es mayor, devuelve `0xffffffff`. Esa es la comprobación de longitud en ensamblador.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué instrucción implementa la comprobación de longitud en el caso de leer?</summary>

<code>cmp $0x10,%eax</code> seguido de <code>jbe</code>; si la longitud es mayor, devuelve <code>-1</code>.

</details>

Ese patrón de dos `cmp` es el que se busca al analizar un driver sin símbolos: se localizan los `cmp` con constantes `0x8xxxxxxx` y se numeran los casos. Cada constante es un IOCTL que el driver atiende.

## Paso 5 — Del IOCTL del usuario al IRP del kernel

```bash
python3 -c "
t = [('usuario', 'DeviceIoControl(h, 0x80002000, in, n, out, m)'),
     ('kernel',  'IRP_MJ_DEVICE_CONTROL -> IoDeviceControl(DeviceObject, Irp)'),
     ('buffer',  'METHOD_BUFFERED: entrada y salida en el mismo buffer de sistema'),
     ('receptor','el driver lee Parameters.DeviceIoControl.IoControlCode')]
for a, b in t: print(a, '->', b)"
```

**Antes de ejecutarlo.** En Windows, la llamada del usuario y la del kernel usan el mismo código de control. ¿Cómo llega?

**Qué deberías ver.**

```text
usuario -> DeviceIoControl(h, 0x80002000, in, n, out, m)
kernel -> IRP_MJ_DEVICE_CONTROL -> IoDeviceControl(DeviceObject, Irp)
buffer -> METHOD_BUFFERED: entrada y salida en el mismo buffer de sistema
receptor -> el driver lee Parameters.DeviceIoControl.IoControlCode
```

`DeviceIoControl` construye un IRP con `MajorFunction = IRP_MJ_DEVICE_CONTROL`; el administrador de E/S llama al despachador del driver, que lee el código en `Parameters.DeviceIoControl.IoControlCode` y decide. El buffer depende del método: `METHOD_BUFFERED` copia a memoria del kernel, `METHOD_NEITHER` pasa punteros del usuario y obliga a `ProbeForRead`/`ProbeForWrite`.

Esa es la equivalencia exacta con el LKM de 12/01: en Linux, un `ioctl` llega a `unlocked_ioctl` del `file_operations`; en Windows, al `IRP_MJ_DEVICE_CONTROL` del `DRIVER_OBJECT`. El `switch` es el mismo.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué campo del IRP lleva el código de control y quién lo lee?</summary>

<code>Parameters.DeviceIoControl.IoControlCode</code>, y lo lee el despachador del driver.

</details>

## Paso 6 — Los fallos típicos de un despachador

```bash
python3 -c "
for x in ['no comprobar la longitud del buffer de entrada',
          'usar METHOD_NEITHER sin ProbeForRead/ProbeForWrite',
          'confiar en el puntero de usuario',
          'no validar el codigo (default que hace algo raro)',
          'permisos: cualquier usuario puede abrir el dispositivo']:
    print('-', x)"
```

**Antes de ejecutarlo.** ¿Qué errores convierten un despachador en una vulnerabilidad?

**Qué deberías ver.**

```text
- no comprobar la longitud del buffer de entrada
- usar METHOD_NEITHER sin ProbeForRead/ProbeForWrite
- confiar en el puntero de usuario
- no validar el codigo (default que hace algo raro)
- permisos: cualquier usuario puede abrir el dispositivo
```

Sin comprobación de longitud, un `DeviceIoControl` con un buffer de 4096 y un campo que dice 4096 desborda el buffer de 16 del driver y pisa lo que haya detrás en memoria del kernel. Sin `ProbeForRead`, un puntero de usuario puede apuntar a memoria no válida o cambiar durante la copia. Y sin control de acceso al dispositivo, cualquier usuario alcanza el despachador.

En el código de esta página la comprobación de longitud está; el análogo de `ProbeForRead` no existe porque no hay memoria de usuario que sondear ni privilegio de anillo 0.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos protecciones añadiría a este despachador para convertirlo en un driver real?</summary>

Validar el tamaño con &amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;gt;ProbeForRead&amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;gt;/&amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;gt;ProbeForWrite&amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;gt; y restringir el acceso al dispositivo.

</details>

## Lo que acabas de aprender

Un driver expone un despachador que compara códigos de control y valida el buffer antes de copiar. El `CTL_CODE` codifica dispositivo, acceso, función y método; el `switch` se lee en el desensamblado como una cadena de `cmp`/`je` y la comprobación de longitud como un `cmp`/`jbe`.

Y la diferencia entre un `.exe` y un `.sys` está en las importaciones que arrastran y también en quién los carga y cuándo.

## Ejercicios

1. Añade `IOCTL_BORRAR` con función `0x802` y comprueba los dos `cmp` del PE.
2. Quita la comprobación de longitud y describe qué ocurre con 64.
3. Escribe el mismo despachador para Linux con `file_operations` y `unlocked_ioctl`.

## Para profundizar

- [Anatomía de un módulo del kernel](01-anatomia-lkm.md) y [el formato PE](../01-binarios/06-pe.md).
- Documentación de `CTL_CODE`, `IRP_MJ_DEVICE_CONTROL` y `DeviceIoControl`.

## Fuentes

- Salidas capturadas con GCC 14.2.0, MinGW-w64 12.0.0 y binutils 2.44 sobre `labs/kernel/ioctl_demo.c`.
- El modelo IRP/IOCTL corresponde a la documentación pública de WDM; la ejecución en un controlador real queda pendiente de verificar en VM con WDK.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
