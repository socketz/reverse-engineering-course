# La pila y el desbordamiento controlado

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 01/01, 02/06

```text
$ ./stack hola
hola
$ ./stack AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
Segmentation fault (core dumped)
```

El mismo programa, dos entradas. Con cuatro letras funciona; con cuarenta muere. No hay ningún error de compilación ni un aviso: `strcpy` copia hasta el terminador y escribe donde no debe. Esta página reproduce el fallo en un binario propio, enseña qué se sobrescribe y cómo se detecta.

## Qué vas a saber hacer

- Localizar el buffer de una función en su marco de pila.
- Calcular cuántos bytes hacen falta para alcanzar la dirección de retorno.
- Explicar qué es un canario y qué mensaje deja cuando salta.
- Justificar por qué el desbordamiento no ejecuta código directamente.
- Aplicar las tres defensas básicas y comprobarlas en el binario.

## El artefacto

`labs/calc/stack.c` tiene una función vulnerable a propósito:

```c
void vuln(const char *entrada) {
    char buf[16];
    strcpy(buf, entrada);
    printf("%s\n", buf);
}
```

```bash
cd labs/calc
gcc -O0 -g -no-pie -fno-pie -fno-stack-protector -Wall stack.c -o stack
./stack hola
```

Salida:

```text
hola
```

El fuente está en [assets/codigo/stack.c](../assets/codigo/stack.c).

## Paso 1 — Dónde vive el buffer

```bash
objdump -d -M intel ./stack | sed -n '/<vuln>:/,+8p'
```

**Antes de ejecutarlo.** `char buf[16]` es local. ¿En qué registro o desplazamiento esperas su dirección?

**Qué deberías ver.**

```text
0000000000401136 <vuln>:
  401136: 55                  push   rbp
  401137: 48 89 e5            mov    rbp,rsp
  40113a: 48 83 ec 20         sub    rsp,0x20
  40113e: 48 89 7d e8         mov    QWORD PTR [rbp-0x18],rdi
  401142: 48 8b 55 e8         mov    rdx,QWORD PTR [rbp-0x18]
  401146: 48 8d 45 f0         lea    rax,[rbp-0x10]
```

`lea rax,[rbp-0x10]` es la dirección del buffer: 16 bytes por debajo de `rbp`. Justo encima están el `rbp` guardado (`[rbp]`) y la dirección de retorno (`[rbp+8]`). El marco reserva 32 bytes (`sub rsp,0x20`): 16 del buffer, 8 del puntero de entrada y 8 de relleno para mantener la alineación.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos bytes hay entre el inicio del buffer y la dirección de retorno?</summary>

24 bytes: 16 del buffer y 8 del &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;rbp&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; guardado.

</details>

## Paso 2 — La copia que no comprueba nada

```bash
objdump -d -M intel ./stack | grep -A2 "call.*<strcpy"
```

**Antes de ejecutarlo.** `strcpy` recibe destino y origen. ¿Qué límite conoce?

**Qué deberías ver.**

```text
  401146: 48 8d 45 f0         lea    rax,[rbp-0x10]
  40114a: 48 89 d6            mov    rsi,rdx
  40114d: 48 89 c7            mov    rdi,rax
  401150: e8 db fe ff ff      call   401030 <strcpy@plt>
```

Solo dos argumentos: destino y origen. Ninguno dice «16». `strcpy` copia hasta encontrar el byte cero del origen, así que si la entrada tiene 40 caracteres, escribe 41 bytes (incluido el terminador) en un hueco de 16.

La función es correcta según su contrato; el error está en usarla con datos de longitud desconocida.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `strncpy` tampoco es una solución perfecta?</summary>

Porque sigue sin conocer el tamaño del destino si se le pasa mal el límite, y no garantiza el terminador nulo.

</details>

## Paso 3 — Qué se sobrescribe

```bash
./stack $(python3 -c "print('A'*40)")
```

**Antes de ejecutarlo.** Con 40 bytes, ¿qué zonas del marco se escriben de más?

**Qué deberías ver.**

```text
AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
Segmentation fault (core dumped)
```

El programa imprime los 40 caracteres —la copia funcionó— y muere al volver. Los 16 primeros llenan el buffer; los 8 siguientes pisan el `rbp` guardado; los 8 siguientes, la dirección de retorno; el resto, los argumentos de arriba.

En `gdb` se ve el daño antes del salto:

```bash
gdb -q -batch ./stack -ex "run $(python3 -c 'print("A"*40)')" -ex 'p/x $rbp' 
```

**Qué deberías ver.**

```text
$1 = 0x4141414141414141
```

`rbp` vale `0x41` repetido: la dirección de retorno está corrupta con el mismo patrón, y el `ret` intenta saltar a una dirección que no existe.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el programa alcanza a imprimir la cadena si ya está corrompido?</summary>

Porque la corrupción ocurre en el &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;ret&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; del epílogo, después de la llamada a &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;printf&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Paso 4 — El canario

```bash
gcc -O0 -g -no-pie -fno-pie -fstack-protector-strong -Wall stack.c -o stack_canary
./stack_canary $(python3 -c "print('A'*40)")
```

**Antes de ejecutarlo.** Si el compilador coloca un valor secreto entre el buffer y la dirección de retorno, ¿qué debería pasar al escribir de más?

**Qué deberías ver.**

```text
*** stack smashing detected ***: terminated
Aborted (core dumped)
```

El compilador inserta un **canario**: un valor aleatorio en `[rbp-0x8]` que se comprueba en el epílogo. Si el desbordamiento lo pisa, el programa aborta antes de ejecutar el `ret`. La comprobación se ve en el listado:

```bash
objdump -d -M intel ./stack_canary | grep -c "fs:0x28"
```

**Qué deberías ver.**

```text
2
```

Dos accesos a `fs:0x28`: uno para leer el canario y otro para compararlo. `fs` es el segmento de TLS, donde el sistema guarda el valor por hilo.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el mensaje aparece después de imprimir la cadena y no antes?</summary>

Porque el canario se comprueba al salir de la función, y la impresión ocurre antes.

</details>

## Paso 5 — Por qué no se ejecuta el buffer

```bash
./maps | grep stack
```

**Antes de ejecutarlo.** Si se sobrescribe la dirección de retorno con la dirección del buffer, ¿se ejecutaría el código copiado?

**Qué deberías ver.**

```text
7ffc19ae5000-7ffc19b06000 rw-p 00000000 00:00 0  [stack]
```

La pila es `rw-p`: legible y escribible, **no ejecutable**. Saltar al buffer produce `SIGSEGV` por permisos, aunque el código sea válido. Esa es la defensa NX/DEP, y es la razón por la que un exploit moderno necesita ROP o un cargador como el del taller T4.

En sistemas antiguos, sin NX, ese mismo desbordamiento ejecutaba el buffer. Por eso los ejercicios clásicos de pwn funcionan distinto según la época.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué haría falta para que el buffer fuera ejecutable, y qué política lo impide?</summary>

Cambiar los permisos de la página con &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;mprotect&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;; lo impide la política W^X.

</details>

## Paso 6 — Las defensas, en el binario

```bash
readelf -l ./stack_canary | grep -E "GNU_RELRO|GNU_STACK"
```

**Antes de ejecutarlo.** ¿Dónde se ve en un ELF que la pila no es ejecutable?

**Qué deberías ver.**

```text
  GNU_STACK      0x0000000000000000 0x0000000000000000 0x0000000000000000
  GNU_RELRO      0x0000000000002df8 0x0000000000403df8 0x0000000000403df8
```

`GNU_STACK` sin flags `RWE` significa pila no ejecutable. `GNU_RELRO` marca la región que el cargador volverá de solo lectura después de aplicar reubicaciones.

| Defensa | Qué hace | Cómo se comprueba |
|---|---|---|
| Canario | Detecta la sobrescritura antes del `ret` | Buscar `fs:0x28` en el listado |
| NX / DEP | Impide ejecutar pila y montón | `maps`: región `rw-p` |
| ASLR | Aleatoriza direcciones | Dos ejecuciones, direcciones distintas |
| RELRO + BIND_NOW | GOT de solo lectura | `readelf -l` muestra `GNU_RELRO` |

Ninguna es perfecta. El canario se puede filtrar y reescribir; NX se rodea con ROP; ASLR cae con un *leak*. Pero cada una sube el coste y, juntas, convierten un desbordamiento trivial en un trabajo de horas.

La contramedida real está en el código: `fgets`, `snprintf`, `strlcpy` o cualquier función que reciba el tamaño. El resto son redes de seguridad.

El offset exacto a la dirección de retorno se calcula con dos restas, no con ensayo y error. Se pone un breakpoint al entrar en la función y se comparan `rbp` y la dirección del buffer:

```bash
gdb -q -batch ./stack -ex 'b vuln' -ex 'run hola' -ex 'p/x $rbp' -ex 'p/x &buf' 
```

**Qué deberías ver.**

```text
$1 = 0x7ffc3ba1ac50
$2 = 0x7ffc3ba1ac40
```

`rbp - &buf` da `0x10`, es decir, 16 bytes. Sumando los 8 del `rbp` guardado, la dirección de retorno está a 24 bytes del inicio del buffer. Escribir 24 bytes de relleno y 8 de dirección nueva es el esqueleto de cualquier exploit de pila.

Ese número no es universal: cambia con el compilador, con `-O2` y con las variables que haya alrededor. Con optimización, el compilador puede reordenar locales, reutilizar huecos y hasta eliminar el buffer si no lo usa; por eso el cálculo se hace sobre el binario que se va a atacar y no sobre el fuente. Por eso los ejercicios se resuelven calculándolo, no copiándolo.

Hay una pregunta que suele quedar en el aire: ¿por qué el programa no avisa al compilar? Porque `strcpy` es una función perfectamente legal y el compilador no puede saber la longitud del argumento en tiempo de ejecución. Los avisos modernos (`-Wstringop-overflow`) solo aparecen cuando el tamaño es constante y visible, que es el caso fácil.

El canario tampoco es invulnerable. Si el programa filtra su valor por una salida (por ejemplo, con un `printf` que imprime de más), el atacante puede reescribirlo con el mismo valor y el chequeo pasa. Eso es lo que hace un *canary leak*, y es la razón por la que los retos modernos combinan fuga y desbordamiento.

Compilar dos veces, con y sin protecciones, no es una manía del curso: es la única forma de ver el mecanismo. El binario protegido enseña la defensa; el desprotegido enseña el fallo. Analizar solo el primero deja la sensación de que «no pasa nada», y analizar solo el segundo da una imagen anticuada de lo que se puede hacer hoy.

Existe además una defensa silenciosa: la **página de guarda** al final de la pila. Si el desbordamiento llega hasta ella, el proceso muere por acceso inválido incluso antes de ejecutar el `ret`. Se ve en el mapa como un hueco sin permisos.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuál de las cuatro defensas actúa en tiempo de compilación y cuáles en tiempo de ejecución?</summary>

El canario se inserta al compilar; NX, ASLR y RELRO actúan al cargar y ejecutar.

</details>

## Lo que acabas de aprender

Un buffer local vive en el marco, a distancia conocida de la dirección de retorno. Una copia sin límite escribe de más, pisa el `rbp`, la vuelta y lo que haya arriba. El canario lo detecta, NX impide ejecutar la pila y ASLR complica saber a dónde saltar.

Ese es el mecanismo del taller T0, y la razón por la que el curso insiste en compilar con y sin protecciones: entender el fallo exige verlo sin red.

Queda un detalle que aparece en todos los análisis reales: el desbordamiento no tiene por qué ser de una cadena. Un `memcpy` con tamaño calculado, un índice fuera de rango o un `scanf("%s")` producen exactamente el mismo efecto. La cadena y el `strcpy` son solo la forma más fácil de enseñarlo y de reproducirlo en un laboratorio.

## Ejercicios

1. Calcula el offset exacto a la dirección de retorno para `buf[16]` y compruébalo con un patrón cíclico.
2. Compila con `-fstack-protector-all` y localiza el canario en el listado.
3. Sustituye `strcpy` por `snprintf` y comprueba que el desbordamiento desaparece.

## Para profundizar

- Taller T0: explotación de binarios propios, `ret2win` y ROP.
- Taller T4: cargar un payload en memoria ejecutable.
- `man 3 strcpy`, `man 3 snprintf`.

## Fuentes

- System V ABI, §3.4 (marco de pila).
- Salidas capturadas con GCC 14.2.0 y GDB 16.3 sobre `labs/calc/stack.c`.
