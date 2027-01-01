# Permiso, licencia y custodia: cómo se demuestra

**Nivel:** principiante · **Duración:** 2 h · **Prerrequisitos:** 00/01

```text
$ head -2 LICENSE
Attribution-NonCommercial-ShareAlike 4.0 International
$ head -2 LICENSE-CODE
MIT License
$ grep -c "PENDIENTE DE VERIFICAR" docs/anexos/auditoria-recursos.md
5
$ grep -c "^- " docs/anexos/uso-etico.md
17
```

El curso repite una regla: solo se analiza lo propio, lo libre o lo autorizado por escrito. Esta página enseña a **demostrarlo** con cosas que ya están en el repositorio: las dos licencias, la tabla de auditoría de recursos, la regla que separa NC de SA y la plantilla de un registro de autorización.

## Antes de empezar

Esta página no explica el derecho de autor: explica lo que este repositorio tiene escrito para no tener que discutirlo. Los documentos que se citan son `LICENSE`, `LICENSE-CODE`, `docs/anexos/auditoria-recursos.md`, `docs/anexos/licencias-y-traduccion.md` y `docs/anexos/uso-etico.md`, y todos están en el mismo repositorio público.

Si solo vas a hacer los laboratorios propios, con esto basta. Si vas a analizar un binario de terceros, necesitas el registro de autorización y conviene leer antes el marco legal completo.

## Qué vas a saber hacer

- Leer las dos licencias del repositorio y saber a qué se aplica cada una.
- Distinguir un recurso verificado de uno pendiente en la auditoría.
- Explicar por qué un recurso CC BY-SA no se traduce aquí y uno NC sí.
- Rellenar un registro de autorización con hash, fecha y alcance.
- Enumerar lo que el curso no hace nunca.

## Paso 1 — Las dos licencias del repositorio

```bash
cd reverse-engineering-course
head -2 LICENSE
head -2 LICENSE-CODE
grep -c "MIT" LICENSE-CODE
```

**Antes de ejecutarlo.** El contenido y el código tienen licencias distintas. ¿Cuál es cada una?

**Qué deberías ver.**

```text
Attribution-NonCommercial-ShareAlike 4.0 International
MIT License
1
```

`LICENSE` es **CC BY-NC-SA 4.0**: se puede copiar y adaptar con atribución, sin uso comercial y compartiendo igual. `LICENSE-CODE` es **MIT**: se puede reutilizar el código con atribución, sin restricción de uso comercial.

Esa separación entre contenido y código es deliberada: las páginas y los laboratorios son contenido; los scripts y el código de ejemplo son código. Un lector puede usar `fuzz.py` en su trabajo y no puede vender el curso.

Esa separación se lee en dos ficheros de una línea cada uno y decide qué puede hacer cada lector: el contenido es lo que se lee y se copia como texto; el código es lo que se ejecuta y se reutiliza.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué licencia cubre el texto del curso y cuál el código?</summary>

<code>LICENSE</code> cubre el contenido (CC BY-NC-SA 4.0) y <code>LICENSE-CODE</code> el código (MIT).

</details>

## Paso 2 — La auditoría de recursos

```bash
grep -c "PENDIENTE DE VERIFICAR" docs/anexos/auditoria-recursos.md
grep -n "R07" docs/anexos/auditoria-recursos.md | cut -c1-160
```

**Antes de ejecutarlo.** La tabla de auditoría tiene una fila por recurso, con su licencia y si se puede traducir o copiar. ¿Cuántas están pendientes?

**Qué deberías ver.**

```text
5
20:| R07 | Curso x86_64 Assembly (GitHub) | https://github.com/0xAX/asm | Verificado (HTTP 200, 3,7k★, libro "Introduction to Assembly") | EN | Libro/curso en repo | **CC BY-NC-SA 4.0** (`LICENSE` c
```

Cinco marcas de «PENDIENTE DE VERIFICAR» en la tabla: recursos cuya licencia no se ha podido leer de la fuente primaria. Esos no autorizan traducción ni copia, y la fila lo dice.

R07 (el curso de ensamblador de 0xAX) está verificado en su propia página: licencia CC BY-NC-SA 4.0 confirmada en su `LICENSE`, mismo NC y misma cláusula que este repositorio, así que se puede traducir con atribución.

Esa marca no es un descuido: es la forma de decir que el recurso existe, que interesa y que todavía no se ha podido comprobar su licencia en la fuente original.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué significa que un recurso esté marcado «PENDIENTE DE VERIFICAR» en la auditoría?</summary>

Que su licencia no se ha confirmado en la fuente primaria y no autoriza traducción ni copia.

</details>

## Paso 3 — Por qué SA no y NC sí

```bash
grep -n "obra derivada" docs/anexos/licencias-y-traduccion.md | head -2
python3 -c "
print('CC BY-SA 4.0 -> adaptacion debe seguir BY-SA; aqui es BY-NC-SA: no se traduce')
print('CC BY-NC-SA 4.0 -> misma familia; se traduce con atribucion')"
```

**Antes de ejecutarlo.** Las dos licencias tienen cláusula ShareAlike. ¿Por qué una es compatible y la otra no?

**Qué deberías ver.**

```text
7:Traducir es **crear una obra derivada**, y eso es un derecho exclusivo del autor. Una licencia CC no te da "acceso al texto": te da permiso bajo condiciones. Si la condición es **NoComercial (NC)**, la traducción puede existir, pero **hereda el NC**.
CC BY-SA 4.0 -> adaptacion debe seguir BY-SA; aqui es BY-NC-SA: no se traduce
CC BY-NC-SA 4.0 -> misma familia; se traduce con atribucion
```

ShareAlike obliga a que la obra derivada tenga **la misma licencia** que el original. Un recurso BY-SA adaptado tendría que publicarse como BY-SA, y este repositorio es BY-NC-SA: añadir NC es una restricción extra que el original no permite.

Un recurso BY-NC-SA ya es NC y ya es SA, así que no hay conflicto: la adaptación se publica con la misma licencia y con atribución. Por eso R07 se traduce y Wikipedia (BY-SA) solo se cita y se parafrasea.

Esa es la razón por la que el curso tiene una página entera dedicada a licencias: la compatibilidad no se decide por la intención del autor sino por la licencia publicada.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué una obra CC BY-SA no se puede adaptar dentro de un repositorio BY-NC-SA?</summary>

Porque ShareAlike obliga a mantener la licencia del original y añadir NC sería una restricción extra.

</details>

## Paso 4 — Un registro de autorización

```bash
python3 -c "
print('AUTORIZACION DE ANALISIS')
print('quien autoriza: (nombre y cargo)')
print('que binario: (ruta), sha256: (hash)')
print('alcance: (que se puede hacer y que no)')
print('fecha: (AAAA-MM-DD), caducidad: (opcional)')
print('firma o correo: (referencia verificable)')"
```

**Antes de ejecutarlo.** Si el binario no es tuyo ni libre, hace falta permiso escrito. ¿Qué campos debe tener ese permiso para servir como prueba?

**Qué deberías ver.**

```text
AUTORIZACION DE ANALISIS
quien autoriza: (nombre y cargo)
que binario: (ruta), sha256: (hash)
alcance: (que se puede hacer y que no)
fecha: (AAAA-MM-DD), caducidad: (opcional)
firma o correo: (referencia verificable)
```

Seis campos concretos: quién autoriza, qué artefacto exacto (con hash), qué se permite, hasta cuándo y cómo se verifica la firma. Sin el hash, el permiso no identifica el binario exacto; sin el alcance, no dice qué se puede hacer con él.

Ese registro breve se guarda con las notas del análisis y del entorno completo del módulo entero y así queda guardado y no en el informe público, salvo que el permiso lo cubra. Si el permiso no cubre publicar, el informe se queda privado.

Ese registro se puede escribir en un correo o en un documento firmado por la parte que autoriza; lo importante es que identifique el artefacto y el alcance, no el formato.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el registro incluye el hash del binario y no solo su nombre?</summary>

Porque el hash identifica el artefacto exacto; el nombre puede repetirse o cambiar.

</details>

## Paso 5 — Lo que el curso no hace

```bash
grep -c "^- " docs/anexos/uso-etico.md
grep -n "^- " docs/anexos/uso-etico.md | head -5 | cut -c1-110
```

**Antes de ejecutarlo.** `uso-etico.md` lista lo permitido y lo prohibido. ¿Cuántas reglas hay?

**Qué deberías ver.**

```text
17
14:- Analizar binarios **propios**, compilados por ti, con cualquier técnica.
15:- Resolver **crackmes publicados** para ese fin y **CTFs**.
16:- Analizar **juegos open source** en local, sin conexión.
17:- Analizar **muestras académicas** con licencia verificada, en VM sin red.
18:- Hacer **patch diffing** de parches públicos y releases open source.
```

Diecisiete reglas en total. Las cinco primeras son lo permitido: binarios propios, crackmes y CTFs, juegos open source en local, muestras académicas con licencia verificada y patch diffing de parches públicos.

Lo prohibido está en la misma página y no se puede negociar: anti-cheats en producción, DRM, 0-day, infraestructura ajena y muestras sin licencia. No es una lista de recomendaciones: es la condición para que el curso sea legal.

Esa lista es corta a propósito y se repite en cada laboratorio: son las cosas que se pueden hacer sin pedir permiso, y el resto exige autorización escrita.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuál de estas tres cosas está permitida: un crackme publicado, un juego comercial en línea o un anti-cheat en producción?</summary>

Un crackme publicado, sí; un juego comercial en línea, no; un anti-cheat en producción, no.

</details>

Esa mezcla de licencias, auditoría y registro es lo que permite responder con papeles en la mano cuando alguien pregunta por qué se puede analizar un binario concreto en este curso sin tener que discutirlo de nuevo.

## Lo que acabas de aprender

El permiso se demuestra con documentos guardados y verificables: las dos licencias del repositorio, la auditoría de recursos con sus marcas pendientes, la regla ShareAlike que separa BY-SA de BY-NC-SA, un registro de autorización con hash y alcance, y la lista de lo que el curso no hace.

Sin eso, «es para aprender» no es un argumento legal y no sirve en un informe ni ante un tercero.

## Cómo se corrige

La página se comprueba con las salidas de `head` y `grep`: dos licencias distintas, cinco recursos pendientes, diecisiete reglas de uso ético y una fila R07 ya compatible.

Si una fila de la auditoría dice «incompatible» para un recurso NC, está desactualizada: el repositorio cambió a BY-NC-SA y esa fila debe decir «compatible».

## Ejercicios

1. Busca en la auditoría un recurso con licencia CC BY 4.0 y explica si se puede traducir.
2. Rellena un registro de autorización para un binario propio y otro para un crackme público.
3. Escribe en dos líneas por qué el curso es gratuito y aun así tiene cláusula NC.

## Para profundizar

- [Marco legal](../anexos/marco-legal.md), [uso ético](../anexos/uso-etico.md) y [licencias y traducción](../anexos/licencias-y-traduccion.md).
- [Toolchain](02-toolchain-verificar.md) y [el laboratorio](01-laboratorio-dos-vm.md).

## Fuentes

- Salidas de `head` y `grep` sobre `LICENSE`, `LICENSE-CODE`, `docs/anexos/auditoria-recursos.md`, `docs/anexos/licencias-y-traduccion.md` y `docs/anexos/uso-etico.md`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
