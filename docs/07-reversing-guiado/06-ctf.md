# CTF: formatos, preparación y reglas del juego

**Nivel:** principiante · **Duración:** 3 h · **Prerrequisitos:** 07/01, 07/04, 07/07

```text
$ python3 triaje.py ../../labs/crackme/crackme3
archivo : ../../labs/crackme/crackme3
tamano  : 17704
sha256  : 8a67ac10ebf9f98c
type    : EXEC (Executable file)
machine : Advanced Micro Devices X86-64
bind_now: 0
imports : __libc_start_main, printf, puts, strlen
cadena  : uso: %s <clave>
```

Un CTF no es «un reto más difícil»: es un formato con reglas, un reloj y una puntuación. Esta página prepara la parte que no es analizar binarios: qué tipos de competición hay, cómo se hace el triaje de un reto en los primeros minutos, cómo se anota, cómo se valida una flag y qué reglas no se saltan.

## Qué vas a saber hacer

- Distinguir un CTF de «jeopardy» de uno de ataque-defensa.
- Hacer un triaje automático de un adjunto con un script propio.
- Rellenar una ficha de reto con lo que se sabe antes de empezar.
- Validar el formato de una flag antes de enviarla.
- Saber qué prácticas son legales y cuáles no.

## Los artefactos

`labs/ctf/triaje.py` resume un binario en diez líneas; `labs/ctf/flag.py` comprueba el formato de una flag; `labs/ctf/ficha.txt` es la plantilla de anotación.

```bash
cd labs/ctf
python3 triaje.py ../../labs/crackme/crackme3
python3 flag.py 'flag{ret2win_propio}'
cat ficha.txt
```

Salida:

```text
archivo : ../../labs/crackme/crackme3
tamano  : 17704
sha256  : 8a67ac10ebf9f98c
...
flag{ret2win_propio} -> valida
reto      :
```

## Paso 1 — El formato: jeopardy y ataque-defensa

```bash
python3 flag.py 'flag{ret2win_propio}' 'FLAG{ret2win}' 'flag{}' 'flag{mayúsculas}'
```

**Antes de ejecutarlo.** La flag tiene un formato que se valida antes de enviarla. ¿Cuál de las cuatro encaja?

**Qué deberías ver.**

```text
flag{ret2win_propio} -> valida
FLAG{ret2win} -> no valida
flag{} -> no valida
flag{mayúsculas} -> no valida
```

En un CTF de **jeopardy** cada reto vale un número de puntos y la respuesta es una flag con ese formato; el script se ahorra el envío fallido por una mayúscula o por un espacio. En un CTF de **ataque-defensa** el equipo tiene un servidor que atacar y que defender durante un tiempo, con banderas que caducan y puntuación por servicio. El módulo 09 y el 10 trabajan con conceptos de esos dos lados, pero el formato de esta página es el de jeopardy.

El otro dato de formato es la categoría (`reversing`, `pwn`, `crypto`, `web`, `forensics`, `misc`) y el binario de puntuación: un reto de 100 puntos no se ataca igual que uno de 500, y un reto con 200 resoluciones no lleva el mismo tiempo que uno con 5. Eso se mira en el marcador antes de elegir.

Hay un tercer formato, menos común en iniciación: los CTF de **ataque y defensa** con servicios propios y banderas que se roban y se reponen. Ahí el trabajo no es resolver un acertijo sino mantener un servicio en pie y encontrar el fallo del vecino; se parece más al módulo 10 que a este. Para empezar, jeopardy es el formato: retos independientes, sin reloj entre ellos, con la solución en la mano antes de enviar.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué es una flag y cómo se valida su formato?</summary>

Una cadena con el formato &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;flag{...}&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;; se valida con una expresión regular antes de enviarla.

</details>
## Paso 2 — Triaje automático del adjunto

```bash
python3 triaje.py ../rop/ret2win
```

**Antes de ejecutarlo.** El primer minuto de cualquier reto es saber qué es el fichero. ¿Qué cinco cosas quiere uno saber?

**Qué deberías ver.**

```text
archivo : ../rop/ret2win
tamano  : 18600
sha256  : 6071cd183f1255da
type    : EXEC (Executable file)
machine : Advanced Micro Devices X86-64
entry point: 0x401060
bind_now: 0
imports : __libc_start_main, fgets, printf, puts
cadena  : Ganaste: flag{ret2win_propio}
```

Identidad (hash y tamaño), tipo (ELF x86-64 `EXEC`, sin PIE), si hay `BIND_NOW`, las funciones importadas y las cadenas. Con eso ya se sabe que es un reto de pwn sin PIE, con `fgets` (posible desbordamiento) y con una cadena que es la propia flag: un `ret2win` como los de 07/04.

Ese triaje se hace a mano con `file`, `readelf`, `nm` y `strings`, que es exactamente lo que el script automatiza en un solo paso. No sustituye al análisis, pero evita perder diez minutos abriendo un binario que resulta ser de otra arquitectura o que es un script empaquetado.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos importaciones del triaje hacen pensar en un desbordamiento?</summary>

<code>fgets</code> y <code>printf</code>.

</details>
## Paso 3 — La ficha del reto

```bash
cat ficha.txt
```

**Antes de ejecutarlo.** Antes de tocar nada, un CTF tiene un límite de tiempo. ¿Qué se anota para no perderlo?

**Qué deberías ver.**

```text
reto      :
evento    :
categoria :
adjuntos  : (sha256)
tiempo    : inicio / limite
objetivo  :
hallazgos :
flag      :
```

La ficha tiene los datos del enunciado (reto, evento, categoría), el hash de lo descargado, la hora de inicio y el límite, el objetivo en una frase y la flag al final. Rellenarla antes de empezar cuesta un solo minuto y evita dos cosas muy comunes: olvidar el límite de tiempo y volver a bajar un adjunto que ha cambiado.

El campo «hallazgos» es la tabla de evidencia de 07/07 en versión corta: dirección y qué significa. Si el reto se resuelve en equipo, la ficha completa es lo que se pasa a otro para que siga desde donde se dejó.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué se anota el hash del adjunto en la ficha?</summary>

Porque permite detectar que el adjunto es el mismo si se vuelve a descargar.

</details>
## Paso 4 — Comprobar la hora y el límite

```bash
date -u +%FT%TZ
```

**Antes de ejecutarlo.** Los CTF suelen usar UTC. ¿Qué hora marca el reloj y cuánto queda?

**Qué deberías ver.**

```text
2027-01-01T18:25:40Z
```

(La fecha varía; lo que importa es el formato ISO con `Z` de UTC.) `date -u` evita confusiones de zona horaria. Si el evento termina a las 23:59 UTC, ese es el plazo que cuenta; la hora local no.

Esa es una razón más para tener la ficha con el límite anotado: el marcador puede cerrar mientras se termina un writeup. Y en un CTF corto, el tiempo que se gasta en un reto que no va a salir es tiempo que no se emplea en otro que sí.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué se usa UTC en lugar de la hora local?</summary>

Porque los CTF usan UTC y así no hay confusiones de zona horaria.

</details>
## Paso 5 — Reglas que no se saltan

```bash
python3 -c "print('1. solo el alcance publicado  2. nada de infraestructura ajena  3. sin writeup antes del cierre')"
```

**Antes de ejecutarlo.** Un CTF no es una autorización para todo. ¿Cuáles son los tres límites?

**Qué deberías ver.**

```text
1. solo el alcance publicado  2. nada de infraestructura ajena  3. sin writeup antes del cierre
```

El primer límite es el alcance: el reto da un fichero o una dirección y lo demás está fuera. Atacar servicios del evento que no son del reto, o la web de otro equipo, es una expulsión y puede ser un delito. El segundo es no usar infraestructura ajena para atacar: nada de ordenadores de terceros, ni de bots, ni de redes comprometidas. El tercero es no publicar la solución antes de que el evento cierre: los writeups con fecha posterior son aceptados y los anteriores estropean el reto para los demás.

Y un cuarto, que no es regla del juego sino de la ley: lo que se aprende se aplica en los laboratorios del curso o en un CTF, no sobre sistemas ajenos. Es la misma regla de todo el curso: solo se analiza lo propio, lo libre o lo autorizado por escrito.

Esa regla del writeup tiene una excepción razonable: los retos que el evento publica como «siempre disponibles» o los que ya han cerrado. Y otra costumbre que conviene: si se escribe el writeup durante el evento, se guarda en privado y se publica al terminar. Así no se estropea el reto para otros equipos y el trabajo no se pierde.

Una regla que no está escrita pero se aprende a la primera: no se comparte el adjunto de un reto fuera del evento mientras está activo.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué un writeup antes del cierre del evento puede ser un problema?</summary>

Porque revela la solución antes de que los demás puedan intentarlo.

</details>
## Paso 6 — Dónde practicar

```bash
grep -n -E "picoCTF|Root-Me|OverTheWire|ROP Emporium" ../../docs/anexos/plataformas-practica.md | head -5
```

**Antes de ejecutarlo.** Hay decenas de plataformas. ¿Cuáles dice el anexo que corresponden a este punto del curso?

**Qué deberías ver.**

```text
14:| [ROP Emporium](https://ropemporium.com/) | ROP desde cero, con binarios descargables y guía | Principiante → intermedio | Gratis |
16:| [OverTheWire](https://overthewire.org/wargames/) | Wargames de shell y binarios (Narnia, Behemoth) | Principiante | Gratis |
17:| [picoCTF](https://picoctf.org/) | Retos de iniciación, con categoría de reversing | Principiante | Gratis (archivo) |
18:| [Root-Me](https://www.root-me.org/) | Retos por categoría, con validación y puntuación | Principiante → avanzado | Gratis, con cuenta |
```

El anexo de plataformas de práctica tiene la lista curada por momento del curso: picoCTF y Root-Me para empezar con retos sueltos, OverTheWire para soltura con la shell y los binarios, ROP Emporium para lo que sigue a 07/04. La regla es la misma que en el resto del curso: no se atribuye el conocimiento a la plataforma; se practica en ella.

Conviene también mirar CTFtime para ver calendario y puntuaciones de eventos: no hace falta competir en uno grande para empezar; los CTF locales y los eventos de iniciación con retos abiertos son un buen primer paso.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué plataforma del anexo corresponde a los retos de ROP?</summary>

ROP Emporium.

</details>
## Lo que acabas de aprender

Un CTF es un formato con reglas: flags que se validan, categorías que ordenan el esfuerzo, reloj en UTC y límites de alcance. La preparación es la de siempre en versión corta: una ficha con el enunciado, un triaje automático del adjunto, una hora de inicio anotada y la evidencia recogida mientras se trabaja.

Con eso, el curso deja al lector listo para competir o para practicar con retos sueltos en las plataformas del anexo, con la misma regla legal de siempre: lo que se practica es propio, libre o autorizado, y lo que se aprende se cuenta en un writeup que otros puedan reproducir.

## Ejercicios

1. Rellena una ficha para `crackme3` con los datos que da `triaje.py`.
2. Añade a `triaje.py` la detección de PIE y de canario, y pruébalo con `crackme3` y `crackme3_protegido`.
3. Ejecuta `flag.py` con la flag de un reto inventado que tenga guion medio y comprueba que no valida.

## Para profundizar

- [El writeup](07-writeup.md) para documentar lo resuelto.
- [Plataformas de práctica](../anexos/plataformas-practica.md).
- CTFtime (https://ctftime.org/) para calendario y resultados.

## Fuentes

- Salidas capturadas con Python 3.13 y binutils sobre `labs/ctf/triaje.py`, `flag.py` y `labs/crackme/crackme3`.
- Anexo del módulo 07 y anexo de plataformas de práctica.
