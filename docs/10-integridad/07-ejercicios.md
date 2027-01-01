# Ejercicios del módulo 10: cinco cuentas sobre el detector

**Nivel:** avanzado · **Duración:** 2 h · **Prerrequisitos:** 10/01 a 10/06

```text
$ python3 evaluacion.py | tail -2
tp=4 fp=0 fn=0 tn=3
cobertura=1.00 falsos_positivos=0.00
$ python3 -c "print(hex(0x160), [b for b in (0x20,0x40,0x100,0x4000,0x8000) if 0x160 & b])"
0x160 [32, 64, 256]
$ python3 -c "print(hex(0xcb), [hex(b) for b in (1,2,4,8,16,32,64,128) if 0xcb & b])"
0xcb ['0x1', '0x2', '0x8', '0x40', '0x80']
```

Cerrar el módulo es hacer cuentas con lo construido a lo largo de todas las páginas anteriores del mismo módulo completo de integridad de sistemas y anti-cheat del curso entero de reversing libre y gratuito en castellano de hoy en día mismo: las métricas del detector, los bits de las mitigaciones del PE, las capacidades del proceso, el alcance de `ptrace` y la secuencia del heartbeat. Cinco cuentas, todas con salida real.

## Qué vas a saber hacer

- Calcular cobertura y tasa de falsos positivos.
- Desglosar los bits de `DllCharacteristics`.
- Desglosar `CapEff` en nombres de capacidades.
- Leer `ptrace_scope` y `hidepid`.
- Interpretar una secuencia de heartbeat con replay y hueco.

## Paso 1 — Cobertura y falsos positivos

```bash
python3 evaluacion.py | tail -2
```

**Antes de ejecutarlo.** El conjunto tiene `tp=4`, `fp=0`, `fn=0`, `tn=3`. ¿Qué dan las dos métricas?

**Qué deberías ver.**

```text
tp=4 fp=0 fn=0 tn=3
cobertura=1.00 falsos_positivos=0.00
```

Cobertura 1,00: los cuatro maliciosos detectados. Tasa de FP 0,00: ningún legítimo marcado. Antes de añadir el hash de `head` era `fp=1` y `0,33`.

Las dos métricas se calculan sobre denominadores distintos: cobertura sobre los maliciosos (`tp/(tp+fn)`), FP sobre los legítimos (`fp/(fp+tn)`). Confundirlos es el error más común al reportar.

Ese par de números —1,00 y 0,00— es el resultado de un conjunto pequeño y controlado, y no debe extrapolarse sin más a un sistema real; en producción las dos cifras se acercan a valores menos ideales. Lo que importa es la fórmula y el hábito de recalcularlas cada vez que se toca una regla.

Ese cálculo se hace con una matriz de confusión de cuatro celdas: verdaderos positivos, falsos positivos, falsos negativos y verdaderos negativos. Con esas cuatro cifras se derivan todas las métricas; con solo dos, no.

<details class="checkpoint">
<summary>Checkpoint: ¿Sobre qué conjunto se calcula la cobertura y sobre cuál la tasa de FP?</summary>

La cobertura sobre los maliciosos; la tasa de FP sobre los legítimos.

</details>

## Paso 2 — Los bits de `DllCharacteristics`

```bash
python3 -c "print(hex(0x160), [b for b in (0x20,0x40,0x100,0x4000,0x8000) if 0x160 & b])"
```

**Antes de ejecutarlo.** `0x160` es el campo del PE compilado con MinGW. ¿Qué bits están activos?

**Qué deberías ver.**

```text
0x160 [32, 64, 256]
```

`32` = `0x20` (`HIGH_ENTROPY_VA`), `64` = `0x40` (`DYNAMIC_BASE`, ASLR), `256` = `0x100` (`NX_COMPAT`, DEP). No están `0x4000` (`GUARD_CF`) ni `0x8000` (`CETCOMPAT`).

Ese desglose se hace con una máscara `&` bit a bit; el resultado es la lista de mitigaciones activas. Un binario con `0x4160` tendría además Control Flow Guard.

Ese desglose con `&` es el mismo que se hace con cualquier máscara de bits en un registro de CPU: cada bit es una bandera y el resultado de la operación es la lista de banderas activas. En un PE, esa máscara decide qué mitigaciones aplica el cargador.

Ese campo del PE se lee antes de ejecutar el binario, y por eso sirve para clasificar muestras en un análisis estático. Un PE sin `DYNAMIC_BASE` ni `NX_COMPAT` es un binario antiguo o compilado con opciones que desactivan las mitigaciones.

Ese `0x160` también se puede escribir en binario: `1 0110 0000`, con los bits 5, 6 y 8 activos. Leerlo en binario ayuda a ver que cada bit es una bandera independiente y que el campo es una máscara, no un número con significado propio.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué mitigación es cada uno de los bits 32, 64 y 256?</summary>

32 HIGH_ENTROPY_VA, 64 DYNAMIC_BASE, 256 NX_COMPAT.

</details>

## Paso 3 — `CapEff` en nombres

```bash
python3 -c "print(hex(0xcb), [hex(b) for b in (1,2,4,8,16,32,64,128) if 0xcb & b])"
```

**Antes de ejecutarlo.** `0xcb` es el `CapEff` del proceso. ¿Qué bits tiene?

**Qué deberías ver.**

```text
0xcb ['0x1', '0x2', '0x8', '0x40', '0x80']
```

`0x1` CHOWN, `0x2` DAC_OVERRIDE, `0x8` FOWNER, `0x40` SETGID, `0x80` SETUID. No están `0x10` (`CAP_SYS_MODULE`) ni `0x100000` (`CAP_SYS_PTRACE`).

Ese conjunto es el que Docker da por defecto a un contenedor root: suficiente para administrar ficheros, insuficiente para tocar el kernel o trazar procesos ajenos.

Ese conjunto se puede leer también con `capsh --decode=0xcb` si la herramienta está instalada; a mano, con la lista de bits, se llega al mismo resultado. Y la conclusión de hardening es la misma: quitar de la lista todo lo que el proceso no use.

Ese `CapEff` es el del proceso actual, no el del contenedor entero; cada proceso puede tener un conjunto distinto. Para leer el del contenedor se mira el de su proceso 1 o se usa `capsh` dentro de él.

Ese `0xcb` también se escribe en binario como `1100 1011`: bits 0, 1, 3, 6 y 7. Cada uno tiene un nombre en `capabilities(7)` y un efecto concreto sobre lo que el proceso puede hacer.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos capacidades importantes faltan en <code>0xcb</code>?</summary>

<code>CAP_SYS_MODULE</code> y <code>CAP_SYS_PTRACE</code>.

</details>

## Paso 4 — `ptrace_scope` y `hidepid`

```bash
cat /proc/sys/kernel/yama/ptrace_scope
grep -c hidepid /proc/mounts
```

**Antes de ejecutarlo.** ¿Qué alcance tiene `ptrace` y está `hidepid` activo?

**Qué deberías ver.**

```text
1
0
```

`ptrace_scope = 1`: solo se puede trazar a los descendientes. `hidepid` no aparece: cualquier proceso puede listar los procesos de otros usuarios.

Esas dos lecturas son la primera comprobación de un entorno: si `ptrace_scope` es 0, cualquier proceso puede leer la memoria de otro; si `hidepid` es 0, `/proc` expone todos los procesos.

Ese `1` es la política por defecto de muchas distribuciones modernas; un `0` significa que cualquier proceso del mismo usuario puede leer la memoria de otro, lo que abre la puerta a un trainer como el de 09/03 sin necesidad de ser padre.

Ese `hidepid` se lee en `/proc/mounts`, no en `/proc/sys`; es una opción de montaje, no un parámetro del kernel. Por eso `grep -c hidepid /proc/mounts` devuelve 0 cuando no está activo.

Ese `1` es el que explica por qué `gdb -p` falla en este contenedor y por qué el trainer de 09/03 hace `fork`: no es una limitación del depurador, es la política del kernel.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué permite <code>ptrace_scope = 0</code> que no permite <code>1</code>?</summary>

Que cualquier proceso puede trazar a cualquier otro.

</details>

## Paso 5 — La secuencia del heartbeat

```bash
python3 -c "
seqs = [1, 2, 3, 2, 6]
ultimo = 0
for s in seqs:
    if s <= ultimo: print(f'REPLAY {s}')
    elif s != ultimo + 1: print(f'HUECO {s}')
    else: print(f'ACK {s}')
    if s > ultimo: ultimo = s"
```

**Antes de ejecutarlo.** La secuencia es 1, 2, 3, 2, 6. ¿Qué hace el servidor con cada número?

**Qué deberías ver.**

```text
ACK 1
ACK 2
ACK 3
REPLAY 2
HUECO 6
```

El 2 repetido se rechaza; el 6 se acepta con hueco (faltan 4 y 5). La lógica es la misma de `servidor.py`: comparar con el último visto.

Esa secuencia es la que se busca en un análisis: un replay indica reenvío, un hueco indica pérdida o supresión.

Esa lógica de tres ramas —replay, hueco, ACK— es la que se implementa en `servidor.py` y la que se repite en cualquier protocolo con secuencia: TCP, QUIC y los heartbeats de un anti-cheat usan la misma idea.

Esa secuencia de prueba —1, 2, 3, 2, 6— se puede construir a mano en un fichero JSONL y pasar por `servidor.py` para ver la misma salida; el script de la página es solo la lógica aislada.

Ese script de cinco líneas reproduce la lógica del servidor sin ficheros ni red: es la forma de comprobar que la regla de secuencia es correcta antes de meterla en un sistema con latencia y pérdidas.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué indica un <code>REPLAY</code> y qué indica un <code>HUECO</code>?</summary>

<code>REPLAY</code> indica secuencia repetida; <code>HUECO</code> indica secuencia saltada.

</details>

## Cómo se corrige

Las cinco cuentas se corrigen con la herramienta que las produce. Las métricas se contrastan con el conjunto etiquetado: si `tp+fn` no es el número de maliciosos, hay un caso mal etiquetado. Los bits del PE se contrastan con `objdump -p`; los de `CapEff`, con `capsh --decode`; `ptrace_scope` con la lectura directa del fichero.

La secuencia del heartbeat se contrasta con `servidor.py`: si el script y el servidor no dan el mismo resultado, uno de los dos tiene un error en la comparación con `ultimo`. Y el ejercicio de `0x4160` se corrige mirando qué bit añade respecto a `0x160`: la diferencia es `0x4000`, que corresponde a `GUARD_CF`.

Esa corrección se hace siempre con la evidencia delante: el número de casos, la salida del script y la herramienta que lo produjo. Un resultado que no se puede reproducir con el mismo comando no es una medida, es una anécdota.

## Ejercicios propuestos

1. Calcula la cobertura si se elimina la regla R1 del conjunto.
2. Desglosa `0x4160` y di qué mitigación añade.
3. Escribe el nombre de la capacidad `0x100000`.
4. Cambia la secuencia a 1, 3, 4 y explica el resultado.
5. Calcula la tasa de FP si se añaden dos legítimos más y ninguno se marca.

## Soluciones

1. Sin R1, los dos casos `(deleted)` pasan a `fn`: cobertura 2/4 = 0,50.
2. `0x4160` = `0x160` + `0x4000`: añade `GUARD_CF` (Control Flow Guard).
3. `0x100000` es `CAP_SYS_PTRACE`.
4. `ACK 1`, `HUECO 3`, `ACK 4`: falta el 2.
5. `fp=0`, `tn=5`: tasa de FP 0,00.

## Lo que acabas de aprender

El módulo 10 deja cinco cuentas: una cobertura de 1,00 con FP 0,00, un PE con `0x160`, un `CapEff` de `0xcb`, un `ptrace_scope` de 1 y una secuencia con replay y hueco. Cada una corresponde a una pieza del laboratorio: evaluación, mitigaciones, capacidades, alcance de `ptrace` y heartbeat.

Y la idea que las une: la integridad se mide, no se afirma. Un detector se evalúa con números, un hardening se comprueba leyendo bits y un heartbeat se valida con una secuencia concreta. Ninguna de las tres cosas se da por supuesta sin una salida que lo demuestre.

## Para profundizar

- [Un detector propio](04-detector-propio.md), [Evasiones](05-evasiones-y-deteccion.md) y [Evaluación](06-evaluacion-privacidad.md).
- [Hardening en Windows y Linux](03-hardening-windows-linux.md).
- `capabilities(7)`, `proc(5)` y la documentación de PE de Microsoft.

## Fuentes

- Salidas capturadas con Python 3.13 y binutils sobre `labs/integridad/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
