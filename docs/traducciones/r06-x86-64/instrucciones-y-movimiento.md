# R06 · Instrucciones, movimiento de datos y direccionamiento

> **Adaptación al castellano.** Original: «x86-64 Assembly Language Programming with Ubuntu», de **Ed Jorgensen**, secciones **7.1, 7.2, 7.3 y 8.1**. Obra completa en [LibreTexts Commons](https://commons.libretexts.org/book/eng-19854), bajo **CC BY-NC-SA 4.0**.
> Traducción y adaptación: curso de Reverse Engineering, 2026. Cambios: traducción, unión de secciones y notas del curso al final.
> Esta adaptación se distribuye bajo **CC BY-NC-SA 4.0**, con atribución al autor.

## 7.1 — Convenciones de notación

Una instrucción consta de la operación (`add`, `sub`, `mov`…) y los **operandos**, que indican de dónde salen los datos y dónde va el resultado.

| Notación | Descripción |
|---|---|
| `<reg>` | Operando registro. Debe ser un registro. |
| `<reg8>`, `<reg16>`, `<reg32>`, `<reg64>` | Registro con tamaño concreto: `reg8` = byte (`al`, `bl`…), `reg32` = doble palabra (`eax`, `ebx`…). |
| `<dest>` | Operando destino. Puede ser registro o memoria; su contenido **se sobrescribe** con el resultado. |
| `<RX dest>` | Registro destino de coma flotante; también se sobrescribe. |
| `<src>` | Operando fuente. Su valor **no cambia** tras la instrucción. |
| `<imm>` | Valor inmediato, en decimal, hexadecimal, octal o binario. |
| `<mem>` | Posición de memoria: nombre de variable o referencia indirecta (una dirección). |
| `<op>`, `<operand>` | Operando, registro o memoria. |
| `<op8>`, `<op16>`, `<op32>`, `<op64>` | Operando con tamaño concreto. |

## 7.2 — Movimiento de datos: `mov`

Normalmente los datos hay que llevarlos de la RAM a un registro para operar con ellos, y después devolver el resultado a una variable. Eso se hace con `mov`:

```asm
mov <dest>, <src>
```

Reglas que el autor destaca:

- El valor de la fuente **no cambia**.
- Destino y fuente deben ser **del mismo tamaño** (ambos byte, ambos word…).
- El destino **no puede ser un inmediato**.
- **Los dos operandos no pueden ser memoria**; si hace falta memoria a memoria, se usan dos instrucciones.
- Si el destino es un registro de **doble palabra** y la fuente también, la mitad alta del registro de 64 bits **se pone a cero**. Solo aplica a registros enteros de 32 bits.

```asm
mov eax, 100      ; eax = 0x00000064
mov rcx, -1       ; rcx = 0xffffffffffffffff
mov ecx, eax      ; ecx = 0x00000064, y la mitad alta de rcx se pone a 0
```

## 7.3 — Direcciones y valores

La única forma de acceder a memoria es con **corchetes**. Omitirlos no accede a memoria: obtiene la **dirección** del elemento.

```asm
mov rax, qword [var1]   ; valor de var1 en rax
mov rax, var1           ; dirección de var1 en rax
```

Como omitir los corchetes **no es un error**, el ensamblador no avisa: de ahí vienen muchos despistes.

La dirección también se puede obtener con **`lea`** (*load effective address*):

```asm
lea rcx, byte [bvar]    ; dirección de bvar en rcx
lea rsi, dword [dVar]
```

## 8.1 — Modos de direccionamiento

En una arquitectura de 64 bits las direcciones necesitan 64 bits.

Cuando se accede a memoria, muchas veces el tamaño se deduce del otro operando:

```asm
mov eax, [rbx]     ; doble palabra
```

Pero otras veces es ambiguo y hay que indicarlo:

```asm
inc byte [rbx]
inc word [rbx]
inc dword [rbx]
```

Sin el calificador, `inc [rbx]` es un error.

### Modo registro

El operando es un registro de la CPU:

```asm
mov eax, ebx
```

### Modo inmediato

El operando es un valor inmediato:

```asm
mov eax, 123
```

### Modo memoria

El operando está en memoria y se accede con corchetes y un tamaño explícito cuando hace falta.

---

## Notas del curso (no forman parte del original)

- **Por qué `mov ecx, eax` es un clásico del reversing**: el cero extendido de la mitad alta explica por qué el compilador usa `eax` cuando quiere un valor limpio de 64 bits. Si no lo sabes, parece que el registro «se corrompe».
- **`lea` como aritmética**: el libro la presenta para obtener direcciones; el compilador la usa además para multiplicar (`lea rax,[rax*4+...]`) sin tocar memoria. Eso está en el módulo 02.
- **Corchetes en el desensamblado**: `mov rax, [rbx]` frente a `mov rax, rbx` es la diferencia entre leer memoria y copiar un puntero. Confundirlo arruina el análisis de una estructura.
- **Modo memoria con desplazamiento**: el libro desarrolla `[base + índice*escala + desplazamiento]` en el capítulo 8; aquí solo se resume lo necesario para leer un listado.
- **Dónde se usa**: módulo 02 (instrucciones y direccionamiento) y módulo 07 (lectura de listados).
