# Ejercicios: cinco listados resueltos

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 02/01 a 02/08

```text
  401130: f7 d0            not    eax
  401132: 83 e0 01         and    eax,0x1
```

Dos instrucciones para responder «¿es par?». No hay `%`, no hay `div`, no hay comparación: el compilador ha negado el valor y ha mirado el bit menos significativo. Reconstruir la función a partir de ahí es el ejercicio completo, y es lo que se hace en esta página cinco veces.

## Qué vas a saber hacer

- Reconstruir en C funciones cortas a partir de su listado.
- Reconocer bucles, recursión y accesos a memoria sin ejecutar el binario.
- Explicar optimizaciones que el compilador aplica incluso con `-O0`.
- Justificar cada línea de la reconstrucción con la instrucción que la soporta.

## El artefacto

`labs/calc/ejercicios.c` contiene diez funciones. Se compila con las flags del curso:

```bash
cd labs/calc
gcc -O0 -g -no-pie -fno-pie -Wall ejercicios.c -o ejercicios
./ejercicios
```

Salida:

```text
1 7 10 10 120 4 2 16
```

Cada paso resuelve una función; al final quedan cinco propuestas sin resolver.

## Paso 1 — Dos instrucciones, una pregunta

```bash
objdump -d -M intel ./ejercicios | sed -n '/<es_par>:/,/^$/p'
```

**Antes de ejecutarlo.** ¿Qué operación convierte «el bit 0 está a cero» en un valor 0 o 1?

**Qué deberías ver.**

```text
0000000000401126 <es_par>:
  401126: 55               push   rbp
  401127: 48 89 e5         mov    rbp,rsp
  40112a: 89 7d fc         mov    DWORD PTR [rbp-0x4],edi
  40112d: 8b 45 fc         mov    eax,DWORD PTR [rbp-0x4]
  401130: f7 d0            not    eax
  401132: 83 e0 01         and    eax,0x1
```

`not eax` invierte todos los bits; `and eax,1` deja solo el bit 0. Si `x` es par, su bit 0 es 0, `not` lo pone a 1 y `and` devuelve 1. Si es impar, devuelve 0.

La reconstrucción es `return (x & 1) == 0;` o, equivalentemente, `return !(x & 1);`. El compilador ha elegido la forma `(~x) & 1` porque evita el `cmp` y el `sete`: dos instrucciones frente a tres.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué devolvería `not eax; and eax,1` para `x = 3`?</summary>

<code>x = 3</code> es impar: <code>not</code> deja el bit 0 a 0 y <code>and</code> devuelve 0.

</details>

## Paso 2 — Un `while` con el decremento dentro

```bash
objdump -d -M intel ./ejercicios | sed -n '/<cuenta_atras>:/,/^$/p'
```

**Antes de ejecutarlo.** El nombre sugiere un bucle descendente que suma. ¿Dónde esperas el `sub`?

**Qué deberías ver.**

```text
000000000040114a <cuenta_atras>:
  40114a: 55               push   rbp
  40114b: 48 89 e5         mov    rbp,rsp
  40114e: 89 7d ec         mov    DWORD PTR [rbp-0x14],edi
  401151: c7 45 fc 00 00 00 00   mov    DWORD PTR [rbp-0x4],0x0
  401158: eb 0a            jmp    401164 <cuenta_atras+0x1a>
  40115a: 8b 45 ec         mov    eax,DWORD PTR [rbp-0x14]
  40115d: 01 45 fc         add    DWORD PTR [rbp-0x4],eax
  401160: 83 6d ec 01      sub    DWORD PTR [rbp-0x14],0x1
  401164: 83 7d ec 00      cmp    DWORD PTR [rbp-0x14],0x0
  401168: 7f f0            jg     40115a <cuenta_atras+0x10>
```

La estructura es `while (n > 0) { s += n; n--; }`, con la condición al final y el `jmp` inicial para no ejecutar el cuerpo si `n <= 0`. El `jg` es con signo, porque `n` es `int`.

La reconstrucción: `int s = 0; while (n > 0) { s += n; n--; } return s;`.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué cambiaría si `n` fuera `unsigned`?</summary>

Cambiaría el salto: &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;jg&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; pasaría a &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;ja&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;, y el decremento seguiría igual.

</details>

## Paso 3 — Dividir entre 10 sin `div`

```bash
objdump -d -M intel ./ejercicios | sed -n '/<suma_digitos>:/,/^$/p' | sed -n '7,17p'
```

**Antes de ejecutarlo.** El código calcula `n % 10` y `n / 10`. ¿Qué instrucción esperas para la división?

**Qué deberías ver.**

```text
  40117f: 8b 4d ec         mov    ecx,DWORD PTR [rbp-0x14]
  401182: 48 63 c1         movsxd rax,ecx
  401185: 48 69 c0 67 66 66 66   imul   rax,rax,0x66666667
  40118c: 48 c1 e8 20      shr    rax,0x20
  401190: 89 c2            mov    edx,eax
  401192: c1 fa 02         sar    edx,0x2
  401195: 89 c8            mov    eax,ecx
  401197: c1 f8 1f         sar    eax,0x1f
  40119a: 29 c2            sub    edx,eax
```

No hay `div`. El compilador ha sustituido la división por una multiplicación por una constante mágica (`0x66666667`), un desplazamiento y una corrección de signo. Es la técnica clásica para dividir enteros por constantes: se multiplica por el inverso y se ajusta.

El resto se obtiene después: `n - (n/10)*10`, que es lo que hacen `shl`, `add` y `sub` en las líneas siguientes.

Para el análisis, la consecuencia es importante: **si no ves `div`, no significa que no haya división**. Busca `imul` con constantes raras y desplazamientos.

La constante `0x66666667` es `2^34 / 10` redondeada hacia arriba. Multiplicar por ella y quedarse con la mitad alta equivale a dividir entre 10 para un rango amplio de enteros. El `sar` final corrige el signo, y el `sub edx,eax` ajusta el truncamiento hacia cero. No hace falta memorizar la constante: basta reconocer el patrón «imul + shr 32 + sar + corrección».

El resto de la función repite el proceso al revés: `eax = n/10`, `eax*10` con `shl` y `add`, y `sub` para obtener `n % 10`. Todo eso sustituye a un `div` que tarda veinte ciclos por una secuencia de tres o cuatro instrucciones.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `sar` y no `shr` después de la multiplicación?</summary>

Porque &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;n&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; es &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;int&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; con signo y la división debe redondear hacia cero; &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;shr&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; rellenaría con ceros y daría mal los negativos.

</details>

## Paso 4 — Recursión con un registro preservado

```bash
objdump -d -M intel ./ejercicios | sed -n '/<factorial>:/,/^$/p'
```

**Antes de ejecutarlo.** Una función recursiva se llama a sí misma. ¿Qué debe guardar antes de la llamada para no perder el valor de `n`?

**Qué deberías ver.**

```text
000000000040124c <factorial>:
  40124c: 55               push   rbp
  40124d: 48 89 e5         mov    rbp,rsp
  401250: 53               push   rbx
  401251: 48 83 ec 18      sub    rsp,0x18
  401255: 89 7d ec         mov    DWORD PTR [rbp-0x14],edi
  401258: 83 7d ec 01      cmp    DWORD PTR [rbp-0x14],0x1
  40125c: 7e 19            jle    401277 <factorial+0x2b>
  40125e: 8b 45 ec         mov    eax,DWORD PTR [rbp-0x14]
  401261: 48 63 d8         movsxd rbx,eax
  401264: 8b 45 ec         mov    eax,DWORD PTR [rbp-0x14]
  401267: 83 e8 01         sub    eax,0x1
  40126a: 89 c7            mov    edi,eax
  40126c: e8 db ff ff ff   call   40124c <factorial>
  401271: 48 0f af c3      imul   rax,rbx
```

`push rbx` al principio y `mov rbx,[rbp-0x8]` antes del `leave` son la prueba de que `rbx` se usa para guardar `n` durante la llamada recursiva. `rbx` es callee-saved, así que la función está obligada a restaurarlo.

La reconstrucción: `return n <= 1 ? 1 : (long)n * factorial(n - 1);`. El `imul` de 64 bits aparece porque el tipo de retorno es `long`.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué pasaría si el compilador guardara `n` en `rcx` en lugar de `rbx`?</summary>

Se perdería: &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;rcx&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; es caller-saved y la llamada recursiva puede sobrescribirlo.

</details>

## Paso 5 — Un `strlen` escrito a mano

```bash
objdump -d -M intel ./ejercicios | sed -n '/<longitud>:/,/^$/p'
```

**Antes de ejecutarlo.** Una cadena termina en `\0`. ¿Cómo se comprueba un byte sin cargarlo entero?

**Qué deberías ver.**

```text
  401292: eb 05            jmp    401299 <longitud+0x17>
  401294: 48 83 45 f8 01   add    QWORD PTR [rbp-0x8],0x1
  401299: 48 8b 55 e8      mov    rdx,QWORD PTR [rbp-0x18]
  40129d: 48 8b 45 f8      mov    rax,QWORD PTR [rbp-0x8]
  4012a1: 48 01 d0         add    rax,rdx
  4012a4: 0f b6 00         movzx  eax,BYTE PTR [rax]
  4012a7: 84 c0            test   al,al
  4012a9: 75 e9            jne    401294 <longitud+0x12>
```

`movzx eax,BYTE PTR [rax]` carga un solo byte y rellena con ceros; `test al,al` comprueba si es cero sin modificar nada; `jne` repite mientras no lo sea.

Ese `test al,al` es el idioma universal para «¿es cero?» y aparece en todas las implementaciones de `strlen`, `strcmp` y compañía. La variante optimizada de la libc lo hace con instrucciones vectoriales, pero la idea es la misma: avanzar hasta encontrar un byte nulo.

La reconstrucción es `size_t n = 0; while (s[n]) n++; return n;`. El `jmp` inicial comprueba la condición antes de entrar, así que una cadena vacía devuelve 0 sin ejecutar el incremento.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué `movzx` y no `mov eax,[rax]`?</summary>

Porque &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;movzx&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; carga un byte y limpia el resto; &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;mov eax,[rax]&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; cargaría cuatro bytes y leería fuera de la cadena.

</details>

## Cómo se afronta un listado desconocido

Los cinco casos anteriores comparten un método que conviene hacer explícito. Primero se identifica la firma: qué registros se leen al entrar y cuál se escribe al salir. Eso da el número y el tipo de argumentos y el tipo de retorno, sin necesidad de símbolos.

Después se busca la estructura: un `jmp` hacia adelante suele ser un `if` o un `while`; un salto hacia atrás, un bucle; una llamada a la propia dirección, recursión. Las variables locales se reconocen por los accesos a `[rbp-N]`, y los argumentos sobrantes por `[rbp+N]`.

Por último se nombra lo que se entiende: renombrar `[rbp-0x4]` como `suma` o `contador` es la mitad del trabajo. En Ghidra eso se hace con `L`, y el decompilador mejora en cuanto los tipos son correctos.

Si el listado no cuadra, casi siempre hay una optimización de por medio: división por constante, `cmov` en lugar de salto, o una función en línea que ya no existe. Buscar el patrón, no la instrucción exacta, es lo que separa al que lee listados del que los interpreta.

## Ejercicios propuestos

Resuelve estas cinco sin mirar el fuente. El listado se obtiene igual, cambiando el nombre de la función.

1. `valor_abs`: busca el `neg` y el `cmovs` o el salto condicional.
2. `buscar`: un bucle con dos condiciones; localiza el `return -1`.
3. `intercambia`: dos cargas y dos almacenes a través de punteros.
4. `max_array`: inicialización con `[rdi]` y comparación en el bucle.
5. `es_par` compilado con `-O2`: comprueba si sigue usando `not`/`and` o aparece `test`/`sete`.

## Soluciones de los ejercicios propuestos

1. `return x < 0 ? -x : x;` — el `neg` se aplica solo en la rama negativa.
2. `for (i = 0; i < n; i++) if (v[i] == clave) return i; return -1;` — dos `cmp` por iteración y un `mov eax,-1` al final.
3. `t = *a; *a = *b; *b = t;` — `mov eax,[rdi]`, `mov edx,[rsi]`, `mov [rdi],edx`, `mov [rsi],eax`.
4. `m = v[0]; for (i = 1; i < n; i++) if (v[i] > m) m = v[i];` — el `mov eax,[rdi]` inicial es la pista.
5. Con `-O2` suele quedar `not eax; and eax,1`, igual que en `-O0`: la secuencia ya es óptima.

## Para profundizar

- Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*, capítulo 8: https://commons.libretexts.org/book/eng-19854
- Hacker's Delight, capítulo 10: división por constantes.
- Módulo 07 para resolver binarios completos, no funciones sueltas.

## Fuentes

- Ed Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*, §8.3, CC BY-NC-SA 4.0.
- Salidas capturadas con GCC 14.2.0 y binutils 2.44 sobre `labs/calc/ejercicios.c`.
