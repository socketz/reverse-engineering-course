# 06 — Herramientas básicas

**Nivel:** intermedio · **Duración:** 20 h · **Prerrequisitos:** 02, 03, 04, 05

Aquí se juntan las tres piezas: ya sabes leer ensamblador, ya sabes cómo se carga un binario y ya reconoces el lenguaje. Ahora toca hacerlo con las herramientas que se usan en la industria, sobre binarios **propios** y con un flujo repetible.

## Objetivos

1. Hacer triaje de un binario desconocido con herramientas ligeras.
2. Usar Ghidra para análisis estático: autoanálisis, decompilador, tipos y referencias.
3. Usar x64dbg para análisis dinámico: breakpoints, memoria, pila, parcheo temporal.
4. Usar WinDbg en modo usuario con símbolos.
5. Usar rizin/radare2 y Cutter como alternativa scriptable.
6. Aplicar el flujo **estático → dinámico → decompilado → verificación**.

## 1. Triaje antes de abrir el decompilador

Cinco minutos de triaje ahorran dos horas de decompilado perdido:

| Paso | Comando / herramienta | Qué buscas |
|---|---|---|
| Tipo y arquitectura | `file`, Detect It Easy | PE/ELF, x86-64/ARM64, 32/64 |
| Hash | `sha256sum` | Identidad y reproducibilidad |
| Compilador | Detect It Easy, secciones, `Rich` header | MSVC, GCC, Go, Rust, .NET |
| Entropía | `binwalk -E`, DIE | Secciones comprimidas o cifradas |
| Cadenas | `strings -n 6`, `floss` | URLs, rutas, mensajes, claves |
| Imports | PE-bear, `objdump -p` | `VirtualAlloc`, `IsDebuggerPresent`, `CreateRemoteThread` |
| Secciones | `readelf -S`, PE-bear | RWX, nombres raros, tamaño anómalo |
| Firma | `osslsigncode verify` | Firmado o no, y por quién |

**Regla:** si el binario está empaquetado (entropía alta, imports mínimos, sección de stub), el módulo 11.1 va antes que el decompilador.

## 2. Ghidra

Instalación: descarga el release, instala **JDK 21** (Temurin) y arranca `ghidraRun`. Si falla al iniciar, es `JAVA_HOME`, casi siempre.

Flujo básico:

1. **Proyecto** → *New Project* (no compartido) → *Import File*.
2. **Autoanálisis**: acepta los analizadores por defecto. Tarda más en binarios grandes; en un crackme son segundos.
3. **Symbol Tree** y **Functions**: ordena por tamaño y por número de llamadas.
4. **Decompiler** a la derecha: `Ctrl+E` para editar la firma de la función, `L` para renombrar, `T` para retipar.
5. **Referencias**: clic en una función o cadena → `Ctrl+Shift+F` (Show References to).
6. **Grafo**: `Window → Function Graph` para ver el flujo; útil con `switch` y bucles anidados.

Ajustes que ahorran horas:

- Cambia el *base address* si el binario es PIE y quieres que coincida con el depurador.
- Define tipos propios en *Data Type Manager* (estructuras del juego, cabeceras de red).
- Marca `char *` en los buffers antes de leer el decompilado: evita `undefined8`.

**Aviso sobre el decompilador:** miente con elegancia. Cuando no entiende un patrón, inventa una variable o pierde un `goto`. Si el C decompilado y el listado discrepan, gana el listado.

Automatización (headless):

```bash
$GHIDRA_HOME/support/analyzeHeadless /tmp/ghproj Curso \
  -import ./check -postScript ListaStrcmp.py
```

```python
# ListaStrcmp.py — Jython, API de Ghidra
from ghidra.program.model.symbol import RefType
fm = currentProgram.getFunctionManager()
refs = currentProgram.getReferenceManager()
for f in fm.getFunctions(True):
    for r in refs.getReferencesTo(f.getEntryPoint()):
        if r.getReferenceType() == RefType.UNCONDITIONAL_CALL:
            caller = fm.getFunctionContaining(r.getFromAddress())
            if caller and "strcmp" in f.getName():
                print("llamada desde:", caller.getName(), r.getFromAddress())
```

## 3. x64dbg

- **Pestañas**: CPU (desensamblado + registros + pila), Dump (memoria), Stack, Breakpoints, Symbols, Call Stack.
- **Breakpoints**: `F2` software (`INT3`, modifica un byte), hardware (registros de depuración, sin tocar memoria), memoria (acceso a una dirección).
- **`Follow in Dump`** sobre un registro es el gesto más rentable del programa.
- **Parcheo temporal**: `Space` edita la instrucción; vive en memoria, no en el archivo. Para el archivo se usa *Patch File*.
- **Comandos**: `bp <addr>`, `bc`, `bl`, `run`, `stepi`, `dump`, `find`, `xref`.

Aviso: el software breakpoint **modifica** el byte. Si el binario verifica su propio código (integridad), el breakpoint se detecta. Eso es exactamente lo que hace un anti-cheat.

## 4. WinDbg

Modo usuario:

```text
windbg -o programa.exe
.symfix
.reload
lm                 # módulos cargados
bp programa!funcion
g
kb                 # pila de llamadas
dt _PEB            # estructuras con símbolos
!analyze -v        # si hay crash
```

En kernel (módulo 12) se añaden `!drvobj`, `!irp`, `!devobj`. Aquí basta con saber que `lm`, `kb` y `dt` son el pan de cada día.

## 5. rizin / radare2 / Cutter

```bash
rizin -A ./check
[0x00000000]> afl              # lista de funciones
[0x00000000]> s main           # ir a main
[0x00000000]> pdf              # desensamblar función
[0x00000000]> iz               # cadenas
[0x00000000]> axt @ sym.imp.strcmp   # referencias a strcmp
[0x00000000]> /x 9090          # buscar bytes
```

`radare2` y `rizin` comparten casi toda la sintaxis; `Cutter` es la GUI sobre rizin. Ventaja real: se puede **guionizar** y ejecutar sin GUI, en un servidor o en un pipeline.

## 6. El flujo

```
triaje → estático (Ghidra) → hipótesis → dinámico (x64dbg/WinDbg) → verificación → notas
```

Reglas:

1. La hipótesis **nace** en estático y se **confirma** en dinámico.
2. Si discrepan, gana el dinámico: el decompilado es una reconstrucción.
3. Cada hallazgo se anota con dirección y captura.
4. Si el binario se resiste, vuelve al triaje: puede estar empaquetado.

## Laboratorio guiado

**Preparación (VM-A)**

```bash
mkdir -p lab/06 && cd lab/06
cat > check.c <<'EOF'
#include <stdio.h>
#include <string.h>
static int transforma(const char *s) {
    int acc = 0x2A;
    for (int i = 0; s[i]; i++) acc ^= (unsigned char)s[i] << (i % 5);
    return acc;
}
int main(int argc, char **argv) {
    if (argc != 2) { puts("uso: check <clave>"); return 2; }
    if (transforma(argv[1]) == 0x1F3B) { puts("correcto"); return 0; }
    puts("incorrecto"); return 1;
}
EOF
gcc -O0 -o check check.c
sha256sum check | tee check.sha256
```

1. **Triaje**: `file check`, `strings -n 5 check`, `readelf -S check`. Anota compilador probable y cadenas.
2. **Ghidra**: importa, deja el autoanálisis, localiza `main`, renombra `transforma`, tipa el argumento como `char *`. **Predice una clave válida sin ejecutar.**
3. **Verifica**: ejecuta `./check <clave>` y comprueba que aciertas.
4. **x64dbg** (VM-B, recompilado con MSVC): breakpoint en la comparación, clave falsa, lee el buffer en Dump y confirma la transformación.
5. **rizin**: repite la localización con `aaa; afl; s main; pdf` y guarda el guion en `solve.r2`.
6. **WinDbg**: `bp` en la función de comprobación con símbolos y `kb` para ver la pila.
7. **Ghidra headless**: ejecuta el script que lista llamadas a `strcmp` y compáralo con lo que encontraste a mano.
8. **Tabla comparativa** (obligatoria en el informe): Ghidra / x64dbg / WinDbg / rizin, con velocidad de carga, calidad del decompilado, scripting y curva de aprendizaje.

## Ejercicios

1. Predice la clave solo con el decompilado y demuéstralo.
2. Localiza el mismo `cmp` en las cuatro herramientas y anota su dirección en cada una.
3. Cambia un `jne` por `je` en x64dbg y explica por qué el parche no sobrevive al reinicio.
4. Identifica compilador y flags probables de un binario dado.
5. Escribe un script de Ghidra que liste funciones que llaman a `strcmp`.

### Soluciones

1. Invirtiendo `transforma`: prueba y error sobre el decompilado, o resolver la ecuación con un script.
2. La dirección difiere por la base de cada herramienta (Ghidra usa su imagen, x64dbg la del proceso); anota **offset respecto a la base**.
3. Porque el parche está solo en memoria del proceso; el archivo no cambia.
4. `DIE` + secciones + presencia de `__libc_start_main` o `mainCRTStartup` + cadenas de versión.
5. Ver el script de la sección 2: recorrer funciones y comprobar referencias a la importación.

## Autoevaluación

1. **¿Breakpoint software vs hardware?** → `INT3` modifica un byte; hardware usa DRx y no toca memoria.
2. **¿Por qué el decompilado no es el fuente?** → Es una reconstrucción heurística: pierde tipos, macros y a veces el flujo.
3. **¿Qué indica entropía alta?** → Compresión o cifrado, no necesariamente malware.
4. **¿Qué comando de WinDbg lista módulos?** → `lm`.
5. **¿Cuándo usar rizin en vez de Ghidra?** → Automatización, sin GUI, análisis por lotes.
6. **¿Qué significa que un breakpoint "se detecte"?** → Que el programa comprueba su propio código y ve el `0xCC`.

## Checklist de dominio

- **Puedo explicar**: el flujo estático→dinámico y qué aporta cada herramienta.
- **Puedo hacer**: triaje, decompilado navegable y breakpoint funcional en un binario propio.
- **Puedo demostrar**: clave deducida estáticamente, confirmada en el depurador, con capturas.

**Criterio de avance:** resolver un crackme propio en menos de 30 minutos, con notas reproducibles.

## Tiempo estimado

| Tarea | Horas |
|---|---|
| Triaje y Ghidra | 7 |
| x64dbg y WinDbg | 5 |
| rizin y scripting | 4 |
| Laboratorio y tabla comparativa | 3 |
| Ejercicios y autoevaluación | 1 |

## Fuentes

- [R02 LLNL/ghidra-101](https://github.com/LLNL/ghidra-101) — BSD-3 no comercial; resumen y enlace, no traducción íntegra.
- [R11 Microsoft Learn: WinDbg](https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/) — CC BY 4.0.
- [R12 MalwareIntel: comparativa Ghidra/IDA/r2](https://malwareintel.es/blog/distros-frameworks/ghidra-ida-radare2-comparativa/) — en castellano, sin licencia declarada; solo enlace.
- [R18 Ghidra](https://github.com/NationalSecurityAgency/ghidra) (Apache-2.0) y [x64dbg](https://x64dbg.com/).
- Contenido original del curso bajo CC BY-NC-SA 4.0.

## Mapa del módulo

- [01 · Triaje y flujo](01-flujo-de-trabajo.md) — **disponible**: estático, dinámico y verificación.
- [02 · Ghidra](02-ghidra.md) — en redacción.
- [03 · x64dbg](03-x64dbg.md) — en redacción.
- [04 · WinDbg](04-windbg.md) — en redacción.
- [05 · radare2 y rizin](05-radare2.md) — **disponible**: `aaa`, `pdf`, `axt` y depuración.
- [06 · Flujo completo](06-flujo-completo.md) — **disponible**: reconstrucción de un binario con `strip`.
- [07 · Ejercicios](07-ejercicios.md) — en redacción.
