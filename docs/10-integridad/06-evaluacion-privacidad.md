# Evaluación: cobertura, falsos positivos y presupuesto de privacidad

**Nivel:** avanzado · **Duración:** 4 h · **Prerrequisitos:** 10/04, 10/05

```text
$ python3 evaluacion.py
OK   /usr/bin/bash                      -> -
OK   /usr/local/bin/python3.13          -> -
MALO /workspace/tmp/bash                -> R4
MALO /workspace/tmp/x (deleted)         -> R1
MALO /memfd:oculto (deleted)            -> R1
MALO /tmp/evil                          -> R2
OK   /usr/bin/head                      -> R5
tp=4 fp=1 fn=0 tn=2
cobertura=1.00 falsos_positivos=0.33
```

Un detector se evalúa siempre con números medibles y reproducibles, no con impresiones subjetivas de ninguna clase que valgan para algo en la práctica real de cada día mismo ya. Esta página monta un conjunto de casos etiquetados, aplica las reglas de 10/04 y 10/05, calcula cobertura y tasa de falsos positivos, corrige el falso positivo encontrado y termina con el presupuesto de privacidad de la telemetría.

## Qué vas a saber hacer

- Construir un conjunto de casos etiquetados.
- Calcular cobertura y tasa de falsos positivos.
- Explicar de dónde sale un falso positivo y cómo se corrige.
- Enumerar qué campos del evento son datos personales.
- Decidir entre expulsar, revisar y no actuar.

## Paso 1 — El conjunto etiquetado

```bash
sed -n '/^casos = \[/,/^\]/p' evaluacion.py
```

**Antes de ejecutarlo.** Cada caso lleva un evento y una etiqueta `True`/`False` (malicioso o no). ¿Cuántos casos hay?

**Qué deberías ver.**

```text
casos = [
    ({"imagen": "/usr/bin/bash", "sha256": HASHES and "223fe8564b60636bc738b6178d3ba9a50ef7d791266b0efae6363bb716e4c47f"}, False),
    ({"imagen": "/usr/local/bin/python3.13", "sha256": "88ec9342403c9259d17bd68177ecb460753075937f3f56c98073dadf48d0e80d"}, False),
    ({"imagen": "/workspace/tmp/bash", "sha256": "223fe8564b60636bc738b6178d3ba9a50ef7d791266b0efae6363bb716e4c47f"}, True),
    ({"imagen": "/workspace/tmp/x (deleted)", "sha256": None}, True),
    ({"imagen": "/memfd:oculto (deleted)", "sha256": None}, True),
    ({"imagen": "/tmp/evil", "sha256": "00"}, True),
    ({"imagen": "/usr/bin/head", "sha256": "d75b123e441ed3bd503eb3dc45b716c861fcbf5c2228ac302a50bc45f6346f6b"}, False),
]
```

Siete casos: tres legítimos (`bash`, `python3.13`, `head`) y cuatro maliciosos (binario renombrado, binario borrado, `memfd`, ruta en `/tmp`). Es un conjunto pequeño y artificial, pero suficiente para medir.

Un conjunto real tendría cientos de casos por categoría y se mantendría como una suite de regresión: cada vez que se cambia una regla, se vuelve a ejecutar.

Ese `HASHES and "223fe..."` del primer caso es un resto de edición: la expresión evalúa a la cadena porque `HASHES` es un conjunto no vacío. Funciona, pero es fea; en un conjunto real se pondría el hash directamente.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos casos hay y cuántos son legítimos?</summary>

Siete casos; tres legítimos.

</details>
## Paso 2 — Aplicar las reglas

```bash
python3 evaluacion.py
```

**Antes de ejecutarlo.** Las reglas son R1 `(deleted)`, R2 `/tmp`, R3 hash nulo, R4 fuera de lista blanca y R5 hash desconocido. ¿Qué regla salta en cada caso?

**Qué deberías ver.**

```text
OK   /usr/bin/bash                      -> -
OK   /usr/local/bin/python3.13          -> -
MALO /workspace/tmp/bash                -> R4
MALO /workspace/tmp/x (deleted)         -> R1
MALO /memfd:oculto (deleted)            -> R1
MALO /tmp/evil                          -> R2
OK   /usr/bin/head                      -> R5
tp=4 fp=1 fn=0 tn=2
cobertura=1.00 falsos_positivos=0.33
```

Los cuatro maliciosos se detectan (R4, R1, R1, R2) y dos legítimos pasan limpios. Pero `head` salta con R5: su hash no está en la lista de hashes conocidos.

Ese es un falso positivo: un binario legítimo marcado como desconocido. La causa es que la lista de hashes de `evaluacion.py` no incluía el de `head`.

Ese `R1` para `/memfd:oculto (deleted)` es correcto pero impreciso: el proceso no ha borrado un fichero, nunca tuvo uno. La regla acierta por la marca `(deleted)` y falla en la explicación; por eso conviene añadir una regla específica para `/memfd:`.

Ese `R5` es la regla más nueva y la que más falsos positivos genera, porque cualquier binario legítimo que no esté en la lista de hashes la dispara. Por eso se añade al final: solo se evalúa si las anteriores no han saltado.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué caso es el falso positivo y qué regla lo marca?</summary>

<code>/usr/bin/head</code>, marcado por R5 (hash desconocido).

</details>
## Paso 3 — Cobertura y falsos positivos

```bash
python3 -c "
tp, fp, fn, tn = 4, 1, 0, 2
print('cobertura =', tp/(tp+fn))
print('tasa_fp =', fp/(fp+tn))"
```

**Antes de ejecutarlo.** Con `tp=4`, `fp=1`, `fn=0`, `tn=2`, ¿qué dan las dos métricas?

**Qué deberías ver.**

```text
cobertura = 1.0
tasa_fp = 0.3333333333333333
```

Cobertura 1,00: todos los maliciosos detectados. Tasa de falsos positivos 0,33: uno de cada tres legítimos marcado. Un detector con cobertura 1 y FP 0,33 es inutilizable en producción: un tercio de los jugadores recibiría una alerta.

Las dos métricas se miran juntas. Subir la cobertura a costa de los falsos positivos es fácil (marcar todo); bajarlos a costa de la cobertura también (no marcar nada). El trabajo está en mejorar las dos a la vez.

Ese 0,33 se calcula sobre los legítimos: `fp / (fp + tn)`. Si se calculara sobre el total de casos, daría 1/7 = 0,14, que parece mejor pero no responde a la pregunta «¿cuántos jugadores legítimos recibirían una alerta?».

<details class="checkpoint">
<summary>Checkpoint: ¿Qué significa cobertura 1,00 y FP 0,33?</summary>

Todos los maliciosos detectados y uno de cada tres legítimos marcado.

</details>
## Paso 4 — Corregir el falso positivo

```bash
python3 - <<'EOF'
from pathlib import Path
p = Path("evaluacion.py")
t = p.read_text()
t = t.replace('    "88ec9342403c9259d17bd68177ecb460753075937f3f56c98073dadf48d0e80d",\n}',
              '    "88ec9342403c9259d17bd68177ecb460753075937f3f56c98073dadf48d0e80d",\n    "d75b123e441ed3bd503eb3dc45b716c861fcbf5c2228ac302a50bc45f6346f6b",\n}')
p.write_text(t)
EOF
python3 evaluacion.py | tail -2
```

**Antes de ejecutarlo.** Se añade el hash de `head` a la lista de hashes conocidos. ¿Qué pasa con las métricas?

**Qué deberías ver.**

```text
tp=4 fp=0 fn=0 tn=3
cobertura=1.00 falsos_positivos=0.00
```

El falso positivo desaparece: `head` ya está en la lista de hashes y pasa limpio. Cobertura 1,00 y FP 0,00.

Esa corrección es la misma que se hace en producción: cada falso positivo se investiga y, si es legítimo, se añade a la lista blanca. El coste es mantener la lista; el riesgo es que un atacante use un binario legítimo (living off the land).

Ese riesgo de «living off the land» es real: si la lista blanca incluye `bash`, un atacante puede usar `bash` para ejecutar código. Por eso la lista blanca no es suficiente y se combina con reglas de comportamiento (qué hace el proceso, con qué argumentos, desde qué padre).

<details class="checkpoint">
<summary>Checkpoint: ¿Cómo se corrige el falso positivo y qué riesgo tiene esa corrección?</summary>

Añadiendo el hash de &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;head&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; a la lista; el riesgo es que un atacante use binarios legítimos.

</details>
## Paso 5 — El presupuesto de privacidad

```bash
python3 -c "
campos = [('pid', 'identificador de proceso', 'bajo'),
          ('ppid', 'relacion entre procesos', 'medio'),
          ('imagen', 'ruta del ejecutable', 'medio'),
          ('sha256', 'hash del binario', 'bajo'),
          ('usuario', 'identidad de la persona', 'alto')]
for c, d, r in campos: print(f'{c:8} {d:28} riesgo={r}')"
```

**Antes de ejecutarlo.** ¿Qué campos del evento son datos personales?

**Qué deberías ver.**

```text
pid      identificador de proceso   riesgo=bajo
ppid     relacion entre procesos    riesgo=medio
imagen   ruta del ejecutable        riesgo=medio
sha256   hash del binario           riesgo=bajo
usuario  identidad de la persona    riesgo=alto
```

El `usuario` es el campo de mayor riesgo: identifica a una persona. La `imagen` puede contener rutas con nombres de usuario. El `ppid` revela relaciones entre procesos. El `pid` y el `sha256` son de bajo riesgo por sí solos, pero combinados con otros datos pueden identificar.

El presupuesto de privacidad es la regla de qué se guarda y cuánto tiempo: por ejemplo, eventos de proceso 7 días, agregados 90 días, y nada de contenido de ficheros. Cada campo que se añade hay que justificarlo.

Ese presupuesto se documenta antes de recoger datos, no después: qué se recoge, para qué, cuánto tiempo y quién accede. Un anti-cheat que no puede responder a esas cuatro preguntas no debería estar recogiendo nada.

Ese riesgo se puede mitigar con pseudonimización: guardar un hash del usuario en lugar del nombre, y separar la tabla de correspondencia. También con agregación: en vez de eventos individuales, contadores por hora. Cada técnica tiene un coste en capacidad de investigación.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué campo tiene mayor riesgo y por qué?</summary>

El &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;usuario&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, porque identifica a una persona.

</details>
## Paso 6 — Decidir: expulsar, revisar o no actuar

```bash
python3 -c "
casos = [('R1 binario borrado', 'revisar'),
         ('R2 /tmp', 'revisar'),
         ('R4 ruta nueva', 'no actuar'),
         ('R5 hash desconocido', 'revisar'),
         ('salud 999', 'expulsar')]
for c, d in casos: print(f'{c:22} -> {d}')"
```

**Antes de ejecutarlo.** Cada alerta tiene una acción posible. ¿Cuál es la proporcionalidad?

**Qué deberías ver.**

```text
R1 binario borrado     -> revisar
R2 /tmp                -> revisar
R4 ruta nueva          -> no actuar
R5 hash desconocido    -> revisar
salud 999              -> expulsar
```

No toda alerta justifica una expulsión. Una ruta nueva (R4) es un falso positivo probable: no actuar. Un binario borrado o un hash desconocido son señales para revisar. Un valor imposible como salud 999 es una prueba directa de manipulación: expulsar.

La proporcionalidad es parte del diseño mismo: expulsar por un falso positivo destruye la confianza; no actuar ante una prueba directa deja pasar el fraude.

Esa escala de acciones se define antes de tener alertas, no caso por caso: qué evidencia basta para revisar, cuál para expulsar y cuál para no actuar. Sin esa escala, cada alerta se decide por intuición y el sistema se vuelve inconsistente.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué R4 no justifica expulsar y salud 999 sí?</summary>

Porque R4 es un falso positivo probable y salud 999 es una prueba directa de manipulación.

</details>
## Lo que acabas de aprender

Un detector se evalúa con un conjunto etiquetado: cobertura y tasa de falsos positivos. El falso positivo de `head` venía de una lista de hashes incompleta y se corrigió añadiendo el hash. La privacidad es un presupuesto: cada campo tiene un riesgo y una retención.

Y la respuesta a cada alerta debe ser proporcional: revisar, no actuar o expulsar según la fuerza de la evidencia.

## Cómo se corrige

El conjunto de casos se corrige añadiendo casos límite: binarios legítimos nuevos, rutas con espacios, procesos con hash nulo. Cada caso nuevo que se añade es una regla que se prueba. Y las métricas se recalculan cada vez que se toca una regla.

El falso positivo se corrige investigando el caso y añadiendo lo que falta a la lista blanca; si el caso es legítimo pero no se quiere añadir, se ajusta la regla para que no lo marque. Y el presupuesto de privacidad se corrige recortando campos y reduciendo retención hasta que cada dato tenga una justificación.

## Ejercicios

1. Añade un caso legítimo con un binario nuevo y mira cómo sube el FP.
2. Calcula la cobertura si se elimina la regla R1.
3. Escribe un presupuesto de privacidad para tres campos y justifica la retención.

## Para profundizar

- [Un detector propio](04-detector-propio.md) y [Evasiones](05-evasiones-y-deteccion.md).
- [Telemetría y heartbeat](02-telemetria-heartbeat.md).
- Principios de minimización de datos y retención.

## Fuentes

- Salidas capturadas con Python 3.13 sobre `labs/integridad/`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
