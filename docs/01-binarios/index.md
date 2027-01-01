# 01 — Fundamentos comunes de binarios

**Nivel:** principiante · **Duración:** 14 h · **Prerrequisitos:** 00

Todo binario, sea PE o ELF, x86 o ARM, responde a las mismas preguntas: dónde vive el código, dónde los datos, cómo se llama a una función del sistema y por qué la dirección que ves en el depurador no es la del archivo. Este módulo responde a esas preguntas antes de tocar una sola instrucción.

## Objetivos

1. Dibujar el mapa de memoria de un proceso y distinguir sus regiones.
2. Explicar endianness, alineación y relleno, y cómo arruinan la lectura de un volcado.
3. Leer las cabeceras de un PE y de un ELF: secciones, imports, entrypoint.
4. Convertir una RVA en offset de archivo y verificarlo en el hexdump.
5. Explicar qué hacen ASLR y PIE con tus direcciones y por qué se trabaja con offsets.

## 1. Memoria virtual

Cada proceso cree que tiene toda la memoria para él. El sistema operativo traduce direcciones **virtuales** a **físicas** por páginas: 4 KiB en x86-64, 16 KiB en AArch64, 4 KiB también en ARM de 32 bits.

Consecuencias prácticas:

- Dos procesos pueden usar la **misma dirección** y no pisarse.
- Una dirección no dice nada del hardware; dice algo del mapa de ese proceso.
- Leer memoria de otro proceso requiere APIs específicas (`ReadProcessMemory`, `process_vm_readv`).

## 2. Mapa de un proceso

```
Direcciones altas
+---------------------------+
| pila (stack)      ↓ crece |  variables locales, direcciones de retorno
+---------------------------+
|          ...              |
+---------------------------+
| bibliotecas mapeadas      |  libc.so, ntdll.dll, kernel32.dll
+---------------------------+
| heap         ↑ crece      |  malloc / new
+---------------------------+
| .bss                      |  globales sin inicializar (0)
+---------------------------+
| .data                     |  globales inicializados
+---------------------------+
| .rodata / .rdata          |  constantes, cadenas, tablas
+---------------------------+
| .text                     |  código (RX)
+---------------------------+
Direcciones bajas
```

En Windows hay dos estructuras que no aparecen en Linux: el **PEB** (Process Environment Block, por proceso) y el **TEB** (Thread Environment Block, por hilo). En Linux el equivalente de inspección es `/proc/<pid>/maps`.

> **Trampa habitual:** en x86-64 la pila crece **hacia direcciones menores**. Cuando un `push` "sube" la pila, en realidad resta 8 a `rsp`.

## 3. Endianness

x86 y AArch64 (en modo normal) son **little-endian**: el byte menos significativo va primero.

```
Valor: 0x11223344
little-endian en memoria:  44 33 22 11
big-endian en memoria:     11 22 33 44
```

Si buscas `0x11223344` en un volcado y escribes los bytes en orden, no lo encuentras. Se busca `44 33 22 11`. MIPS puede ser big-endian (routers antiguos) y por eso el módulo 13 insiste en ello.

## 4. Alineación y relleno

```c
struct ejemplo {
    char  c;   // 1 byte
    int   i;   // 4 bytes, pero alineado a 4
    char  d;   // 1 byte
};             // sizeof = 12, no 6
```

El compilador inserta **relleno (padding)** para que cada campo quede alineado. En el desensamblado eso se ve como accesos a offsets "raros": `[rbp-0x8]`, `[rbp-0xc]`. Si no lo sabes, interpretas mal la estructura y el análisis se va al garete.

## 5. PE y ELF, en paralelo

| Concepto | PE (Windows) | ELF (Linux) |
|---|---|---|
| Cabecera | `IMAGE_DOS_HEADER` + `IMAGE_NT_HEADERS` | `Elf64_Ehdr` |
| Secciones | `.text .data .rdata .bss .rsrc` | `.text .data .rodata .bss` |
| Imports | Import Directory (IAT) | `.dynamic` + PLT/GOT |
| Entry point | `AddressOfEntryPoint` (RVA) | `e_entry` (VA) |
| Base | `ImageBase`, con ASLR | PIE (`ET_DYN`), base aleatoria |
| Símbolos | PDB aparte | tabla `.symtab`/`.dynsym` |
| Firma | Authenticode | GPG / firmas de distro |

### Secciones que importan

| Sección | Contenido | Permisos típicos |
|---|---|---|
| `.text` | código | R-X |
| `.data` | globales inicializadas | RW- |
| `.rdata` / `.rodata` | constantes, cadenas, tablas | R-- |
| `.bss` | globales a cero (no ocupa espacio en disco) | RW- |
| `.rsrc` (PE) | iconos, manifiestos, versiones | R-- |
| `.reloc` (PE) | reubicaciones para ASLR | R-- |

## 6. VA, RVA y offset de archivo

- **VA** (virtual address): dirección en memoria.
- **RVA** (relative virtual address): dirección relativa a la base de la imagen.
- **Offset**: posición dentro del archivo.

La conversión, por secciones:

```
offset = RVA - VirtualAddress(sección) + PointerToRawData(sección)
```

Ejemplo real: `.text` tiene `VirtualAddress = 0x1000` y `PointerToRawData = 0x400`. Una RVA `0x1234` está en:

```
0x1234 - 0x1000 + 0x400 = 0x634
```

Ese `0x634` es el byte que ves en el hexdump. Si te sale un offset negativo o mayor que el tamaño de la sección, has elegido mal la sección: es el error número uno al usar un editor hexadecimal.

## 7. ASLR y PIE

- **ASLR**: el sistema carga los módulos en direcciones aleatorias en cada ejecución.
- **PIE** (ELF) y `/DYNAMICBASE` (PE): el binario principal también es reubicable.

Por eso un breakpoint en `0x401234` funciona una vez y no la siguiente. Se trabaja con **módulo + offset**:

```
dirección_real = base_del_módulo + offset
```

En Ghidra la base es la que fijes al importar; en x64dbg, la que veas en *Symbols*; en gdb, `info proc mappings`.

## Laboratorio guiado

**En VM-A (Linux):**

1. Compila: `printf 'int g=1; int main(){return g;}' > h.c && gcc -no-pie h.c -o h_nopie && gcc -pie -fPIE h.c -o h_pie`.
2. `readelf -hS h_pie | head -40`: localiza `.text`, `.data`, `.bss` y el entrypoint.
3. `objdump -d --no-show-raw-insn h_pie | head -30`: identifica el prólogo de `main`.
4. Compara `file h_nopie h_pie`: uno es `EXEC`, el otro `DYN`.
5. Ejecuta cada uno con `setarch -R` (sin ASLR) y con ASLR normal, y compara direcciones con `gdb`:

   ```bash
   gdb -q ./h_pie -ex "b main" -ex run -ex "info proc mappings" -ex quit
   ```

6. Endianness: `python3 -c "import struct;open('le.bin','wb').write(struct.pack('<I',0x11223344));open('be.bin','wb').write(struct.pack('>I',0x11223344))"` y `xxd le.bin be.bin`.
7. Comprueba el relleno: compila una `struct` con `char, int, char`, imprime `sizeof` y localiza los offsets en el desensamblado.

**En VM-B (Windows):**

8. Compila `h.c` con `cl /Zi h.c` desde *x64 Native Tools Command Prompt*.
9. Abre el `.exe` con PE-bear: `ImageBase`, `AddressOfEntryPoint`, secciones y DLLs importadas.
10. Con Python y `pefile`, imprime secciones y comprueba `DllCharacteristics` (¿`DYNAMIC_BASE`?):

    ```python
    import pefile
    pe = pefile.PE("h.exe")
    for s in pe.sections:
        print(s.Name.decode().strip("\x00"), hex(s.VirtualAddress), hex(s.PointerToRawData), hex(s.Misc_VirtualSize))
    print(hex(pe.OPTIONAL_HEADER.ImageBase), hex(pe.OPTIONAL_HEADER.DllCharacteristics))
    ```

11. Calcula a mano el offset de una RVA cualquiera y verifícalo en el hexdump de PE-bear.

## Ejercicios

1. ¿Por qué `.bss` no ocupa espacio en el archivo?
2. Una RVA cae en `.rdata` (`VirtualAddress=0x2000`, `PointerToRawData=0x600`). ¿Offset de la RVA `0x2100`?
3. ¿Qué cambia `-no-pie` en el binario y qué gana el analista con ello?
4. ¿Por qué dos ejecuciones de un binario PIE dan direcciones distintas?
5. Encuentra el relleno de una `struct` propia y demuéstralo con `offsetof`.

### Soluciones

1. Solo guarda longitudes; el cargador reserva y pone a cero en tiempo de carga.
2. `0x2100 - 0x2000 + 0x600 = 0x700`.
3. Quita la reubicación del ejecutable: direcciones fijas, cómodas para aprender y para exploits `ret2win`. Se pierde el ASLR del binario.
4. Porque el cargador elige una base aleatoria en cada ejecución (ASLR).
5. `sizeof` mayor que la suma de campos y huecos visibles en `[rbp-0x..]`.

## Autoevaluación

1. **¿Diferencia entre RVA y offset?** → RVA es relativa a la base en memoria; offset es la posición en el archivo. Se convierten con la tabla de secciones.
2. **¿Qué hace `push` con `rsp`?** → Resta 8 y escribe.
3. **¿Dónde están las cadenas literales?** → `.rodata`/`.rdata`, no en `.data`.
4. **¿Qué contiene la IAT?** → Las direcciones de las funciones importadas, resueltas por el cargador.
5. **¿Por qué la alineación importa en reversing?** → Porque desplaza campos y hace que los offsets no coincidan con la suma de tamaños.

## Checklist de dominio

- **Puedo explicar**: mapa de memoria, endianness, relleno, PE vs ELF, RVA/offset, ASLR.
- **Puedo hacer**: leer cabeceras con `readelf`, `objdump`, PE-bear y `pefile`.
- **Puedo demostrar**: conversión RVA→offset verificada en el hexdump y dos ejecuciones con direcciones distintas.

**Criterio de avance:** dibujar de memoria el mapa de un proceso y localizar `.text` en dos binarios distintos sin ayuda.

## Tiempo estimado

| Tarea | Horas |
|---|---|
| Teoría (memoria, formatos, ASLR) | 5 |
| Laboratorio Linux | 4 |
| Laboratorio Windows | 3 |
| Ejercicios y autoevaluación | 2 |

## Fuentes

- Especificación del formato PE/COFF de Microsoft Learn (CC BY 4.0), repositorio `MicrosoftDocs/win32` — **verificar la página concreta antes de citarla**.
- Especificación ELF (Linux Foundation / `refspecs`) — **URL exacta PENDIENTE DE VERIFICAR**.
- [R01 mytechnotalent/Reverse-Engineering](https://github.com/mytechnotalent/Reverse-Engineering) (Apache-2.0), lecciones de introducción a binarios: resumen propio, sin traducción literal en esta página.
- [R06 · Tamaños de datos y su equivalente en C](../traducciones/r06-x86-64/tamanos-de-datos.md) — traducción de la sección 2.2 de Jorgensen.
- [R06 · Representación de datos](../traducciones/r06-x86-64/representacion-de-datos.md) — enteros, complemento a dos, IEEE 754 y ASCII (cap. 3).
- [R06 · Formato de programa](../traducciones/r06-x86-64/formato-de-programa.md) — `.data`, `.bss`, `.text` y `equ` (cap. 4).
- Contenido original del curso bajo CC BY-NC-SA 4.0.

## Mapa del módulo

- [01 · Mapa de memoria de un proceso](01-memoria.md) — **disponible**: regiones, permisos y ASLR.
- [02 · Tipos, alineación y endianness](02-tipos-y-endianness.md) — en redacción.
- [03 · La pila y el desbordamiento](03-stack.md) — **disponible**: marco, canario y NX.
- [04 · El montón y sus estructuras](04-heap.md) — **disponible**: chunks, tcache y corrupción.
- [05 · PLT, GOT e IAT](05-elf.md) — **disponible**: secciones, relocaciones y enlace dinámico.
- [06 · El formato PE](06-pe.md) — **disponible**: cabecera, secciones e IAT.
- [07 · De fuente a ejecutable](07-compilacion.md) — en redacción.
- [08 · Ejercicios](08-ejercicios.md) — **disponible**: cinco cálculos resueltos.

El código del laboratorio se puede descargar desde la [ficha de calc](../labs/calc.md).
