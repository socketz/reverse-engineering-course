# R06 · Representación de datos: enteros, coma flotante y texto

> **Adaptación al castellano.** Original: «x86-64 Assembly Language Programming with Ubuntu», de **Ed Jorgensen**, secciones **3.1 a 3.4**. Obra completa en [LibreTexts Commons](https://commons.libretexts.org/book/eng-19854), bajo **CC BY-NC-SA 4.0**.
> Traducción y adaptación: curso de Reverse Engineering, 2026. Cambios: traducción, resumen de ejemplos y notas del curso al final.
> Esta adaptación se distribuye bajo **CC BY-NC-SA 4.0**, con atribución al autor.

## 3.1 — Representación de enteros

Los enteros se almacenan en **1, 2, 4 u 8 bytes**. El rango depende de si el valor es con signo o sin signo:

| Tamaño | Bytes | Rango sin signo | Rango con signo (complemento a dos) |
|---|---|---|---|
| 8 bits | 1 | 0 … 255 | −128 … 127 |
| 16 bits | 2 | 0 … 65.535 | −32.768 … 32.767 |
| 32 bits | 4 | 0 … 4.294.967.295 | −2.147.483.648 … 2.147.483.647 |
| 64 bits | 8 | 0 … 18.446.744.073.709.551.615 | −9.223.372.036.854.775.808 … 9.223.372.036.854.775.807 |

En general, para `n` bits, el rango sin signo es `0 … 2^n − 1` y el rango con signo es `−2^(n−1) … 2^(n−1) − 1`.

### Complemento a dos

Los valores con signo se representan en **complemento a dos** (*two's complement*):

1. Se escribe el valor absoluto en binario.
2. Se invierten todos los bits (complemento a uno).
3. Se suma 1.

Para 8 bits, el 1 es `0000 0001`; su complemento a dos (el −1) es `1111 1111`. Sumando ambos:

```text
  0000 0001
+ 1111 1111
-----------
1 0000 0000   → se descarta el acarreo, queda 0
```

Esa es la gracia del método: la suma funciona igual con signo y sin signo, y el hardware no necesita dos circuitos.

> El autor insiste en un punto: **el procesador no sabe si un valor es con signo o sin signo**. Los bits son los mismos; la interpretación la pone el programa (y las instrucciones que elige: `idiv` frente a `div`, `jg` frente a `ja`).

## 3.2 — Suma con y sin signo

La suma binaria es idéntica; lo que cambia es cuándo se considera que hay **desbordamiento**. Con signo, un resultado fuera de `−2^(n−1) … 2^(n−1) − 1` es incorrecto; sin signo, el acarreo final se descarta. No se desarrolla aquí: basta con saber que el flag de overflow y el de acarreo miden cosas distintas.

## 3.3 — Coma flotante (IEEE 754 de 32 bits)

La representación de los números en coma flotante es más compleja. El libro se centra en el estándar **IEEE 754 de 32 bits**:

- **1 bit de signo** (`s`): 0 positivo, 1 negativo.
- **8 bits de exponente**, con sesgo 127.
- **23 bits de mantisa** (fracción).

Pasos que describe:

1. Convertir el valor a binario (parte entera y fraccionaria: `1/2`, `1/4`, `1/8`…).
2. Normalizar en notación científica binaria: un único dígito no nulo a la izquierda del punto.
3. Guardar el signo, el exponente ajustado y los bits **posteriores** al 1 inicial (el 1 no se almacena: es implícito).

Ejemplo del propio libro: `1000.001` en binario se normaliza moviendo el punto tres posiciones a la izquierda, lo que da `1.000001 × 2^3`; el exponente almacenado es `3 + 127 = 130`.

Consecuencia: **no todos los decimales se representan exactamente**. `0.1` no tiene representación finita en binario, igual que `1/3` no la tiene en decimal. Eso explica los errores de redondeo que aparecen en cualquier lenguaje.

## 3.4 — Caracteres y cadenas

La memoria está diseñada para almacenar números, así que los símbolos se representan **asignando un valor numérico a cada carácter**.

- **ASCII** asigna un número a cada carácter y carácter de control (letra, dígito, puntuación, espacio, retorno de carro, tabulador).
- **UTF-8** amplía ASCII para cubrir otros alfabetos, con longitud variable por carácter.
- Una **cadena** es una secuencia de caracteres; en C y en la convención de este libro termina en un **byte nulo** (`0x00`), que no se cuenta como parte visible.

Un carácter en ASCII ocupa 1 byte; una cadena de `n` caracteres ocupa `n + 1` bytes contando el terminador.

---

## Notas del curso (no forman parte del original)

- **Por qué importa en reversing**: cuando ves `0x7fffffff` o `0x80000000` en un binario, estás viendo los límites de esta tabla. Los *integer overflow* nacen justo ahí, y son la mitad de las vulnerabilidades del módulo 10 y de la pista P1.
- **El terminador nulo es un arma**: las funciones que copian sin comprobar longitud (`strcpy`, `sprintf`) escriben hasta el `0x00`, y si no lo encuentran, siguen. Eso es el taller T0.
- **`-1` no es «todos los bits a uno» por casualidad**: es la consecuencia de la fórmula. En un `mov rax, -1` verás `0xffffffffffffffff`, y no es un error del desensamblador.
- **Coma flotante y anti-cheat**: comparar flotantes por igualdad exacta es un clásico que rompe lógica de juego y de detección (módulo 10). Saber que `0.1 + 0.2 != 0.3` es la base.
- **Dónde se usa**: módulo 01 (mapa de memoria y tipos) y módulo 05 (conversiones y C++).
