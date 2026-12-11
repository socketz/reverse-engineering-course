# R06 · La cadena de herramientas: ensamblador, enlazador y cargador

> **Adaptación al castellano.** Original: «x86-64 Assembly Language Programming with Ubuntu», de **Ed Jorgensen**, secciones **5.1, 5.2, 5.3 y 5.5**. Obra completa en [LibreTexts Commons](https://commons.libretexts.org/book/eng-19854), bajo **CC BY-NC-SA 4.0**.
> Traducción y adaptación: curso de Reverse Engineering, 2026. Cambios: traducción, unión de las cuatro secciones y notas del curso al final.
> Esta adaptación se distribuye bajo **CC BY-NC-SA 4.0**, con atribución al autor.

## 5.1 — Vista general: ensamblar, enlazar y cargar

En términos generales, el proceso de **ensamblar, enlazar y cargar** es cómo los ficheros fuente escritos por el programador se convierten en un programa ejecutable:

1. El **ensamblador** convierte el fichero fuente legible por humanos en un **fichero objeto**.
2. El **enlazador** convierte el fichero objeto en un **fichero ejecutable**.
3. El **cargador** lleva el ejecutable a memoria.

## 5.2 — El ensamblador

El ensamblador es un programa que lee un fichero fuente en lenguaje ensamblador y convierte el código en un fichero binario en lenguaje máquina. La salida se llama **fichero objeto**.

Durante el proceso se eliminan los comentarios y los nombres de variables y etiquetas se convierten en las direcciones que la CPU necesita durante la ejecución.

El ensamblador usado en el libro es **yasm**. El comando típico es:

```bash
yasm -g dwarf2 -f elf64 example.asm -l example.lst
```

- `-g dwarf2` incluye información de depuración en el objeto (aumenta el tamaño, pero es necesario para depurar).
- `-f elf64` selecciona el formato de salida de 64 bits.
- `-l` genera un listado (es la letra ele minúscula, no el número uno).

## 5.3 — El enlazador

El **enlazador** (a veces *linkage editor*) combina uno o varios ficheros objeto en un único ejecutable e incluye las rutinas de bibliotecas de usuario o del sistema que hagan falta. El libro usa el enlazador **GNU gold**, `ld`:

```bash
ld -g -o example example.o
```

- `-g` incluye información de depuración en el ejecutable.
- `-o example` fija el nombre de salida; sin `-o`, el fichero se llama `a.out` por defecto.
- `example.o` es el objeto de entrada.

El ejecutable puede llamarse como se quiera; no necesita coincidir con ninguno de los objetos de entrada.

### Enlazar varios ficheros

Los problemas grandes se dividen en partes más pequeñas, cada una en su fichero fuente y su objeto. El enlazador une esos objetos en un solo ejecutable y resuelve las referencias entre ellos: si `main.o` llama a una función definida en `utils.o`, el enlazador pone la dirección correcta.

## 5.5 — El cargador

El **cargador** es la parte del sistema operativo que lleva el programa del almacenamiento secundario a la memoria principal. En términos generales: busca un ejecutable bien formado, crea un proceso nuevo, carga el código en memoria y marca el programa como listo para ejecutar. El **planificador** del sistema operativo decide qué proceso se ejecuta y cuándo.

El cargador se invoca implícitamente al escribir el nombre del programa:

```bash
./example
```

Si el programa no produce salida, no se verá nada en la consola; para comprobar resultados se usa un depurador.

---

## Notas del curso (no forman parte del original)

- **El libro usa `yasm`; el curso usa `gcc`/`as`**: el flujo es el mismo (fuente → objeto → ejecutable), pero con `gcc` el enlazador es `ld` y las bibliotecas se añaden solas. Verás `gcc -c f.s -o f.o` y `gcc f.o -o f`, que equivale a los dos pasos del libro.
- **PIE cambia el paso 5.1**: en un ejecutable PIE, el cargador elige una base aleatoria y aplica reubicaciones. Eso ocurre después del enlazado y es lo que explica que las direcciones cambien entre ejecuciones (módulo 01).
- **Dónde mirar en un binario real**: con `readelf -h` ves el punto de entrada; con `readelf -l` los segmentos que el cargador mapea; con `readelf -d` las dependencias que resuelve el enlazador dinámico.
- **Puente con el reversing**: si un binario está enlazado estáticamente, no hay `ld.so` ni PLT; si es dinámico, verás `ld-linux-x86-64.so.2` en el mapa de memoria.
- **Dónde se usa**: módulo 01 (formatos), módulo 04 (cargador PE/ELF) y módulo 06 (flujo de trabajo).
