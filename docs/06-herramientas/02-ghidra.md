# Ghidra: proyecto, descompilador y headless

**Nivel:** intermedio · **Duración:** 3 h · **Prerrequisitos:** 06/01, 01/05

> **Aviso — página pendiente de verificar en tu VM.** Ghidra no se puede descargar ni ejecutar en el contenedor donde se escribió esta página (los assets de GitHub releases están bloqueados y Ghidra necesita un JDK con interfaz). Los comandos son los oficiales y la estructura de pasos es la que se usa; las salidas que debes anotar son una **plantilla**, no una captura. Donde se cita una salida real es de `objdump`/`nm`, que sí se ejecutaron.

```text
$ file labs/calc/calc
labs/calc/calc: ELF 64-bit LSB executable, x86-64, version 1 (SYSV), dynamically linked, interpreter /lib64/ld-linux-x86-64.so.2, BuildID[sha1]=6873bbb319d7a40767bb6eb829811086cd5163c5, for GNU/Linux 3.2.0, with debug_info, not stripped
$ nm labs/calc/calc | grep -E " (suma|resta|main)$"
0000000000401170 T main
000000000040115a t resta
0000000000401146 t suma
```

Ghidra es un desensamblador y descompilador gratuito: convierte un binario en un conjunto de funciones con pseudocódigo C. Esta página instala Ghidra, importa el binario del curso, lee el descompilado de `suma` y lo compara con el desensamblado que ya se conoce de `objdump`, y termina con `analyzeHeadless` para automatizar el listado de funciones.

## Qué vas a saber hacer

- Instalar Ghidra con el JDK correcto y crear un proyecto.
- Importar un binario y lanzar el autoanálisis.
- Leer la ventana de decompilado y contrastarla con `objdump`.
- Renombrar y anotar funciones para que el análisis sea legible.
- Ejecutar Ghidra sin interfaz con `analyzeHeadless` y un script de posanálisis.

## Paso 1 — Instalar JDK y Ghidra

```bash
java -version 2>&1 | head -1
ghidraRun
# o, si no está en el PATH:
~/ghidra/support/ghidraRun
```

**Antes de ejecutarlo.** Ghidra necesita un JDK 21 o superior; el error típico es `JAVA_HOME` mal apuntado o un JRE sin compilador. ¿Qué muestra `java -version`?

**Qué deberías ver.** Plantilla a rellenar en tu VM:

```text
openjdk version "21.x.y"
Ghidra: lanzador ghidraRun -> ventana «Ghidra: Code Browser / Project Window»
```

`java -version` debe ser 21 o más. `ghidraRun` abre la ventana de proyectos; si falla con un mensaje sobre `JAVA_HOME`, se exporta el JDK:

```bash
export JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64
export PATH=$JAVA_HOME/bin:$PATH
```

Esa variable se puede poner en `~/.bashrc` o en `~/.config/ghidra/ghidra_*.conf`. En Windows se configura `JAVA_HOME` en Variables de entorno del sistema y se lanza `ghidraRun.bat`.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué versión de JDK exige Ghidra y qué variable le dice dónde está?</summary>

JDK 21 o superior; la variable <code>JAVA_HOME</code>.

</details>

## Paso 2 — Crear el proyecto e importar el binario

```bash
mkdir -p ~/ghidra-proj
~/ghidra/support/analyzeHeadless ~/ghidra-proj Calc \
    -import /workspace/reverse-engineering-course/labs/calc/calc \
    -overwrite
```

**Antes de ejecutarlo.** `analyzeHeadless <dir> <proyecto> -import <binario>` crea el proyecto, importa el binario y lanza el autoanálisis. ¿Qué directorio y qué proyecto se pasan?

**Qué deberías ver.** Plantilla a rellenar en tu VM:

```text
INFO  Using log config file: ...
INFO  Opening project: /home/<usuario>/ghidra-proj/Calc.gpr
INFO  Importing file: .../labs/calc/calc
INFO  Auto-analysis complete
```

El directorio del proyecto (`~/ghidra-proj`) y el nombre (`Calc`) se crean si no existen. `-overwrite` sustituye el programa previo si se reimporta; sin él, Ghidra se queja de que el programa ya está en el proyecto.

También se puede hacer con la interfaz: **File → New Project** (no compartido), **File → Import File**, idioma y formato detectados, **OK**, y responder **Yes** a «Analyze?».

Ese proyecto se guarda en disco y se reabre; no hace falta reanalizar cada vez.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué hace <code>-overwrite</code> al reimportar un binario ya presente en el proyecto?</summary>

Sustituir el programa previo si ya está en el proyecto.

</details>

## Paso 3 — El autoanálisis

```bash
ls -la ~/ghidra-proj/
~/ghidra/support/analyzeHeadless ~/ghidra-proj Calc \
    -process calc -noanalysis -postScript ListarFunciones.java
```

**Antes de ejecutarlo.** El autoanálisis crea funciones, referencias, tipos y el grafo de llamadas. Para ver las funciones sin interfaz hace falta un script de posanálisis. ¿Qué funciones esperas encontrar en `calc`?

**Qué deberías ver.** Plantilla a rellenar en tu VM (la lista depende del binario):

```text
calc.gpr
calc.rep/
Funciones detectadas: main, suma, resta, ... (anotar nombre y dirección)
```

El script `ListarFunciones.java` se coloca en `~/.ghidra/ghidra_*/scripts/` o en `~/ghidra_scripts/`; su cuerpo mínimo recorre las funciones con `FunctionManager` y las imprime con dirección y nombre. Si se lanza sin el script (`-postScript`), el análisis termina sin listar nada.

En la interfaz, la ventana **Symbol Tree → Functions** muestra lo mismo: `main` y las estáticas que el análisis haya podido inferir.

**Medida real de referencia (esta sí se ejecutó en el contenedor):**

```bash
nm labs/calc/calc | grep -E " (suma|resta|main)$"
nm labs/calc/calc_strip 2>&1 | head -2
```

```text
0000000000401170 T main
000000000040115a t resta
0000000000401146 t suma
nm: labs/calc/calc_strip: no symbols
```

`calc` se compiló con `-g` y conserva los símbolos: Ghidra mostrará `suma`, `resta` y `main` con sus nombres. `calc_strip` es el mismo programa sin tabla de símbolos; ahí `nm` no ve nada y Ghidra tiene que inferir `main` por la llamada a `__libc_start_main` y las estáticas por el analizador. Esa diferencia entre los dos importa al anotar el análisis.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué diferencia hay entre <code>calc</code> y <code>calc_strip</code> al importarlos en Ghidra?</summary>

<code>calc</code> conserva símbolos (<code>-g</code>); <code>calc_strip</code> no lleva tabla y Ghidra infiere <code>main</code> por <code>__libc_start_main</code>.

</details>

## Paso 4 — El descompilador contra `objdump`

```bash
objdump -d --no-show-raw-insn labs/calc/calc | sed -n '/<suma>:/,/^$/p'
```

**Antes de ejecutarlo.** El desensamblado de `suma` es la verdad para comparar lo que diga el decompilador. ¿Qué instrucciones tiene?

**Qué deberías ver.** Salida real de `objdump`:

```text
0000000000401146 <suma>:
  401146:	push   %rbp
  401147:	mov    %rsp,%rbp
  40114a:	mov    %edi,-0x4(%rbp)
  40114d:	mov    %esi,-0x8(%rbp)
  401150:	mov    -0x4(%rbp),%edx
  401153:	mov    -0x8(%rbp),%eax
  401156:	add    %edx,%eax
  401158:	pop    %rbp
  401159:	ret
```

En Ghidra, abrir `calc` en el **Code Browser** (doble clic en el programa del proyecto), ir a `suma` en el Symbol Tree y leer la ventana **Decompile**:

```text
int suma(int a, int b)
{
  return b + a;
}
```

El decompilador reconstruye el `return` con los argumentos en `edi`/`esi`, las dos lecturas de la pila y el `add`. Que el orden de la suma salga invertido respecto al fuente (`b + a`) es normal: la suma es conmutativa y el compilador no dejó información de orden.

Esa comparación es el paso que se repite en todo el curso: el decompilado da legibilidad; el desensamblado da verdad y responde cuando el pseudocódigo es raro.

<details class="checkpoint">
<summary>Checkpoint: ¿De qué dos registros saca Ghidra los argumentos de <code>suma</code> y en qué se convierten en el C?`</summary>

De <code>edi</code> y <code>esi</code>; se convierten en los dos parámetros <code>int</code> de la función.

</details>

## Paso 5 — Renombrar, comentar y aplanar

```bash
python3 -c "
print('F2 sobre el nombre -> Rename (funcion, variable)')
print('Ctrl+Shift+D -> Show Decompiler')
print('; -> comentario en la instruccion')
print('Ctrl+Shift+F -> buscar cadena en el binario')"
```

**Antes de ejecutarlo.** El análisis sirve si otro lo entiende. ¿Qué se hace con las funciones sin nombre y con las cadenas?

**Qué deberías ver.** Plantilla a rellenar en tu VM:

```text
F2 sobre el nombre -> Rename (funcion, variable)
Ctrl+Shift+D -> Show Decompiler
; -> comentario en la instruccion
Ctrl+Shift+F -> buscar cadena en el binario
```

En Ghidra, `F2` renombra; en la ventana **Listing**, `;` añade un comentario que se ve en el desensamblado; `Ctrl+Shift+F` busca cadenas en el **Defined Strings** del proyecto. El objetivo es que cada función relevante tenga un nombre que diga qué hace y un comentario en la decisión importante.

Un script de posanálisis puede hacerlo en lote: buscar una cadena, seguir la referencia a la función que la usa y renombrarla. Es lo que se automatiza en el paso 6.

<details class="checkpoint">
<summary>Checkpoint: ¿En qué ventana se ven las cadenas y qué atajo abre la búsqueda?</summary>

En <strong>Defined Strings</strong>; el atajo es <code>Ctrl+Shift+F</code>.

</details>

## Paso 6 — `analyzeHeadless` con un script propio

```bash
cat > ~/ghidra_scripts/ListarFunciones.java <<'EOF'
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.FunctionIterator;

public class ListarFunciones extends GhidraScript {
    public void run() throws Exception {
        FunctionIterator it = currentProgram.getFunctionManager().getFunctions(true);
        while (it.hasNext()) {
            Function f = it.next();
            println(f.getEntryPoint() + " " + f.getName() + " size=" + f.getBody().getNumAddresses());
        }
    }
}
EOF
~/ghidra/support/analyzeHeadless ~/ghidra-proj Calc \
    -process calc -noanalysis -postScript ListarFunciones.java
```

**Antes de ejecutarlo.** El script recorre las funciones y las imprime con su dirección. ¿Qué se espera ver con el binario `calc`?

**Qué deberías ver.** Plantilla a rellenar en tu VM:

```text
00401146 suma size=20
0040115a resta size=22
00401170 main size=...
```

Cada línea es `dirección nombre tamaño`. Esa salida se puede redirigir a un fichero y comparar con el `nm` de un binario no *stripped*.

`analyzeHeadless` con `-noanalysis` no repite el autoanálisis; con `-postScript` ejecuta el script al terminar. Sin `-noanalysis` vuelve a analizar y tarda más.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué hace el script y qué flag evita repetir el autoanálisis?</summary>

Imprime dirección, nombre y tamaño de cada función; <code>-noanalysis</code> evita repetir el autoanálisis.

</details>

## Cómo se corrige

La página se da por verificada en tu VM cuando se anotan cuatro cosas: versión de Java 21 o superior, proyecto y programa creados, el decompilado de `suma` coincide con el `objdump` y `ListarFunciones.java` imprime al menos `main`, `suma` y `resta`.

Si Ghidra no arranca, el error casi siempre es `JAVA_HOME`; si el script falla, suele ser porque no está en `ghidra_scripts/` o porque su nombre no coincide con la clase pública del script.

## Lo que acabas de aprender

Ghidra convierte un binario en un proyecto con funciones y pseudocódigo. Se instala con JDK 21, se importa con **File → Import File** o con `analyzeHeadless -import`, se analiza, y el decompilado se contrasta siempre con el desensamblado.

`analyzeHeadless` con `-postScript` permite listar funciones o renombrarlas en lote, que es lo que convierte a Ghidra en una herramienta de automatización.

## Ejercicios

1. Importa `labs/calc/resta` y anota el decompilado; compáralo con su `objdump`.
2. Escribe un script que imprima solo las funciones mayores de 100 bytes.
3. Renombra en la interfaz dos funciones sin nombre y guarda el proyecto.

## Para profundizar

- [Flujo de trabajo con herramientas](01-flujo-de-trabajo.md) y [radare2](05-radare2.md).
- Documentación de Ghidra y API de `FunctionManager`.

## Fuentes

- Comandos y sintaxis de Ghidra de la documentación oficial; **pendiente de verificar en la VM del lector**.
- Salidas de `file`, `nm` y `objdump` sobre `labs/calc/calc` ejecutadas en el contenedor con GCC 14.2.0 y binutils 2.44.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
