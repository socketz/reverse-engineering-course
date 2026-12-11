# T4 — Los cuatro fallos clásicos del cargador

**Nivel:** intermedio · **Duración:** 2 h

Cuando un cargador falla, el síntoma casi siempre es el mismo: `SIGSEGV` sin línea de C. Estas son las cuatro causas que explican la mayoría de los casos, con la forma de distinguirlas.

## 1. Olvidar `mprotect`

El proceso muere al saltar, con la región en RW. Se reconoce porque el `printf` del cargador se imprime y el fallo ocurre exactamente en la llamada.

```bash
./loader rw
```

La comprobación es mirar los permisos en `/proc/<pid>/maps`: si la línea del payload termina en `rw-` y no en `r-x`, falta el cambio de permisos.

## 2. Ejecutar la pila

```bash
./loader stack
```

El buffer existe, los bytes están bien y aun así muere. La pila es `rw-`, nunca `r-x`. No hay cargador que arregle esto sin `mprotect` sobre la página de la pila, y hacerlo suele estar prohibido.

## 3. Truncar el payload por un cero

El payload de este taller contiene ceros: `mov rax,1` se codifica `48 c7 c0 01 00 00 00`. Si se copia con `strcpy`, la copia termina en el primer `00` y solo llegan siete bytes.

El síntoma es distinto: no hay `SIGSEGV` en el salto, sino `SIGILL` o ejecución de basura, porque las instrucciones están cortadas a la mitad. Se detecta comparando `sizeof(payload_bin)` con la longitud que devuelve `strlen` del bloque.

## 4. Desalinear la pila

La ABI exige que `rsp` sea múltiplo de 16 en el momento del `call`. Un payload que usa SSE (`movaps`) o llama a libc revienta si llega desalineado, y el depurador señala una instrucción del payload que no tiene nada que ver.

Se comprueba en el breakpoint anterior al salto: `p/x $rsp` debe terminar en `0`. Si no, hay que ajustar con `and rsp, -16` antes de llamar, sabiendo que se pierde la dirección de retorno original.

## Cómo separarlos en dos minutos

| Síntoma | Causa probable |
|---|---|
| Muere en el salto, sin mensaje | `mprotect` ausente o pila ejecutada |
| `SIGILL` o instrucciones raras | payload truncado por un cero |
| Muere dentro, en una instrucción del payload | desalineación o registro mal inicializado |
| Funciona con el depurador y falla fuera | ASLR o entorno distinto |

La última fila es la trampa habitual: `gdb` desactiva ASLR por defecto, así que un cargador que depende de una dirección fija funciona ahí y falla en la shell.

## Ejercicio

Rompe el cargador de las cuatro formas, una cada vez, y anota el síntoma exacto de cada una. Después escribe una función `diagnostico()` que imprima los permisos de la región desde `/proc/self/maps` antes del salto.

## Para profundizar

- `man 5 proc` para el formato de `maps`.
- System V ABI, §3.2.2, sobre la alineación de la pila.
- Taller T0 para el caso sin cargador: desviar el `ret`.
