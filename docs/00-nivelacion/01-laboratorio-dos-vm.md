# El laboratorio: dos VM, red aislada y snapshot

**Nivel:** principiante · **Duración:** 3 h · **Prerrequisitos:** ninguno

```text
$ uname -a
Linux cab496376509 6.8.0-155-generic #155-Ubuntu SMP PREEMPT_DYNAMIC Wed Dec  2 12:32:28 UTC 2026 x86_64 GNU/Linux
$ nproc
4
$ free -g | sed -n '2p'
Mem:               7           2           0           0           5           5
$ grep CapEff /proc/self/status
CapEff:	00000000000000cb
$ sha256sum /bin/ls | cut -c1-16
833d6f9cf3ede222
```

Antes de analizar un binario hay que tener un sitio donde hacerlo sin romper nada y sin exponerse a una denuncia. Esta página monta ese sitio: dos máquinas virtuales aisladas, con snapshots y con un registro mínimo de lo que se hace. Todos los comandos de verificación se han ejecutado en un contenedor Linux equivalente; lo que pide una VM de verdad se marca como pendiente de verificar en tu anfitrión.

## Qué vas a saber hacer

- Comprobar si tu anfitrión puede virtualizar.
- Distinguir qué te da un contenedor y qué no.
- Aislar la red de cada VM y verificar el aislamiento.
- Tomar snapshots y hashes que hagan reproducible un análisis.
- Guardar un `entorno.txt` que diga con qué herramientas trabajaste.

## Paso 1 — ¿Puede tu anfitrión virtualizar?

```bash
grep -cE 'vmx|svm' /proc/cpuinfo
nproc
free -g | sed -n '2p'
```

**Antes de ejecutarlo.** `vmx` es la extensión de Intel y `svm` la de AMD. ¿Qué tiene tu máquina?

**Qué deberías ver.**

```text
0
4
Mem:               7           2           0           0           5           5
```

En este contenedor: cero. No ve las extensiones porque no le exponen `/dev/kvm` ni los flags del anfitrión. En un anfitrión con virtualización activada y expuesta verías un número mayor que cero, 2 vCPU y 4 GB de RAM o más.

Con 4 vCPU y 7 GB se puede compilar y analizar sin problema; para levantar dos VM a la vez (una Linux y una Windows) hacen falta unos 16 GB. Con 8 GB se trabaja con una encendida cada vez.

Si `grep` da cero en tu anfitrión, entra en la BIOS o UEFI y activa *Intel VT-x* o *AMD-V*; sin eso VirtualBox no arranca VM de 64 bits.

Esa comprobación es lo primero en cualquier máquina nueva: si no hay virtualización, no hay laboratorio, y descubrirlo después de descargar dos ISO es perder media tarde.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué comprueba <code>grep -cE &#x27;vmx|svm&#x27; /proc/cpuinfo</code> y para qué sirve?</summary>

Cuenta los procesadores con extensión de virtualización (Intel <code>vmx</code> o AMD <code>svm</code>); sin ella no arrancan VM de 64 bits.

</details>

## Paso 2 — Qué te da un contenedor y qué no

```bash
uname -a
id -u
cat /proc/self/status | grep CapEff
```

**Antes de ejecutarlo.** `id -u` a 0 no siempre significa privilegios de administrador. ¿Qué capacidades tiene este proceso?

**Qué deberías ver.**

```text
Linux cab496376509 6.8.0-155-generic #155-Ubuntu SMP PREEMPT_DYNAMIC Wed Dec  2 12:32:28 UTC 2026 x86_64 GNU/Linux
0
CapEff:	00000000000000cb
```

`uname -a` da el kernel, la arquitectura y el hostname del contenedor. `id -u` da 0 (root). Pero `CapEff` es `0xcb`: solo incluye `chown`, `dac_override`, `fowner`, `setgid` y `setuid`. No hay `CAP_SYS_MODULE`, ni `CAP_SYS_PTRACE`, ni `CAP_BPF`, ni `CAP_SYS_ADMIN`.

Esa diferencia entre ser root y tener capacidades es la primera lección del laboratorio: **el `uid` no es la capacidad**. Un root sin esas capacidades no puede cargar módulos del kernel ni depurar procesos ajenos.

Ese es el límite real de este contenedor: las páginas del curso se verifican aquí todo lo que se puede (binarios propios, `gdb` sobre procesos hijos, `objdump`, `strace`, QEMU de usuario) y lo que pregunta por VM o por módulos del kernel se marca como pendiente de verificar en tu máquina.

Por eso el curso separa lo que se verifica en el contenedor de lo que pide tu VM: no es una limitación del método, es una limitación del entorno donde se escribe.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué capacidades faltan en <code>0xcb</code> y qué dos laboratorios del curso dependen de ellas?</summary>

Faltan <code>CAP_SYS_MODULE</code>, <code>CAP_SYS_PTRACE</code>, <code>CAP_BPF</code> y <code>CAP_SYS_ADMIN</code>; dependen de ellas el módulo 12 (kernel) y la depuración de procesos ajenos del módulo 09.

</details>

## Paso 3 — El aislamiento de red

```bash
ip -br -4 a
python3 -c "
print('en VM-A: ping 192.168.56.2  -> responde')
print('en VM-A: ping 8.8.8.8      -> no responde')"
```

**Antes de ejecutarlo.** En este contenedor hay una interfaz de bucle y una `eth0` con IP. ¿Qué esperarías en la VM aislada?

**Qué deberías ver.**

```text
lo               UNKNOWN        127.0.0.1/8
eth0@if25        UP             172.17.0.3/16
en VM-A: ping 192.168.56.2  -> responde
en VM-A: ping 8.8.8.8      -> no responde
```

El contenedor tiene salida por `eth0` y eso es lo contrario de lo que se quiere en un laboratorio de malware. En tu anfitrión, el adaptador de cada VM debe ser **solo-anfitrión** (VirtualBox: `vboxnet0`, 192.168.56.1/24, DHCP activado): las dos VM se ven entre sí y no salen a Internet.

Las dos líneas de `print` no se han podido ejecutar aquí porque este contenedor no tiene la red de tu VM; la parte que se te pide en tu máquina es esa prueba: `ping` al otro cliente responde y `ping 8.8.8.8` no.

Si necesitas Internet para instalar paquetes, añade un segundo adaptador NAT **temporal**, instala lo que falte y quítalo antes de cualquier análisis con código desconocido.

> **Aviso — una muestra se escapa por las carpetas compartidas.** Desactiva en ambas VM las carpetas compartidas, el portapapeles bidireccional y arrastrar y soltar. Una muestra binaria no se ejecuta «un rato» en el anfitrión.

Esa prueba de `ping` se hace dos veces en cada VM y se anota el resultado: la primera confirma que las VM se ven; la segunda, que no hay salida. Si `ping 8.8.8.8` responde, el adaptador NAT sigue conectado.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dirección IP tiene <code>vboxnet0</code> y para qué se usa?</summary>

<code>192.168.56.1</code>; es la puerta de enlace de la red solo-anfitrión y no enruta hacia Internet.

</details>

## Paso 4 — Snapshots y cadena de custodia

```bash
sha256sum /bin/ls | cut -c1-16
cp /bin/ls /workspace/tmp/ls_copia
printf 'X' >> /workspace/tmp/ls_copia
sha256sum /bin/ls /workspace/tmp/ls_copia | cut -c1-16
```

**Antes de ejecutarlo.** Copia el binario y le añade un byte al final. ¿Cambia el hash? ¿Cambia el tamaño?

**Qué deberías ver.**

```text
833d6f9cf3ede222
833d6f9cf3ede222
7a5991adce0e08c4
```

El original y la copia tienen el mismo hash (`833d6f9c…`); tras añadir un byte, el hash cambia (`7a5991ad…`). Ese es el uso de la regla «hash primero»: `sha256sum binario > binario.sha256` antes de tocarlo y en cada paso de la cadena.

El tamaño apenas cambia (156 KB, el mismo bloque), y por eso el hash es la única forma barata de detectar una modificación de un solo byte.

Las reglas de snapshots, sin excepciones y sin saltarse ninguna: `base-limpia` antes de instalar nada; un snapshot por módulo; `pre-ejecucion` antes de algo desconocido; y si algo sale mal se revierte, no se «limpia».

Esa regla de un byte es la razón por la que el hash va antes y después de cada manipulación del binario: el tamaño no cambia, el hash sí, y el informe lo tenía que advertir.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué un cambio de un byte obliga a recalcular el hash?</summary>

Porque el hash depende de todos los bytes del fichero; el tamaño no.

</details>

## Paso 5 — Verificar la toolchain

```bash
mkdir -p lab/00
{ uname -a; gcc --version | head -1; gdb --version | head -1;
  which qemu-riscv64 python3; } > lab/00/entorno.txt
cat lab/00/entorno.txt
```

**Antes de ejecutarlo.** El fichero `entorno.txt` es la ficha del laboratorio. ¿Qué debe contener?

**Qué deberías ver.**

```text
Linux cab496376509 6.8.0-155-generic #155-Ubuntu SMP PREEMPT_DYNAMIC Wed Dec  2 12:32:28 UTC 2026 x86_64 GNU/Linux
gcc (Debian 14.2.0-19) 14.2.0
GNU gdb (Debian 16.3-2) 16.3
/usr/bin/qemu-riscv64
/usr/local/bin/python3
```

Kernel, compilador, depurador y las rutas absolutas de las herramientas emuladas. Guardar esa salida en `lab/00/entorno.txt` es lo que permite decir después «esto lo verifiqué con GCC 14.2 y GDB 16.3», en lugar de «creo que funcionaba».

En la VM de Windows el comando equivalente es `cl`, `winver` y `winget list`; en la de Linux, esta misma orden.

El fichero de entorno se guarda junto a las notas del módulo, no en la carpeta del proyecto ni en el escritorio: es una foto de la máquina, no un resultado del análisis.

<details class="checkpoint">
<summary>Checkpoint: ¿Para qué sirve guardar <code>entorno.txt</code> junto al informe?</summary>

Para saber con qué herramientas exactas se verificó cada resultado.

</details>

El módulo 00 se puede hacer entero en una sola tarde entera, pero conviene no saltarse el detalle de comprobar cada cosa: una VM que sale a Internet o un snapshot que no se toma son fallos que cuestan mucho más caro de verdad mucho más tarde.

## Lo que acabas de aprender

Un laboratorio de reversing son dos VM con red solo-anfitrión y sin carpetas compartidas, snapshots antes de cada cambio y por lo menos un hash por artefacto analizado. El `uid` no da capacidades, el aislamiento se verifica con `ping` y el entorno se guarda en un fichero.

Con eso se puede empezar a analizar sin arriesgar el anfitrión ni exponerse legalmente, que es exactamente lo que pide el módulo 00.

## Cómo se corrige

El laboratorio se da por bueno si se marcan las cinco casillas: virtualización activa en el anfitrión, dos VM con adaptador solo-anfitrión, `ping` que responde entre ellas y no hacia fuera, snapshot `base-limpia` tomado, y `entorno.txt` guardado con la salida de las herramientas.

Si el `ping` externo responde, no pasa nada irreparable y se corrige en un minuto: se desconecta el adaptador NAT, se comprueba otra vez y se toma un snapshot nuevo. El fallo aquí es de configuración, no de análisis.

## Ejercicios

1. Ejecuta `grep -cE 'vmx|svm' /proc/cpuinfo` en tu anfitrión y anota el resultado.
2. Comprueba con `ping` el aislamiento de tu VM-A: debe responder a `192.168.56.2` y no a `8.8.8.8`.
3. Toma `base-limpia`, rompe algo a propósito y revierte.

## Para profundizar

- [Marco legal](../anexos/marco-legal.md) y [uso ético](../anexos/uso-etico.md).
- [Cómo usar el curso](../como-usar.md).

## Fuentes

- Salidas capturadas en un contenedor Debian 13 con kernel 6.8.0-155-generic, GCC 14.2.0, GDB 16.3 y QEMU 10.0.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
