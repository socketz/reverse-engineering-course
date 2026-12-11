# R06 · La pila del proceso: instrucciones e implementación

> **Adaptación al castellano.** Original: «x86-64 Assembly Language Programming with Ubuntu», de **Ed Jorgensen**, secciones **9.2 Stack Instructions** y **9.3 Stack Implementation**. Obra completa en [LibreTexts Commons](https://commons.libretexts.org/book/eng-19854), bajo **CC BY-NC-SA 4.0**.
> Traducción y adaptación: curso de Reverse Engineering, 2026. Cambios: traducción, unión de las dos secciones y notas del curso al final, separadas del texto adaptado.
> Esta adaptación se distribuye bajo **CC BY-NC-SA 4.0**, con atribución al autor.

## Instrucciones de pila

Una operación `push` pone cosas en la pila y una `pop` las saca. El formato es:

```asm
push <operando64>
pop  <operando64>
```

El operando puede ser un registro o memoria, pero **no se admite un inmediato**. En general, `push` y `pop` operan con el tamaño de la arquitectura; como x86-64 es de 64 bits, se empujan y sacan **quadwords**.

La pila está implementada **al revés** en memoria; las secciones siguientes explican por qué.

| Instrucción | Explicación |
|---|---|
| `push <op64>` | Empuja el operando de 64 bits. Primero ajusta `rsp` (`rsp - 8`) y después copia el operando a `[rsp]`. El operando **no** cambia. |
| `pop <op64>` | Saca el operando de 64 bits de la pila. Ajusta `rsp` (`rsp + 8`). El operando **se sobrescribe**. |

Ejemplos:

```asm
push rax
push qword [qVal]     ; empuja el valor
push qVal             ; empuja la dirección

pop rax
pop qword [qVal]
pop rsi
```

Si hay que empujar más de 64 bits, se necesitan varias operaciones. Aunque es posible empujar y sacar operandos menores de 64 bits, no se recomienda.

## Implementación de la pila

El registro `rsp` apunta a la **cima actual** de la pila en memoria. En esta arquitectura, como en la mayoría, la pila **crece hacia abajo**.

### Disposición en memoria

El **heap** es donde se colocan los datos asignados dinámicamente (por ejemplo, con `new` de C++ o `malloc()` de C). A medida que se crean datos en tiempo de ejecución, el heap suele **crecer hacia arriba**. La pila, en cambio, empieza en memoria alta y **crece hacia abajo**, y se usa para almacenar temporalmente información como los marcos de llamada de las funciones.

Un programa grande o una función recursiva puede consumir bastante pila. A medida que el heap y la pila se expanden, **crecen el uno hacia el otro**, para aprovechar mejor la memoria: un proceso que use mucha pila y poco heap funcionará, y otro con poca pila y mucho heap también. Si llegan a encontrarse, el programa se cae: no queda memoria disponible.

### Operaciones

Las operaciones básicas ajustan `rsp` durante su ejecución.

**push**:

1. `rsp` se decrementa en 8 (un quadword).
2. El operando se copia a `[rsp]`. El operando no se altera.

El orden importa: primero se reserva, después se escribe.

**pop**:

1. Se lee el valor en `[rsp]` (la cima actual).
2. `rsp` se incrementa en 8.
3. El valor se copia al operando, que queda sobrescrito.

---

## Notas del curso (no forman parte del original)

- **Por qué «al revés»**: si la pila creciera hacia arriba, el hueco entre pila y heap se cerraría por el mismo lado y el crecimiento dinámico sería menos flexible. Además, crecer hacia abajo permite que `rsp` apunte siempre a la cima sin llevar un índice aparte.
- **Lo que el libro no cubre y el curso sí**: la **red zone** de SysV (128 bytes bajo `rsp` que una función hoja puede usar sin reservar) y el **shadow space** de Microsoft x64 (32 bytes que reserva el llamador). Están en el módulo 02.
- **Error clásico al leer un listado**: confundir `push qword [qVal]` (empuja el valor) con `push qVal` (empuja la dirección). En el desensamblado se distinguen por los corchetes.
- **Puente con la explotación**: si un `push` puede escribir fuera de la pila, el desbordamiento sobrescribe la dirección de retorno. Eso es el taller T0.
- **Dónde se usa**: módulo 02 (marco de pila), módulo 04 (pila por hilo) y taller T0.
