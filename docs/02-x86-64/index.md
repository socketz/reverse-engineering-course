# 02 — Arquitectura x86/x64 básica

**Nivel:** principiante · **Duración:** 24 h · **Prerrequisitos:** 01

Este es el módulo que sostiene el resto del curso. Si sabes leer un listado de `objdump` y reconstruir lo que hacía el C original, todo lo demás —Ghidra, anti-cheat, kernel, malware— se vuelve cuestión de práctica. Si no, cada herramienta parece magia.

## Objetivos

1. Nombrar los registros de x86-64 y su función, incluidas las vistas de 32, 16 y 8 bits.
2. Leer y escribir un subconjunto de ~40 instrucciones que cubre el 90 % del código real.
3. Reconstruir un marco de pila a mano, con prólogo, variables locales y epílogo.
4. Distinguir la ABI SysV de la Microsoft x64 y localizar los argumentos en cada una.
5. Reconocer en ensamblador las construcciones de C: `if`, `for`, `switch`, llamadas, `struct`.
6. Explicar las cuatro convenciones de llamada de 32 bits y por qué siguen apareciendo.

## 1. Registros

### Propósito general

| 64 bits | 32 | 16 | 8 alto / bajo | Uso habitual |
|---|---|---|---|---|
| `rax` | `eax` | `ax` | `ah` / `al` | retorno, acumulador |
| `rbx` | `ebx` | `bx` | `bh` / `bl` | preservado por el llamado |
| `rcx` | `ecx` | `cx` | `ch` / `cl` | contador; 4.º argumento MS |
| `rdx` | `edx` | `dx` | `dh` / `dl` | 3.º argumento; multiplicación |
| `rsi` | `esi` | `si` | — | origen de cadenas; 2.º en SysV |
| `rdi` | `edi` | `di` | — | destino de cadenas; 1.º en SysV |
| `rbp` | `ebp` | `bp` | — | puntero de marco |
| `rsp` | `esp` | `sp` | — | puntero de pila |
| `r8`–`r15` | `r8d`–`r15d` | `r8w`–`r15w` | `r8b`–`r15b` | argumentos y temporales |

**Regla que hay que interiorizar:** escribir en la vista de 32 bits **pone a cero la mitad alta**.

```asm
mov rax, 0xFFFFFFFFFFFFFFFF   ; rax = 0xFFFFFFFFFFFFFFFF
mov eax, 0xFFFFFFFF           ; rax = 0x00000000FFFFFFFF
```

Es una decisión de diseño de x86-64 para romper dependencias falsas, y explica por qué el compilador usa `eax` cuando quiere un cero limpio.

### Registros especiales

- **`rip`**: apunta a la **siguiente** instrucción. No se escribe directamente; se modifica con `jmp`, `call` o `ret`.
- **`rflags`**: ZF (cero), SF (signo), CF (acarreo), OF (desbordamiento), PF (paridad), AF (auxiliar). Los saltos condicionales leen estos bits.
- **`rsp`**: último dato empujado. `push` resta 8; `pop` suma 8.
- **`fs`/`gs`**: segmentos base para TLS. En Windows, `gs:[0x30]` es el TEB; en Linux, `fs:[0]` apunta al TCB.

## 2. Flags y saltos condicionales

`cmp a, b` hace `a - b` y descarta el resultado, dejando los flags. `test a, b` hace `a & b`.

| Instrucción | Salta si | Equivalente en C |
|---|---|---|
| `je` / `jz` | ZF = 1 | `==` |
| `jne` / `jnz` | ZF = 0 | `!=` |
| `jg` / `jnle` | ZF=0 y SF=OF | `>` (con signo) |
| `jge` | SF = OF | `>=` (con signo) |
| `jl` / `jnge` | SF ≠ OF | `<` (con signo) |
| `ja` | CF=0 y ZF=0 | `>` (sin signo) |
| `jb` | CF = 1 | `<` (sin signo) |
| `js` | SF = 1 | resultado negativo |

**La trampa clásica:** `jg` es con signo, `ja` es sin signo. Confundirlos con un `int` y un `size_t` produce bugs reales, y en reversing hace que interpretes mal una comparación.

## 3. Direccionamiento

Formato general: `[base + índice*escala + desplazamiento]`, con escala 1, 2, 4 u 8.

```asm
mov  rax, [rbx]              ; valor en la dirección de rbx
mov  rax, [rbx+0x10]         ; +16 bytes
mov  rax, [rbx+rcx*8]        ; array de punteros de 8 bytes
mov  rax, [rip+0x2f4a]       ; relativo a RIP (PIE)
lea  rax, [rbx+rcx*4+8]      ; CALCULA la dirección, no lee memoria
```

- **`lea` no es un `mov`**: no accede a memoria. Es aritmética disfrazada, y el compilador la usa para multiplicar sin `imul`.
- **`lea rax, [rip+0x...]`** es la forma de cargar la dirección de una cadena en código PIE.
- El tamaño del acceso lo determina el registro destino (`al`=1, `ax`=2, `eax`=4, `rax`=8) o un prefijo (`byte ptr`, `word ptr`, `dword ptr`, `qword ptr` en sintaxis Intel).

## 4. Instrucciones que hay que dominar

```
mov movzx movsx lea
add sub imul idiv inc dec neg
and or xor not shl shr sar rol ror
cmp test
jmp je jne jg jge jl jle ja jae jb jbe js jns
call ret leave
push pop
cmovz cmovnz setz setnz
xchg nop
movs stos lods rep
```

Con eso se lee casi todo el código de aplicación. `rep movsb` es `memcpy`; `rep stosb` es `memset`; `xor eax, eax` es `return 0`.

## 5. Marco de pila

```asm
push rbp            ; guarda el marco anterior
mov  rbp, rsp       ; nuevo marco
sub  rsp, 0x20      ; espacio para locales
mov  dword ptr [rbp-4], 1
...
mov  rsp, rbp       ; o leave
pop  rbp
ret
```

- Locales en `[rbp-4]`, `[rbp-8]`…
- Argumentos en `[rbp+0x10]`, `[rbp+0x18]`… (SysV: el 7.º en adelante; MS: el 5.º en adelante, tras 32 bytes de shadow space).
- **Red zone** (SysV): 128 bytes bajo `rsp` que una función hoja puede usar sin reservar.
- **Shadow space** (MS x64): el llamador reserva 32 bytes para que el llamado pueda "derramar" los cuatro primeros argumentos.

En `-O2` el marco desaparece: los argumentos se mueven por registro, las variables viven en registros y `rbp` se usa como registro general. Eso **no** es ofuscación.

## 6. Las dos ABIs

| | SysV (Linux/macOS) | Microsoft x64 (Windows) |
|---|---|---|
| Enteros 1–4 | `rdi, rsi, rdx, rcx` | `rcx, rdx, r8, r9` |
| Enteros 5–6 | `r8, r9` | pila + shadow space |
| Flotantes | `xmm0–xmm7` | `xmm0–xmm3` |
| Retorno | `rax` / `xmm0` | `rax` / `xmm0` |
| Preservados | `rbx, rbp, r12–r15` | `rbx, rbp, rdi, rsi, r12–r15` |
| Stack alineado a | 16 | 16 |
| Shadow space | no | 32 bytes |

Ejemplo mínimo, misma función en las dos:

```c
long suma(long a, long b) { return a + b; }
```

```asm
; SysV
lea rax, [rdi+rsi]
ret

; MS x64
lea rax, [rcx+rdx]
ret
```

Cambian los registros, no la idea.

## 7. x86 de 32 bits: cuatro convenciones

| Convención | Argumentos | Limpia la pila | Dónde se ve |
|---|---|---|---|
| `cdecl` | pila, derecha a izquierda | el llamador | C en Linux/Windows |
| `stdcall` | pila, derecha a izquierda | el llamado | Win32 API |
| `fastcall` | `ecx, edx` + pila | el llamado | Win32 optimizado |
| `thiscall` | `ecx` = `this` + pila | el llamado | C++ MSVC |

Confundir `cdecl` con `stdcall` desalinea la pila y arruina el análisis de cualquier binario de 32 bits. Sigue apareciendo en malware, drivers antiguos y juegos legacy.

Compilación de prueba: `gcc -m32 -S f.c` (requiere `gcc-multilib`).

## 8. Reconocer C en ensamblador

| C | Patrón típico |
|---|---|
| `if (x == 0)` | `test rax, rax` + `je` |
| `if (a > b)` | `cmp` + `jg` (con signo) |
| `for (i=0;i<n;i++)` | `xor ecx,ecx` + `cmp` + `jl` + `inc` |
| `while (*p)` | `movzx eax, byte ptr [rdi]` + `test al,al` + `jne` |
| `switch` denso | tabla de saltos en `.rodata` + `jmp [rax*8+tabla]` |
| `a[i]` con `int` | `mov eax, [rbx+rcx*4]` |
| `struct->campo` | `mov rax, [rdi+0x18]` |
| `strlen` inline | bucle con `cmp byte ptr [rax], 0` |

La tabla de saltos del `switch` es la que más confunde: en el decompilado aparece como un `switch` limpio, pero en el listado son un `cmp` de rango, un `lea` de la tabla y un `jmp` indirecto.

## Laboratorio guiado

**Preparación**

```bash
mkdir -p lab/02 && cd lab/02
```

**1. Cinco construcciones**

```c
// f.c
int g(int x){ return x*5; }
int cond(int a,int b){ if(a>b) return a-b; return b-a; }
int bucle(int n){ int s=0; for(int i=0;i<n;i++) s+=i; return s; }
int sw(int x){ switch(x){case 0:return 10;case 1:return 11;case 2:return 12;
 case 3:return 13;case 4:return 14;default:return -1;} }
long cinco(long a,long b,long c,long d,long e){ return a+b+c+d+e; }
```

**2. Dos optimizaciones**

```bash
gcc -O0 -S f.c -o f_O0.s
gcc -O2 -S f.c -o f_O2.s
diff -u f_O0.s f_O2.s | head -80
```

**3. Listado en sintaxis Intel** (mucho más legible que AT&T):

```bash
gcc -O0 -c f.c -o f.o
objdump -d -M intel --no-show-raw-insn f.o | sed -n '/<cond>:/,/^$/p'
```

**4. Traza en gdb**

```bash
gdb -q ./a.out -ex "b cond" -ex run -ex "info registers rdi rsi rax" -ex "x/4gx \$rsp" -ex "si" -ex "info registers" -ex quit
```

Dibuja el marco en papel: `rbp`, `rsp`, locales y dirección de retorno.

**5. Ensamblador a mano (NASM, Linux)**

```asm
; hola.asm — nasm -f elf64 hola.asm && ld hola.o -o hola
section .data
    msg db "hola", 10
section .text
    global _start
_start:
    mov rax, 1          ; sys_write
    mov rdi, 1          ; stdout
    lea rsi, [rel msg]
    mov rdx, 5
    syscall
    mov rax, 60         ; sys_exit
    xor rdi, rdi
    syscall
```

Te obliga a tocar registros, convención de syscall y direccionamiento RIP-relativo.

**6. Windows: shadow space**

```bat
cl /Fa /O2 f.c
```

Busca en `f.asm` la función `cinco`: verás `sub rsp, 0x28` en el **llamador** (32 de shadow + 8 de alineación) y los argumentos 5.º en `[rsp+0x20]`.

**7. 32 bits**

```bash
sudo apt install -y gcc-multilib
gcc -m32 -O0 -S f.c -o f32.s && head -40 f32.s
```

Compara: sin `r8`–`r15`, argumentos en pila, `ebp` como marco.

**8. Decodificación a mano**

Toma 6 secuencias de bytes de un binario propio (`objdump -s`), decodifícalas con `ndisasm -b64` y predice el efecto en flags **antes** de ejecutarlas en gdb.

## Ejercicios

1. ¿Qué queda en `rax` tras `mov eax, 0xFFFFFFFF`? ¿Y en `rbx` tras `mov rbx, 0xFFFFFFFF`?
2. Traduce a C: `xor eax,eax; cmp edi,5; jle .L1`.
3. Encuentra un `lea` que sea una multiplicación por 5, no una dirección.
4. ¿Por qué `sub rsp, 0x28` en Windows no es un número arbitrario?
5. Localiza una tabla de saltos y reconstruye los cinco casos del `switch`.
6. ¿Qué diferencia hay entre `mov rax, [rbx]` y `lea rax, [rbx]`?

### Soluciones

1. Ambos quedan en `0x00000000FFFFFFFF`: el inmediato de 32 bits se **cero-extiende** al registro de 64. La diferencia aparece con `mov rbx, -1`, que produce `0xFFFFFFFFFFFFFFFF` porque el ensamblador codifica `-1` como inmediato signo-extendido (`mov rbx, imm32` con signo) o como `mov rbx, imm64`.
2. `if (x <= 5) { ... }` con `x` en `edi`.
3. `lea rax, [rax+rax*4]` → `rax * 5`.
4. 32 bytes de shadow space + 8 para realinear a 16 tras el `call`.
5. `cmp` de rango + `lea` de tabla + `jmp qword ptr [rax*8+tabla]`.
6. La primera **lee** memoria en `rbx`; la segunda **calcula** la dirección y no accede.

## Autoevaluación

1. **¿Qué guarda `rflags` que usa `jne`?** → ZF; salta si ZF=0.
2. **¿Por qué escribir en `eax` limpia la mitad alta?** → Diseño de x86-64 para evitar dependencias falsas.
3. **¿Dónde están los argumentos 5 y 6 en SysV?** → `r8` y `r9`.
4. **¿Cómo se hace `x*5` sin `imul`?** → `lea rax,[rax+rax*4]`.
5. **¿Qué indica un frame ausente en `-O2`?** → Optimización, no ofuscación.
6. **¿Qué ABI usa Windows para el 3.er argumento?** → `r8`.
7. **¿`test rax, rax` qué flags toca?** → ZF y SF según `rax & rax`; no modifica el operando.
8. **¿Cuál es la diferencia entre `jg` y `ja`?** → `jg` compara con signo; `ja`, sin signo.

## Checklist de dominio

- **Puedo explicar**: registros, flags, prólogo/epílogo, las dos ABIs y las cuatro de 32 bits.
- **Puedo hacer**: leer un listado Intel y escribir el C equivalente de una función corta.
- **Puedo demostrar**: traza en gdb con el marco dibujado, flags anotados y la versión de 32 bits comparada.

**Criterio de avance:** reconstruir 8 de 10 funciones cortas sin mirar el fuente.

## Tiempo estimado

| Tarea | Horas |
|---|---|
| Registros, flags e instrucciones | 6 |
| Marco de pila y ABIs | 5 |
| Laboratorio y comparación de optimizaciones | 8 |
| 32 bits y decodificación | 3 |
| Ejercicios y autoevaluación | 2 |

## Fuentes

- [R06 Jorgensen, *x86-64 Assembly Language Programming with Ubuntu*](https://eng.libretexts.org/Bookshelves/Computer_Science/Programming_Languages/x86-64_Assembly_Language_Programming_with_Ubuntu_(Jorgensen)) — **CC BY-NC-SA 4.0** (verificado); traducible con atribución a Ed Jorgensen y ShareAlike.
- Traducciones propias de ese libro: [CPU y registros](../traducciones/r06-x86-64/registros-y-cpu.md), [la pila del proceso](../traducciones/r06-x86-64/pila-de-proceso.md), [tamaños de datos](../traducciones/r06-x86-64/tamanos-de-datos.md), [instrucciones y movimiento](../traducciones/r06-x86-64/instrucciones-y-movimiento.md), [aritmética y control](../traducciones/r06-x86-64/aritmetica-y-control.md) y [cadena de herramientas](../traducciones/r06-x86-64/cadena-de-herramientas.md).
- [R07 0xAX/asm](https://github.com/0xAX/asm) (CC BY-NC-SA 4.0) — ampliación opcional; su traducción va en el Nivel 2.
- Manuales de Intel y AMD: referencia de semántica de flags (**verificar licencia de redistribución**).
- [R01 mytechnotalent/Reverse-Engineering](https://github.com/mytechnotalent/Reverse-Engineering) (Apache-2.0) — recorrido práctico.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
