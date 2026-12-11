# R06 · Aritmética entera, lógica y control de flujo

> **Adaptación al castellano.** Original: «x86-64 Assembly Language Programming with Ubuntu», de **Ed Jorgensen**, secciones **7.5, 7.6 y 7.7**. Obra completa en [LibreTexts Commons](https://commons.libretexts.org/book/eng-19854), bajo **CC BY-NC-SA 4.0**.
> Traducción y adaptación: curso de Reverse Engineering, 2026. Cambios: traducción, resumen de tablas y notas del curso al final.
> Esta adaptación se distribuye bajo **CC BY-NC-SA 4.0**, con atribución al autor.

## 7.5 — Instrucciones aritméticas enteras

Realizan sumas, restas, multiplicaciones y divisiones sobre valores enteros.

### Suma

La forma general es `add <dest>, <src>`. Suma los dos operandos y deja el resultado en el destino, sobrescribiéndolo; la fuente no cambia.

Reglas comunes a la mayoría de estas instrucciones:

- Destino y fuente deben ser **del mismo tamaño**.
- El destino **no puede ser un inmediato**.
- **Los dos operandos no pueden ser memoria**; si hace falta, dos instrucciones.

```asm
add rax, rbx          ; rax = rax + rbx
add eax, dword [n]    ; eax = eax + n
```

En muchas instrucciones el calificador de tamaño (`byte`, `word`, `dword`, `qword`) puede omitirse si el otro operando define el tamaño; el autor lo incluye por consistencia y buena práctica.

Además de `add`, existe **`inc`**, que suma uno al operando indicado.

### Resta

`sub <dest>, <src>` resta la fuente al destino y guarda el resultado en el destino. Existe **`dec`**, que resta uno.

### Multiplicación y división

El libro las trata con sus formas específicas (una de ellas usa `rax`/`rdx` implícitamente). Para el curso basta recordar dos cosas:

- La división usa registros implícitos y puede desbordar si el divisor es cero o el cociente no cabe.
- En el desensamblado, `imul` de dos operandos es la forma más frecuente en código de compilador; la de tres operandos aparece con constantes.

## 7.6 — Instrucciones lógicas

Operan bit a bit sobre los operandos:

| Instrucción | Operación | Resultado en |
|---|---|---|
| `and <dest>, <src>` | AND lógico | `<dest>` |
| `or <dest>, <src>` | OR lógico | `<dest>` |
| `xor <dest>, <src>` | XOR lógico | `<dest>` |
| `not <op>` | complemento a uno | `<op>` |

Las mismas reglas: destino no inmediato, dos operandos no pueden ser memoria, tamaños iguales.

```asm
and eax, 0x0F      ; conserva los 4 bits bajos
or  rcx, rdx
xor eax, eax       ; pone eax a cero (forma habitual de limpiar)
not bl
```

`xor eax, eax` es una de las instrucciones más reconocibles del código compilado: equivale a `eax = 0` y es más corta que `mov eax, 0`.

## 7.7 — Instrucciones de control

El control de programa son las estructuras básicas: `if` y bucles. En ensamblador **no existe** `if-then-else`: existen el **salto incondicional** y el **salto condicional**, que van a una etiqueta o no.

### Etiquetas

Una etiqueta es el destino de un salto. Convenciones que indica el autor:

- Empieza por una letra, sigue con letras, números o `_`, y termina en `:`.
- Se pueden usar otros caracteres iniciales (`$`, `#`, `@`…), pero tienen significado especial y no deben usarse.
- En `yasm` distinguen mayúsculas de minúsculas.
- Una etiqueta se define **una sola vez**.

```asm
loopStart:
last:
```

### Saltos

- **Incondicional**: `jmp etiqueta`.
- **Condicional**: salta según los flags que dejó una comparación o una operación aritmética (`je`, `jne`, `jg`, `jl`, `jge`, `jle`, `ja`, `jb`…).

El patrón que hay que reconocer:

```asm
cmp rax, rbx
jg  mayor        ; si rax > rbx (con signo)
```

Sin `cmp` (o `test`), el salto condicional usa los flags de la última operación que los modificó. Ese detalle explica muchos bugs de lectura: el `cmp` puede estar tres instrucciones antes.

---

## Notas del curso (no forman parte del original)

- **`add` frente a `lea`**: el compilador prefiere `lea` para sumas con desplazamiento porque no toca flags. Si ves `lea rax,[rax+rbx]`, es una suma silenciosa.
- **`xor eax, eax` y los flags**: además de poner a cero, deja ZF=1. Por eso a veces sustituye a un `cmp` con cero.
- **Saltos con signo y sin signo**: `jg` compara con signo; `ja`, sin signo. El libro presenta la familia completa; la diferencia práctica está en el módulo 02.
- **Bucles**: el compilador genera `cmp` + salto condicional + `inc`, o `dec` + `jnz`. Reconocer ese patrón es la mitad de leer un bucle.
- **Dónde se usa**: módulo 02 (instrucciones y flags) y módulo 07 (reconstrucción de lógica).
