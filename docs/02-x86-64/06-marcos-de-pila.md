# Marcos de pila: el mapa de una llamada

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 02/04

```text
0x7ffc...d120: 0x00007ffc9cb7d140   <- rbp guardado
0x7ffc...d128: 0x00000000004011c6   <- dirección de vuelta
0x7ffc...d130: 0x0000000000000007   <- 7.º argumento
0x7ffc...d138: 0x0000000000000008   <- 8.º argumento
```

Ese es el marco de `con_locales` tal y como está en memoria mientras la función se ejecuta. Arriba, el `rbp` del llamador; después, la dirección a la que hay que volver; después, los argumentos que no caben en registros. Esta página construye ese mapa paso a paso y explica para qué sirve cada hueco.

## Qué vas a saber hacer

- Dibujar el marco de una función a partir de su prólogo.
- Localizar variables locales y argumentos 7+ respecto a `rbp`.
- Leer un marco en `gdb` sin depurar a ciegas.
- Explicar el epílogo y qué pasa si se corrompe el marco.

## El artefacto

`labs/calc/frame.c` define una función con ocho argumentos y cuatro locales:

```c
long con_locales(long a, long b, long c, long d,
                 long e, long f, long g, long h) {
    long x = a + b, y = c + d, z = e + f, w = g + h;
    return x + y + z + w;
}
```

```bash
cd labs/calc
gcc -O0 -g -no-pie -fno-pie -Wall frame.c -o frame
./frame
```

Salida:

```text
36
```

## Paso 1 — El prólogo

```bash
objdump -d -M intel ./frame | sed -n '/<con_locales>:/,+2p'
```

**Antes de ejecutarlo.** `push rbp; mov rbp,rsp` reserva el marco. ¿Dónde está el `sub rsp` que reserva espacio para las locales?

**Qué deberías ver.**

```text
0000000000401126 <con_locales>:
  401126: 55                  push   rbp
  401127: 48 89 e5            mov    rbp,rsp
```

No hay `sub rsp`. La función es **hoja** (no llama a nadie) y usa la red zone: los 128 bytes por debajo de `rsp` están disponibles sin reservar. Escribe hasta `[rbp-0x50]`, que cae dentro de ese margen.

`push rbp` guarda el marco del llamador y `mov rbp,rsp` fija la referencia: a partir de aquí, todo se direcciona respecto a `rbp`, positivo hacia arriba (argumentos y retorno) y negativo hacia abajo (locales).

<details class="checkpoint">
<summary>Checkpoint: Si la función llamara a `printf`, ¿podría seguir usando la red zone?</summary>

No: la llamada empujaría la dirección de retorno sobre esos bytes y los destruiría. Tendría que reservar con &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;sub rsp&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Paso 2 — Los seis argumentos se derraman

```bash
objdump -d -M intel ./frame | grep "QWORD PTR \[rbp-0x" | head -6
```

**Antes de ejecutarlo.** Los argumentos llegan en `rdi`…`r9`. ¿Por qué el compilador los copia a la pila?

**Qué deberías ver.**

```text
  40112a: 48 89 7d d8         mov    QWORD PTR [rbp-0x28],rdi
  40112e: 48 89 75 d0         mov    QWORD PTR [rbp-0x30],rsi
  401132: 48 89 55 c8         mov    QWORD PTR [rbp-0x38],rdx
  401136: 48 89 4d c0         mov    QWORD PTR [rbp-0x40],rcx
  40113a: 4c 89 45 b8         mov    QWORD PTR [rbp-0x48],r8
  40113e: 4c 89 4d b0         mov    QWORD PTR [rbp-0x50],r9
```

Con `-O0`, el compilador trata cada argumento como una variable más y lo guarda en el marco. Eso permite direccionarlo, modificarlo y verlo en el depurador con nombre y todo, a cambio de seis escrituras que en `-O2` desaparecen.

Fíjate en el orden: `rdi` acaba en `[rbp-0x28]`, `rsi` en `[rbp-0x30]`, y así hasta `r9` en `[rbp-0x50]`. Las locales empiezan en `[rbp-0x8]`, por encima de los argumentos derramados.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `[rbp-0x8]` es la primera local y no `[rbp-0x4]`?</summary>

Porque cada local es un &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;long&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; de 8 bytes; las locales se empaquetan desde &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;rbp-0x8&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; hacia abajo en bloques de 8.

</details>

## Paso 3 — Los argumentos 7 y 8 están arriba

```bash
objdump -d -M intel ./frame | grep -A2 "40116f"
```

**Antes de ejecutarlo.** `g` y `h` no caben en registros. ¿Dónde los busca la función?

**Qué deberías ver.**

```text
  40116f: 48 8b 55 10         mov    rdx,QWORD PTR [rbp+0x10]
  401173: 48 8b 45 18         mov    rax,QWORD PTR [rbp+0x18]
  401177: 48 01 d0            add    rax,rdx
```

`[rbp+0x10]` y `[rbp+0x18]`: por encima del `rbp` guardado (`[rbp]`) y de la dirección de retorno (`[rbp+8]`). Ese es el motivo de que el orden de los `push` en el llamador importe: el que se empuja último queda en la dirección más baja y se lee primero.

La regla general: `[rbp+8]` es la vuelta, `[rbp+0x10]` el séptimo argumento, `[rbp+0x18]` el octavo, y así sucesivamente.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuál es el desplazamiento del noveno argumento?</summary>

<code>[rbp+0x20]</code>.

</details>

## Paso 4 — Ver el marco en `gdb`

```bash
gdb -q -batch ./frame -ex "b con_locales" -ex run -ex "info frame" \
  -ex "x/6gx \$rbp-0x10"
```

**Antes de ejecutarlo.** En el punto de entrada, `rbp` todavía no se ha movido. ¿Qué contiene entonces `[rbp]`?

**Qué deberías ver.**

```text
Locals at 0x7ffc9cb7d120, Previous frame's sp is 0x7ffc9cb7d130
Saved registers:
 rbp at 0x7ffc9cb7d120, rip at 0x7ffc9cb7d128
0x7ffc9cb7d120: 0x00007ffc9cb7d140  0x00000000004011c6
0x7ffc9cb7d130: 0x0000000000000007  0x0000000000000008
```

El breakpoint cae en la primera instrucción, antes del prólogo, así que `rbp` aún apunta al marco del llamador. Aun así, la estructura ya se ve: en `[rbp]` el `rbp` anterior, en `[rbp+8]` la dirección de vuelta (`0x4011c6`, dentro de `main`), y en `[rbp+0x10]`/`[rbp+0x18]` los valores 7 y 8.

`info frame` lo confirma con nombres: `Saved registers: rbp at …, rip at …`.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué la dirección de vuelta está en `[rbp+8]` y no en `[rbp+16]`?</summary>

Porque el &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;call&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; empuja la dirección de retorno justo después del &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;rbp&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; guardado, y cada hueco es de 8 bytes.

</details>

## Paso 5 — El epílogo

```bash
objdump -d -M intel ./frame | sed -n '/<con_locales>:/,/^$/p' | tail -3
```

**Antes de ejecutarlo.** Si el prólogo fue `push rbp; mov rbp,rsp`, ¿qué dos instrucciones deshacen exactamente eso?

**Qué deberías ver.**

```text
  401197: 5d                  pop    rbp
  401198: c3                  ret
```

`pop rbp` recupera el marco del llamador y `ret` saca la dirección de vuelta. Como no hubo `sub rsp`, no hace falta `add rsp`: la pila vuelve sola a la posición correcta.

Cuando sí hay reserva, el compilador usa `leave` (equivalente a `mov rsp,rbp; pop rbp`) o `add rsp,N` seguido de `pop`. Las tres formas hacen lo mismo: dejar `rsp` y `rbp` como estaban.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dos cosas debe restaurar un epílogo para que el `ret` funcione?</summary>

<code>rsp</code> y <code>rbp</code>: sin ellos, <code>ret</code> leería una dirección equivocada.

</details>

## Paso 6 — El mapa completo

Con los datos de los pasos anteriores se puede volcar el marco entero y comprobar que cada hueco está donde dice la teoría:

```bash
gdb -q -batch ./frame -ex "b con_locales" -ex run -ex "x/8gx \$rbp-0x10"
```

**Antes de ejecutarlo.** Ocho quadwords desde `rbp-0x10`: ¿cuántos son locales y cuántos pertenecen al llamador?

**Qué deberías ver.**

```text
0x7fff64b9c330: 0x0000000000000000  0x0000000000000000
0x7fff64b9c340: 0x00007fff64b9c360  0x00000000004011c6
0x7fff64b9c350: 0x0000000000000007  0x0000000000000008
0x7fff64b9c360: 0x0000000000000001  0x00007cc79bdf6ca8
```

Las dos primeras líneas están por debajo de `rbp`: son las locales (aún a cero en el punto de entrada). La tercera contiene el `rbp` guardado y la dirección de vuelta. La cuarta, los argumentos 7 y 8. La última ya pertenece al marco de `main` y contiene su primer dato y un puntero del entorno.

Ese volcado es la prueba de que el mapa no es una convención abstracta: está en memoria y se puede leer.

El dibujo completo queda así:

```text
        dirección alta
        +------------------+
        |  argumento 9     |  [rbp+0x20]
        |  argumento 8     |  [rbp+0x18]
        |  argumento 7     |  [rbp+0x10]
        |  dirección ret.  |  [rbp+0x8]
rbp ->  |  rbp anterior    |  [rbp]
        |  local w         |  [rbp-0x8]
        |  local z         |  [rbp-0x10]
        |  local y         |  [rbp-0x18]
        |  local x         |  [rbp-0x20]
        |  argumento a     |  [rbp-0x28]
        |  ...             |
        |  argumento f     |  [rbp-0x50]
        +------------------+
        dirección baja
```

<details class="checkpoint">
<summary>Checkpoint: En el volcado, ¿qué dirección ocupa el octavo argumento y por qué está por encima de la de retorno?</summary>

En &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;[rbp+0x30]&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;: los argumentos más allá del sexto se pasan en la pila del llamador, por encima de la dirección de retorno.

</details>

Ese dibujo es el que hay que tener en la cabeza al leer un listado: todo lo que está por encima de `rbp` lo puso el llamador; todo lo que está por debajo, la función.

Y explica la explotación clásica: si un `strcpy` escribe más allá de una local, el primer dato que alcanza es la dirección de retorno en `[rbp+8]`. Cambiarla cambia a dónde vuelve el `ret`. Eso es el taller T0.

## Lo que acabas de aprender

El marco es una convención de disposición, no una instrucción: `rbp` marca el límite, las locales van hacia abajo y los argumentos sobrantes y la vuelta hacia arriba. El prólogo lo crea, el epílogo lo deshace y el `ret` consume la dirección de vuelta.

Sin `sub rsp`, la función hoja usa la red zone; con llamadas, reserva explícita. En ambos casos el mapa es el mismo y se puede leer en `gdb` con `info frame` y un volcado de memoria.

Hay dos detalles que conviene añadir al mapa. El primero es que `rbp` como referencia es opcional: con `-O2` y `-fomit-frame-pointer`, el compilador usa `rsp` y el marco deja de ser legible a simple vista. El binario sigue funcionando, pero el análisis se complica y por eso el curso usa `-O0` y `-g`.

El segundo es el **unwinding**. Cuando una excepción o un depurador necesita reconstruir la cadena de llamadas, no puede fiarse de `rbp`; usa la información `.eh_frame` que genera el compilador. Esa información describe, instrucción a instrucción, cuánto ha cambiado `rsp` y dónde están los registros guardados. Sin ella, un `backtrace` en un binario optimizado es adivinación.

Merece la pena fijarse también en que todos los huecos son de 8 bytes, incluso cuando la variable es de 4. La razón es la alineación: el procesador lee más rápido si cada valor empieza en un múltiplo de su tamaño, y el compilador redondea el marco entero a 16 alineando `rsp`. Por eso un `int` puede ocupar 8 bytes en la pila y no pasa nada: el hueco extra es relleno, no un error.

Por último, el orden de las locales es arbitrario pero estable: el compilador las coloca de arriba abajo según las va necesitando, y puede reutilizar huecos cuando dos variables no coexisten. Por eso dos funciones parecidas pueden tener desplazamientos distintos y no significa que una esté mal compilada.

## Ejercicios

1. Añade una llamada a `printf` dentro de `con_locales` y comprueba que aparece `sub rsp`.
2. Cambia las locales a `int` y explica por qué los desplazamientos cambian de 8 en 8 a 4 en 4.
3. Escribe una función con doce argumentos y localiza el duodécimo en el marco.

## Para profundizar

- System V ABI, §3.4.1 (stack frame layout): https://gitlab.com/x86-psABIs/x86-64-ABI
- Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*, capítulo 9: https://commons.libretexts.org/book/eng-19854
- Taller T0: qué pasa cuando se escribe por encima de `[rbp+8]`.

## La pila crece hacia abajo, el montón hacia arriba

El registro `rsp` apunta a la cima de la pila, y la pila **crece hacia direcciones menores**: un `push` resta 8 a `rsp` antes de escribir. El montón (*heap*), donde viven las reservas dinámicas, crece en sentido contrario, hacia direcciones mayores.

Esa disposición no es arbitraria: permite que ambos crezcan el uno hacia el otro y aprovechen el espacio libre entre ellos. Un programa con mucha pila y poco montón funciona, y al revés también. Si llegan a encontrarse, no queda memoria y el proceso muere.

Para el análisis, la consecuencia es que las variables locales están en direcciones **menores** que `rbp` y los argumentos de pila en direcciones **mayores**. Dibujar el marco con esa orientación evita la mitad de los errores de lectura.

> **Procedencia.** Adaptado de Ed Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*, §9.2–9.3 (CC BY-NC-SA 4.0). Traducción y cambios: curso de Reverse Engineering, 2026. https://commons.libretexts.org/book/eng-19854
## Fuentes

- System V ABI, AMD64 Supplement, §3.4.
- Ed Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*, §9.2–9.3, CC BY-NC-SA 4.0.
- Salidas capturadas con GCC 14.2.0, binutils 2.44 y GDB 16.3 sobre `labs/calc/frame.c`.
