# Rootkits y detección: módulos ocultos

**Nivel:** avanzado · **Duración:** 3 h · **Prerrequisitos:** 12/01, 10/01, 10/05

```text
$ python3 modulos.py
en /proc/modules: 86 en /sys/module/*/sections: 86
ocultos: 0 []
sin directorio: 0 []
$ grep -v "^bluetooth " /proc/modules > /workspace/tmp/proc_oculto.txt
$ python3 modulos.py /workspace/tmp/proc_oculto.txt
en /proc/modules: 85 en /sys/module/*/sections: 86
ocultos: 1 ['bluetooth']
sin directorio: 0 []
$ head -2 /proc/modules
cpuid 12288 0 - Live 0x0000000000000000
tls 155648 0 - Live 0x0000000000000000
```

Un rootkit de kernel no se instala en un servicio del sistema: **miente a las herramientas del sistema**. Este laboratorio compara dos vistas del mismo hecho —la lista que publica `/proc/modules` y los directorios de `/sys/module`— y muestra cómo se detecta una discrepancia. No hay rootkit real ni se instala nada: se simula ocultando una línea de la lista y se comprueba que la otra vista lo delata.

## Qué vas a saber hacer

- Leer los campos de `/proc/modules`.
- Comparar dos vistas del kernel y detectar discrepancias.
- Explicar qué vista puede falsificar un rootkit de kernel y cuál no.
- Interpretar el valor de `/proc/sys/kernel/tainted`.
- Enumerar las defensas fuera del kernel.

## Paso 1 — La vista de `/proc/modules`

```bash
cd labs/kernel
head -3 /proc/modules
wc -l /proc/modules
cat /proc/sys/kernel/kptr_restrict
```

**Antes de ejecutarlo.** `/proc/modules` lista un módulo por línea con su tamaño, referencias, dependencias, estado y dirección. ¿Qué dirección se muestra?

**Qué deberías ver.**

```text
cpuid 12288 0 - Live 0x0000000000000000
tls 155648 0 - Live 0x0000000000000000
bluetooth 1056768 0 - Live 0x0000000000000000
86
1
```

Ochenta y seis líneas. La dirección es `0x0000000000000000` porque `kptr_restrict` vale 1: el kernel oculta las direcciones a los procesos sin privilegios. El campo `-` sin dependencias y `Live` como estado son los valores habituales.

Esa lista la construye el propio kernel a partir de su estructura de módulos en memoria; por eso un rootkit la falsifica cambiando esa estructura, no editando el fichero.

Esa lista es la vista oficial y, como toda vista oficial, es también la que un atacante falsifica primero: los rootkits de kernel enganchan la lectura de `/proc/modules` para que su propio nombre no aparezca.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué significa que la dirección aparezca a cero y qué control lo decide?</summary>

Que el kernel oculta las direcciones; lo decide &amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;gt;kptr_restrict&amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;gt;.

</details>

## Paso 2 — La segunda vista

```bash
python3 modulos.py
ls -d /sys/module/*/sections 2>/dev/null | wc -l
```

**Antes de ejecutarlo.** `/sys/module` tiene un directorio por módulo, pero muchos son código compilado dentro del kernel. ¿Cuáles corresponden a un módulo cargable?

**Qué deberías ver.**

```text
en /proc/modules: 86 en /sys/module/*/sections: 86
ocultos: 0 []
sin directorio: 0 []
86
```

Los que tienen subdirectorio `sections` son los módulos cargables: el kernel crea ese directorio solo al cargar un módulo y lo quita al descargarlo. Los dos recuentos coinciden: 86 y 86.

Esa coincidencia es la línea base de este sistema. Cualquier diferencia entre las dos vistas, por pequeña que sea, es una anomalía que hay que explicar antes de dar el sistema por bueno del todo.

Esa segunda vista la llena `sysfs` a partir de los objetos que el kernel crea al cargar cada módulo, y por eso no depende del código que genera la lista de `/proc/modules`: son dos caminos distintos dentro del kernel y por eso se comparan siempre de verdad.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué se filtran los directorios de `/sys/module` por la presencia de `sections`?</summary>

Porque &amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;gt;sections&amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;gt; solo existe mientras el módulo está cargado.

</details>

## Paso 3 — Simular un módulo oculto

```bash
grep -v "^bluetooth " /proc/modules > /workspace/tmp/proc_oculto.txt
python3 modulos.py /workspace/tmp/proc_oculto.txt
```

**Antes de ejecutarlo.** El fichero simula un rootkit que borra `bluetooth` de `/proc/modules`. ¿Qué debería ver el detector?

**Qué deberías ver.**

```text
en /proc/modules: 85 en /sys/module/*/sections: 86
ocultos: 1 ['bluetooth']
sin directorio: 0 []
```

`ocultos: 1 ['bluetooth']`: el módulo existe en `/sys` y no en `/proc`. Esa es la firma clásica de un rootkit que engancha la lectura de `/proc/modules` para quitar su nombre.

En un sistema real, el ataque es más fino: el módulo se filtra a sí mismo en la lista (la propia estructura `list_head`), no cambia un fichero. El detector ve lo mismo: una entrada en `/sys` sin pareja en `/proc`.

Ese es el método de trabajo real: no buscar el rootkit por su nombre, sino buscar la discrepancia entre vistas. Un módulo que existe en una vista y no en la otra es una anomalía objetiva y fácilmente comprobable, y desde ahí se investiga.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué significa `ocultos: 1` y por qué delata a un rootkit?</summary>

Que un módulo está en &amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;gt;/sys&amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;gt; y no en &amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;gt;/proc&amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;gt;: la lista que debería mostrarlo ha sido manipulada.

</details>

## Paso 4 — La vista que falta

```bash
python3 -c "
from modulos import visibles_de_proc, visibles_de_sys, comparar
p = visibles_de_proc()
s = visibles_de_sys()
ocultos, fantasma = comparar(p, s)
print('ocultos', len(ocultos), 'fantasma', len(fantasma))
print('ejemplo', next(iter(p)))"
```

**Antes de ejecutarlo.** `comparar()` devuelve dos conjuntos: módulos en `/sys` que no están en `/proc` y al revés. ¿Puede darse el segundo caso?

**Qué deberías ver.**

```text
ocultos 0 fantasma 0
ejemplo cpuid
```

Los dos vacíos en un sistema limpio. `fantasma` (en `/proc` y no en `/sys`) sería un módulo que el kernel cree cargado pero cuyo directorio falta; puede pasar por una carrera durante la carga o por un borrado del directorio, y no es la firma de un rootkit.

La comparación funciona porque son dos fuentes distintas: una la genera el kernel a partir de su lista de módulos y la otra la gestiona el subsistema `sysfs`.

Ese `fantasma` sirve para descartar falsos positivos y para no confundir una carrera con un ataque: un módulo que el kernel tiene en su lista pero cuyo directorio no existe se explica por una carrera de carga, no por un ocultamiento.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué significa `fantasma` y por qué no es la firma de un rootkit?</summary>

Un módulo en &amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;gt;/proc&amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;gt; sin directorio en &amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;gt;/sys&amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;gt;; puede ser una carrera o una manipulación de &amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;gt;sysfs&amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;gt;, no la firma clásica.

</details>

En un sistema real se añade una tercera vista: el volcado de memoria del kernel o las direcciones de los módulos cuando `kptr_restrict` lo permite. Con dos vistas ya se detecta lo básico; con tres se puede triangular cuál de ellas miente.

## Paso 5 — El taint del kernel

```bash
cat /proc/sys/kernel/tainted
python3 -c "
bits = {0:'modulo propietario',1:'forzado (insmod -f)',2:'SMP no soportado',9:'staging',12:'oops'}
v = 4097
print('tainted', v, [b for b in bits if v & (1<<b)])"
```

**Antes de ejecutarlo.** `tainted` es una máscara de bits que el kernel activa cuando carga algo que no debería. ¿Qué bits tiene el valor 4097?

**Qué deberías ver.**

```text
0
tainted 4097 [0, 12]
```

El sistema está en `0` (sin taint). El valor simulado 4097 = 1 + 4096 enciende el bit 0 (módulo con licencia propietaria) y el 12 (kernel que ya ha pasado por un oops).

Cargar un módulo propio con licencia no GPL marca el bit 0; un módulo que provoca un fallo deja el 12. Esa bandera no impide el ataque, pero avisa de que el kernel ya no es el de serie.

Ese contador de taint se consulta sin ningún privilegio y se registra en los sistemas de monitorización; un salto de 0 a 1 en un servidor que no cambió nada merece una revisión.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos bits enciende el valor 4097 y qué significa cada uno?</summary>

El bit 0 (módulo propietario) y el 12 (oops previo).

</details>

## Paso 6 — Los límites de esta detección

```bash
python3 -c "
for x in ['un rootkit de kernel puede falsificar /proc y /sys',
          'detectar desde otro nivel: hipervisor, eBPF, otro host',
          'comparar con la linea base de modulos conocidos',
          'registrar el taint y los cambios de modulos en el tiempo']:
    print('-', x)"
```

**Antes de ejecutarlo.** Si el rootkit corre en anillo 0, ¿qué puede ver el detector que corre en anillo 3?

**Qué deberías ver.**

```text
- un rootkit de kernel puede falsificar /proc y /sys
- detectar desde otro nivel: hipervisor, eBPF, otro host
- comparar con la linea base de modulos conocidos
- registrar el taint y los cambios de modulos en el tiempo
```

Un rootkit en modo kernel puede enganchar tanto `/proc/modules` como el subsistema que llena `/sys/module/*/sections`: las dos vistas son suyas. Por eso la detección seria se hace desde fuera —hipervisor, otro host, un sensor eBPF en el propio kernel con verificación— o comparando contra una línea base exterior.

Lo que este laboratorio enseña es el método, no la herramienta: buscar discrepancias entre vistas independientes en lugar de confiar en una sola.

Esa jerarquía de confianza es la idea que queda: el kernel no se puede auditar desde sí mismo con garantías, porque el auditor vive dentro del auditado.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué comparar dos vistas del kernel no basta contra un rootkit?</summary>

Porque el rootkit controla las dos fuentes; hay que mirar desde fuera o contra una línea base externa.

</details>

## Lo que acabas de aprender

Un rootkit de kernel se esconde de las herramientas del sistema falsificando la lista de módulos que esas herramientas leen. Comparar `/proc/modules` con `/sys/module/*/sections` (86 y 86 en este sistema) delata esa falsificación; `tainted` avisa de módulos propietarios y fallos previos; y la defensa real está fuera del kernel o en una línea base externa.

## Cómo se corrige

El detector se prueba con tres casos: sistema limpio (0 ocultos, 0 fantasma), una línea filtrada (1 oculto) y un módulo inventado en `/proc` (1 fantasma). Si los tres dan lo esperado, la comparación está bien.

Si el detector no ve nada en un sistema sospechoso, hay que sospechar del propio detector: puede estar leyendo una vista ya manipulada o estar usando la misma fuente que el rootkit.

## Ejercicios

1. Filtra otros dos módulos del fichero de `/proc/modules` y comprueba que el detector los lista.
2. Añade al detector una comprobación de módulos nuevos frente a una línea base guardada.
3. Explica qué vería el detector si el rootkit borra también el directorio de `/sys`.

## Para profundizar

- [Anatomía de un módulo del kernel](01-anatomia-lkm.md) y [despachador de IOCTL](02-ioctl-despachador.md).
- [User vs kernel](../10-integridad/01-user-vs-kernel.md) y [evasiones](../10-integridad/05-evasiones-y-deteccion.md).

## Fuentes

- Salidas capturadas con Python 3.13 sobre `/proc/modules`, `/sys/module` y `labs/kernel/modulos.py`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
