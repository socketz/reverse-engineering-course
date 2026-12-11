# Ruta de aprendizaje — Fase 2

**Curso:** Reverse Engineering y análisis de sistemas — formación generalista de nivel senior
**Idioma:** español neutro · **Versión:** 3 (núcleo 00–13, Android y taller de explotación incluidos)
**Duración total:** 362 h de núcleo (21 semanas a 17–18 h/semana), más pistas de especialización
**Criterio rector:** progresión cognitiva, no catálogo de recursos.
**Idioma:** castellano. Todo el material adaptado se traduce cuando la licencia lo permite; lo que no, se enlaza y se resume (ver `anexos/politica-de-traduccion.md`, `anexos/plan-de-traduccion.md` y `anexos/glosario.md`).

## Principios de diseño

1. **Un concepto, un laboratorio.** Ningún módulo se cierra sin haber ejecutado algo.
2. **Ninguna herramienta antes de los fundamentos.** Ghidra y los debuggers aparecen en el módulo 06, después de leer ensamblador en el 02 y el 03.
3. **Cada arquitectura arranca en crudo** (registros, instrucciones, ABI) y solo después se carga en un desensamblador.
4. **Anti-cheat y game hacking después del reversing guiado** (07): sin metodología previa, el módulo 09 degenera en recetas.
5. **Kernel, ofuscación y capstone al final**, cuando ya hay criterio para interpretar lo que se ve en ring 0.
6. **Todo laboratorio es legal por construcción**: VMs con snapshots, binarios propios, crackmes publicados, juegos open source en local, CTFs. Nunca sistemas de terceros ni anti-cheats en producción.

## Hilos transversales

El curso no es solo de juegos. Seis hilos atraviesan la ruta de forma deliberada, cada uno en el momento en que el alumno ya puede aprovecharlo:

1. **Malware**: se asoma en 07 (triaje seguro y reglas de manipulación), se profundiza en 11 (packers, crypters, ofuscación real) y se convierte en bloque propio en 13 (pipeline completo, IOCs, YARA, ATT&CK).
2. **Patch diffing**: aparece como técnica en 13, después de que el alumno sabe leer ensamblador, reconocer compiladores y usar BinDiff/Diaphora. Antes sería copiar pasos sin entender el matching.
3. **Arquitecturas alternativas**: MIPS, RISC-V, PowerPC y WebAssembly en 13, con la misma secuencia que 02/03 (registros → ABI → instrucciones → herramienta). MIPS entra antes que ninguna otra porque es el idioma de las botnets IoT.
4. **Android**: entra en el núcleo como módulos 08.1 y 08.2, justo después del reversing guiado y antes de anti-cheat, porque una app móvil —y un juego lo es— equivale a APK + nativo, y ahí se repiten los mismos patrones (JNI, IL2CPP, anti-root).
5. **Explotación**: el taller T0 es obligatorio. No se puede entender un parche, un crash o una mitigación sin haber explotado algo propio una vez.
6. **Hardware (opt-in)**: pista P7, al final y fuera del núcleo. Tiene ruta de 0 € con emulación (QEMU/OVMF, OP-TEE, KVM, `vcan`, ataques de temporización) y ruta física desde 10–20 €. La teoría se cursa siempre; el soldador es opcional.

El videojuego es el hilo conductor de los ejemplos, no el objetivo: las mismas técnicas se aplican a malware, sistemas operativos, firmware y software de escritorio. Un analista que solo sabe de juegos es un técnico de un nicho; uno que sabe de malware, parches y varias ISAs es el perfil senior.

## Cobertura de plataformas

Windows y Linux son las dos plataformas base: **todo módulo con laboratorio se entrega en ambas variantes**. Android es el tercer eje (08.1, y pista P4 para profundizar); MIPS/RISC-V/PowerPC/WASM son arquitecturas, no plataformas, y se cubren en 13.

| Módulo | Windows | Linux | Android | Nota |
|---|---|---|---|---|
| 00 | VM de evaluación | Ubuntu LTS | — | Dos VMs obligatorias desde el día uno |
| 01 | PE, PE-bear, `pefile` | ELF, `readelf`, `objdump` | — | Mismo ejercicio en ambos formatos |
| 02 | MSVC + shadow space | SysV + `gcc -m32` | — | Las dos ABIs de memoria |
| 03 | ARM64 en Windows (opcional) | cross-compile + qemu | Sí (contexto) | Se apoya en 08 |
| 04 | `EPROCESS`, SCM, handles | `task_struct`, systemd, namespaces, eBPF | — | Tabla de equivalencias |
| 05 | MSVC, .NET/CIL, PDB, Go/Rust | GCC/Clang, ELF, DWARF, Go/Rust | DEX/ART | Swift/ObjC solo en P4 |
| 06 | x64dbg, WinDbg, Ghidra | gdb+pwndbg, rizin, Ghidra | jadx/Frida (en 08) | Mismo flujo, distintas herramientas |
| 07 | Crackmes PE | Crackmes ELF | — | Alternancia obligatoria |
| 08.1 | — | Host de análisis | Protagonista | APK + `.so` |
| 08.2 | Unity/Unreal en PC | Mismos formatos | AssetBundle + IL2CPP | `.pak`, `.uasset` |
| 09 | Juegos nativos, AC Windows | Proton/Steam Deck, AC Linux | — | El parque real de la industria es multiplataforma |
| 10 | WDM, `ObRegisterCallbacks` | seccomp, Yama, IMA, eBPF LSM | — | Mismo modelo, distinta superficie |
| 11.1 | PE packers, IAT | ELF packers, `LD_PRELOAD`, `memfd` | — | Solo empaquetado |
| 11.2 | Cripto en PE | Cripto en ELF | — | Constantes comunes |
| 11.3 | Netcode Windows | Netcode Linux | — | protobuf/FlatBuffers |
| 12 | WDM/KMDF, WinDbg, IRP/IOCTL | LKM, ftrace/kprobes, QEMU+gdb | — | Dos formas de ring 0 |
| 13 | PE malware, ATT&CK | ELF malware, persistencia systemd | APK malware (concepto) | |

**Regla de paridad**: si un laboratorio existe solo en una plataforma, el módulo incluye el equivalente explícito en la otra. No hay "Linux opcional" ni "Windows opcional": un reverse engineer senior trabaja con ambos, y cualquier producto de escritorio se despliega en los dos.

## Mapa de la ruta

| Módulo | Título | Nivel | Horas | Prerrequisito inmediato |
|---|---|---|---|---|
| 00 | Nivelación, laboratorio y ética | Principiante | 10 | — |
| 01 | Fundamentos comunes de binarios | Principiante | 14 | 00 |
| 02 | Arquitectura x86/x64 básica | Principiante | 24 | 01 |
| 03 | Arquitectura ARM/AArch64 básica | Principiante | 16 | 02 |
| 04 | Internals de SO: Windows y Linux | Intermedio | 18 | 02, 03 |
| 05 | Lenguajes para reversing | Intermedio | 26 | 04 |
| 06 | Herramientas básicas | Intermedio | 20 | 02–05 |
| 07 | Reversing guiado | Intermedio | 28 | 06 |
| 08.1 | Android y apps móviles | Intermedio | 12 | 03, 05, 06 |
| 08.2 | Motores y formatos de assets | Intermedio | 12 | 05, 06, 08.1 |
| 09 | Game hacking y anti-cheat: fundamentos | Intermedio | 16 | 07 |
| 10 | Integridad de sistemas y anti-cheat | Avanzado | 24 | 09 |
| 11.1 | Ofuscación y packers | Avanzado | 9 | 07, 10 |
| 11.2 | Criptografía aplicada | Avanzado | 8 | 06, 07, 11.1 |
| 11.3 | Protocolos, netcode y canales encubiertos | Avanzado | 7 | 04, 11.2 |
| 12 | Avanzado: kernel en Windows y Linux | Avanzado | 28 | 10, 11 |
| 13 | Malware, patch diffing y arquitecturas alternativas | Avanzado | 34 | 10, 11 |
| — | Taller T0: explotación de binarios propios (obligatorio) | Avanzado | 16 | 07 |
| — | Capstone | Avanzado | 40 | 13 |

**Total:** 306 h de módulos + 16 h del taller T0 + 40 h de capstone = **362 h** de núcleo.

## Plan de 21 semanas

- Semanas 1–2: 00 y 01. Semanas 3–5: 02. Semana 6: 03.
- Semanas 7–8: 04 y 05. Semanas 9–10: 06. Semanas 11–12: 07.
- Semana 13: 08.1 y 08.2. Semanas 14–15: taller T0 (explotación) y 09.
- Semanas 16–17: 10, 11.1 y 11.2. Semana 18: 11.3. Semanas 19–20: 12 y 13 en paralelo (kernel y malware se alimentan mutuamente).
- Capstone: arranca en la semana 19 y se entrega en la 21; con margen, se amplía hasta la 23.
- Las pistas de especialización (ver [Propuesta de temario](anexos/propuesta-temario.md)) se cursan después, no en paralelo: exigen el núcleo completo.

## Correspondencia con perfiles profesionales

El curso no se diseña para una empresa concreta: se diseña para el rol de reverse engineer senior, que existe con nombres distintos en defensa, producto, banca, industria y videojuego.

| Perfil | Qué se le pide | Módulos que lo cubren |
|---|---|---|
| **Malware analyst / threat intel** | Triaje, familias, IOCs, YARA, ATT&CK, informes | 07, 11.1–11.3, 13, pista P6 |
| **Vulnerability researcher** | Fuzzing, causa raíz, primitivas, parches, 1-day | 07, T0, 13, pista P2 |
| **Exploit developer (ofensivo autorizado)** | Heap, mitigaciones, ROP, kernel, automatización | T0, 12, pista P2 |
| **Game security / anti-cheat** | Memoria, telemetría, integridad, kernel, móvil | 08.1, 09, 10, 12 |
| **DFIR / respuesta a incidentes** | Forense de memoria y disco, timeline, detección | 04, 13, pista P6 |
| **Security engineer / product security** | Threat modeling, revisión de diseño, detección como código | 04, 10, pista P6 |
| **Red team / adversary emulation** | Tradecraft, C2, LOTL, evasión y su detección | 09, 10, 13, pista P3 |
| **Hardware / embedded security** | Firmware, JTAG/SPI, TEE, side channels | pista P7 (opt-in) |

**Requisitos transversales** que aparecen en todas las descripciones del rol: C/C++ y lectura de código compilado (02, 05), ensamblador x86-64 y ARM (02, 03), Ghidra/IDA y debuggers (06, 07, 12), Windows y Linux a fondo (04, 06, 12, 13), protocolos (11.3) y escritura técnica (07, 13, capstone).
---

# Módulo 00 — Nivelación, laboratorio y ética

**Nivel:** principiante · **Duración:** 10 h · **Prerrequisitos:** ninguno.

**Objetivos de aprendizaje**
1. Montar un laboratorio aislado y reproducible con snapshots.
2. Explicar el marco legal que permite analizar binarios en España y en la UE.
3. Identificar los límites éticos del reversing aplicado a juegos.
4. Manejar el vocabulario mínimo: binario, desensamblado, decompilado, parche, hook.

**Recursos:** R01 (capítulo introductorio y filosofía), R04 (solo la sección de ética y legalidad), R13 (para repasar C/C++ si hace falta) y documentación oficial de VirtualBox/VMware. Todo lo demás de este módulo es **contenido original**.

**Cómo se combinan:** R01 aporta el encuadre mental del reversing; R04 el encuadre legal del game hacking; R13 se usa solo como lista de refuerzo si el alumno detecta lagunas en C++. No se traduce ninguno: R01 se resume en español con enlace, R04 se cita por secciones.

**Teoría mínima original**
- **Qué es reversing**: recuperar el diseño y la intención de un artefacto compilado a partir de su representación. No es "desproteger", es **comprender**.
- **Tres niveles de lectura**: bytes (hexdump) → ensamblador (desensamblador) → pseudocódigo (decompilador). Cada nivel gana legibilidad y pierde fidelidad.
- **Marco legal, con matices que hay que verificar en el texto vigente** (marcado PENDIENTE DE VERIFICAR en la página de fuentes):
  - UE: Directiva 2009/24/CE, arts. 5 y 6 (actos permitidos y decompilación para interoperabilidad).
  - España: límites sobre programas de ordenador en el TRLPI (arts. 99–102). **Verificar redacción vigente en el BOE.**
  - EE. UU.: DMCA §1201 y sus exenciones trienales de investigación de seguridad. **Verificar la exención vigente.**
  - En todos los casos: la licencia del software manda. Un EULA puede prohibir el análisis incluso donde la ley lo tolera.
- **Regla de oro del curso**: se analiza lo que es tuyo, lo que es libre, o lo que está explícitamente autorizado por escrito. Punto.
- **Ética en anti-cheat**: analizar un anti-cheat para **diseñar mejores defensas** es legítimo y es el trabajo de un equipo de integridad. Publicar un bypass funcional de un anti-cheat en producción no lo es, y además suele violar el EULA y las leyes de acceso no autorizado.

**Laboratorio guiado (legal): crear el laboratorio base**
1. Instala VirtualBox o VMware Workstation Player (gratuitos para uso personal).
2. Crea **VM-A**: Ubuntu 24.04 LTS (4 GB RAM, 2 vCPU, disco 40 GB).
3. Crea **VM-B**: Windows 11 (ISO de evaluación oficial de Microsoft, 90 días). Anota la fecha de expiración.
4. Configura red **solo-anfitrión (host-only)** para ambas y desactiva el portapapeles compartido y las carpetas compartidas.
5. Toma un snapshot `base-limpia` de cada VM **antes** de instalar nada.
6. En VM-A instala: `build-essential`, `gdb`, `binutils`, `file`, `python3-pip`, `radare2`, `qemu-user`, `strace`, `ltrace`, `upx-ucl`.
7. Verifica: `uname -a`, `gcc --version`, `gdb --version`, `r2 -v`.
8. Crea la estructura `/lab/{binarios,notas,herramientas}` y el archivo `lab/README.md` con las versiones exactas y la fecha de creación de cada snapshot.
9. Regla operativa: **un snapshot nuevo antes de cada módulo**. Si algo se rompe, se revierte, no se "arregla".

**Ejercicios**
1. Calcula el SHA-256 de `/bin/ls` y anótalo; repite tras un `apt upgrade` y explica la diferencia.
2. `file /bin/ls` y `readelf -h /bin/ls`: identifica arquitectura, tipo de binario y punto de entrada.
3. Escribe una lista de 5 acciones que **no** harías nunca en este curso y justifica cada una.
4. Redacta un "scope statement" personal de 5 líneas: qué analizarás y qué no.

**Autoevaluación**
1. ¿Qué diferencia hay entre desensamblar y decompilar? → El desensamblador traduce bytes a instrucciones de la ISA; el decompilador reconstruye pseudocódigo de alto nivel, siempre aproximado.
2. ¿Por qué una VM con snapshot y no tu equipo? → Porque el análisis implica ejecutar código desconocido y necesitas reversibilidad total.
3. ¿Un EULA puede prohibir algo que la ley permite? → Sí; la ley fija mínimos, el contrato puede añadir restricciones, y en la práctica el contrato es lo que se litiga.
4. ¿Qué es un crackme? → Programa pequeño hecho explícitamente para practicar reversing, distribuido para ese fin.
5. ¿Analizar un anti-cheat es ilegal? → No por sí mismo; depende de la autorización, del EULA y de si se publican capacidades de evasión operativas.

**Checklist de dominio**
- Puedo explicar: los tres niveles de lectura de un binario y el marco legal aplicable.
- Puedo hacer: crear una VM aislada con snapshot y verificar su toolchain.
- Puedo demostrar: el hash y la cabecera de un binario del sistema, con comandos reproducibles.

**Criterio de avance:** laboratorio reconstruible desde cero en menos de 60 minutos siguiendo tus propias notas.

---

# Módulo 01 — Fundamentos comunes de binarios

**Nivel:** principiante · **Duración:** 14 h · **Prerrequisitos:** 00.

**Objetivos**
1. Describir el mapa de memoria de un proceso y distinguir stack, heap, datos y código.
2. Explicar endianness, alineación y por qué importan al leer un dump.
3. Leer las cabeceras de un PE y de un ELF e identificar secciones, imports y entrypoint.
4. Distinguir VA, RVA, offset de archivo y por qué ASLR/PIE rompen las direcciones fijas.

**Recursos:** R01 (módulos de introducción a binarios), R13 (referencia de C/C++), especificación oficial del formato PE (Microsoft Learn) y del formato ELF (refspecs de la Linux Foundation). **PENDIENTE DE VERIFICAR** la URL exacta de la especificación ELF vigente antes de publicarla.

**Cómo se combinan:** R01 da el recorrido práctico; la especificación PE se usa como referencia puntual (no se traduce: es documentación con licencia propia); ELF se explica con `readelf` en la VM. Teoría, diagramas y ejercicios son originales.

**Teoría mínima original**
- **Memoria virtual**: cada proceso cree tener toda la memoria. El SO traduce direcciones virtuales a físicas por páginas (4 KiB en x86-64, 16 KiB en AArch64).
- **Mapa típico**: código (`.text`, RX), datos inicializados (`.data`, RW), solo-lectura (`.rdata`/`.rodata`), BSS (sin inicializar, no ocupa espacio en disco), heap (crece hacia arriba), stack (crece hacia abajo en x86, hacia abajo también en AArch64), bibliotecas mapeadas, y en Windows el PEB/TEB.
- **Endianness**: x86 y AArch64 en modo normal son **little-endian**. Al leer `0x11223344` en un dump little-endian verás `44 33 22 11`. Confundirlo es el error nº1 al buscar un valor en memoria.
- **Alineación y padding**: una `struct { char c; int i; }` ocupa 8 bytes, no 5. Ese hueco aparece como basura en el decompilado.
- **PE vs ELF**, en paralelo:

  | Concepto | PE (Windows) | ELF (Linux) |
  |---|---|---|
  | Cabecera | `IMAGE_DOS_HEADER` + `IMAGE_NT_HEADERS` | `Elf64_Ehdr` |
  | Secciones | `.text .data .rdata .bss .rsrc` | `.text .data .rodata .bss` |
  | Imports | Import Directory (IAT) | `.dynamic` + PLT/GOT |
  | Entry point | `AddressOfEntryPoint` (RVA) | `e_entry` (VA) |
  | Base | `ImageBase` + ASLR | PIE (`ET_DYN`) |

- **VA vs RVA vs offset**: en PE, la RVA es relativa a la base de la imagen; el offset es la posición en el archivo. `offset = RVA - VirtualAddress + PointerToRawData` de la sección. Esa fórmula es la que usan los editores hexadecimales al saltar a una dirección.
- **ASLR/PIE**: si el binario es PIE, la dirección que ves en el debugger cambia en cada ejecución; por eso se trabaja con **offsets respecto a la base del módulo**.

**Laboratorio guiado**
1. En VM-A: `printf 'int main(){return 0;}' > h.c && gcc h.c -o h && readelf -hS h | head -60`.
2. Localiza `.text`, `.data`, `.bss` y el entrypoint; anota los flags de cada sección.
3. `objdump -d h | head -40`: identifica el prólogo y el retorno de `main`.
4. En VM-B: compila el mismo código con MSVC (`cl /Zi h.c`) y abre el `.exe` con **PE-bear** o **Detect It Easy**; anota `ImageBase`, entrypoint, secciones y DLLs importadas.
5. Con Python y `pefile`: imprime secciones, imports y `IMAGE_OPTIONAL_HEADER.DllCharacteristics` (¿tiene `DYNAMIC_BASE`?).
6. Dibuja a mano el mapa de memoria de ambos procesos y compáralo.
7. Ejercicio de endianness: crea un archivo con `struct.pack('<I', 0x11223344)` y otro con `>I`; examínalos con `xxd`.

**Ejercicios**
1. Calcula el offset de archivo de una RVA dada en un PE real y verifícalo en el hexdump.
2. ¿Por qué `.bss` no ocupa espacio en el archivo? → Solo almacena longitudes; el cargador reserva y pone a cero.
3. Encuentra una `struct` con padding en un binario propio y demuéstralo en el desensamblado.
4. Explica por qué un mismo `printf` aparece en el binario como llamada a la PLT y no al código de libc.

**Autoevaluación**
1. Diferencia entre RVA y offset de archivo. → RVA es relativa a la base en memoria; el offset es la posición en el archivo; se convierten con la tabla de secciones.
2. ¿Qué hace ASLR con tus breakpoints por dirección absoluta? → Los invalida en cada ejecución; hay que usar módulo+offset.
3. ¿Stack crece hacia dónde en x86-64? → Hacia direcciones menores.
4. ¿Qué contiene la IAT? → Direcciones resueltas de funciones importadas, rellenadas por el cargador.
5. ¿Por qué el padding importa en reversing? → Porque desplaza campos y confunde la interpretación de estructuras en memoria.

**Checklist de dominio**
- Puedo explicar: mapa de memoria, endianness, alineación, PE vs ELF, RVA/offset.
- Puedo hacer: leer cabeceras con `readelf`, `objdump`, PE-bear y `pefile`.
- Puedo demostrar: convertir una RVA a offset y verificar el byte en el hexdump.

**Criterio de avance:** dibujar de memoria el mapa de un proceso y localizar `.text` en dos binarios distintos sin ayuda.

---

# Módulo 02 — Arquitectura x86/x64 básica

**Nivel:** principiante · **Duración:** 24 h · **Prerrequisitos:** 01.

**Objetivos**
1. Nombrar los registros de propósito general, de flags y de control de x86-64 y su función.
2. Leer y escribir un subconjunto de ~40 instrucciones que cubre el 90 % del código real.
3. Explicar prólogo/epílogo y reconstruir un stack frame a mano.
4. Distinguir la ABI SysV AMD64 de la Microsoft x64 y localizar los argumentos.
5. Reconocer en ensamblador construcciones de C: `if`, `for`, `switch`, llamadas, `struct`.

**Recursos:** R06-bis (Jorgensen, referencia de instrucciones y Linux), R07 (0xAX/asm, ampliación **solo enlace**, no traducible por CC BY-NC-SA), R01 (recorrido guiado), Intel/AMD manuales oficiales como referencia puntual. **PENDIENTE DE VERIFICAR** la licencia de R06-bis antes de traducir nada.

**Cómo se combinan:** Jorgensen se usa como libro de cabecera por capítulos (no se traduce); R01 aporta el orden práctico; los manuales de Intel se consultan para semántica exacta de flags. Todo el material didáctico en español es original.

**Teoría mínima original**
- **Registros x86-64**: `rax rbx rcx rdx rsi rdi rbp rsp r8–r15`. Cada uno tiene vista de 32 (`eax`), 16 (`ax`) y 8 bits (`al/ah`). Escribir en `eax` **pone a cero** la mitad alta: `mov eax, 1` deja `rax = 0x00000001`.
- **`rip`** apunta a la siguiente instrucción; **`rflags`** guarda ZF, SF, CF, OF, PF, que son el combustible de los saltos condicionales.
- **Stack**: `push` resta 8 y escribe; `pop` lee y suma 8. `rsp` siempre apunta al último dato empujado.
- **Prólogo canónico**: `push rbp; mov rbp, rsp; sub rsp, N`. **Epílogo**: `leave; ret` o `mov rsp, rbp; pop rbp; ret`.
- **ABI**, la tabla que hay que saberse:

  | | SysV (Linux/macOS) | Microsoft x64 (Windows) |
  |---|---|---|
  | Enteros 1–4 | `rdi, rsi, rdx, rcx, r8, r9` | `rcx, rdx, r8, r9` |
  | Flotantes | `xmm0–7` | `xmm0–3` |
  | Retorno | `rax` | `rax` |
  | Shadow space | no | **32 bytes** reservados por el llamador |
  | Stack alineado a | 16 | 16 |

- **Instrucciones núcleo**: `mov movzx movsx lea add sub imul idiv inc dec and or xor not shl shr sar cmp test jmp je jne jg jl call ret push pop nop xchg cmov* set* movs* stos* rep`.
- **`lea` no es `mov`**: `lea rax, [rbx+rcx*4+8]` calcula una dirección o una aritmética sin acceder a memoria. Es el truco más usado por los compiladores.
- **`test rax, rax` + `je`** equivale a `if (x == 0)`. **`cmp` + `jg`** es un `if (signed >)`.
- **`switch`**: con pocos casos, cadena de comparaciones; con muchos y densos, **tabla de saltos** (`.rodata` con offsets). Reconocerla es clave.
- **Optimización**: en `-O2` desaparecen los frames y los argumentos se mueven por registro; no significa que el código "esté ofuscado".
- **x86 de 32 bits**: sigue vivo en malware, drivers antiguos y juegos legacy. Cambia la ABI (`cdecl`, `stdcall`, `fastcall`, `thiscall`), los registros son `eax`–`edi`, y no hay `r8`–`r15`. `stdcall` limpia la pila el llamado, `cdecl` el llamador: confundirlo desalinea el análisis. Se practica en el laboratorio con `gcc -m32`.

**Laboratorio guiado**
1. Escribe en C cinco funciones: `if/else`, bucle `for`, `switch` de 6 casos, llamada a función con 5 argumentos y una `struct` por puntero.
2. Compila: `gcc -O0 -g -S f.c -o f.s` y `gcc -O2 -S f.c -o f2.s`. Diffea ambos `.s`.
3. Desensambla con `objdump -d --no-show-raw-insn` y anota registro a registro qué hace cada bloque.
4. En `gdb`: `b main`, `run`, `si` instrucción a instrucción, `info registers`, `x/8gx $rsp`. Dibuja el frame en papel.
5. Repite con MSVC en VM-B (`cl /Fa /O2`) y localiza el **shadow space** en el llamador.
6. Escribe a mano un programa en ensamblador (NASM) que imprima "hola" con `syscall` de Linux: te obliga a tocar registros, pila y convención.
7. Tarea de decodificación: te damos 6 secuencias de bytes (en `labs/02/bytes.txt`), las decodificas con `ndisasm` y predices el efecto en flags antes de ejecutar.

**Ejercicios**
1. ¿Qué queda en `rax` tras `mov eax, 0xFFFFFFFF`? → `0x00000000FFFFFFFF` (cero extendido).
2. Traduce a C: `xor eax,eax; cmp edi,5; jle .L1`.
3. Encuentra un `lea` que sea suma, no dirección.
4. Explica por qué `sub rsp, 0x28` en Windows no es arbitrario. → 32 bytes de shadow space + alineación.
5. Localiza una tabla de saltos y reconstruye los 6 casos del `switch`.

**Autoevaluación**
1. ¿Qué guarda `rflags` que usa un `jne`? → ZF; `jne` salta si ZF=0.
2. ¿Por qué `mov` a `eax` limpia la parte alta? → Por diseño de x86-64 para evitar dependencias falsas.
3. ¿Dónde están los argumentos 5 y 6 en SysV? → `r8` y `r9`.
4. ¿Qué instrucción implementa `x*5` sin `imul`? → `lea rax,[rax+rax*4]`.
5. ¿Qué delata un frame ausente en `-O2`? → Optimización, no necesariamente ofuscación.

**Checklist de dominio**
- Puedo explicar: registros, flags, prólogo/epílogo y las dos ABIs.
- Puedo hacer: leer un listado de `objdump` y reconstruir el C equivalente.
- Puedo demostrar: traza en `gdb` con el frame dibujado y flags anotados.

**Criterio de avance:** reconstruir 8 de 10 funciones cortas sin mirar el fuente.

---

# Módulo 03 — Arquitectura ARM/AArch64 básica

**Nivel:** principiante · **Duración:** 16 h · **Prerrequisitos:** 02.

**Objetivos**
1. Nombrar los registros AArch64 y explicar `xzr`, `sp`, `pc` y `PSTATE`.
2. Leer instrucciones A64 de load/store y distinguirlas de las de x86.
3. Explicar AAPCS64 y localizar argumentos y retorno.
4. Situar ARM en el contexto real: Android (`arm64-v8a`), móvil, IoT y embebido, y por qué domina fuera del PC.
5. Distinguir A32, Thumb y A64 sin confundirlos.

**Recursos:** R08 (freeCodeCamp ARM, enlace), R01 (parte ARM64), documentación oficial de Arm (ARM Architecture Reference Manual, **PENDIENTE DE VERIFICAR** licencia de redistribución).

**Cómo se combinan:** R08 da el vocabulario inicial (vídeo + artículo); R01 traduce esos conceptos a ejercicios concretos; el manual Arm se consulta para encoding. Nada se traduce; se resume y se enlaza.

**Teoría mínima original**
- **Registros**: `x0–x30` (64 bits), con alias de 32 bits `w0–w30`. `x31` no existe como registro direccionable: es `sp` en contexto de pila y `xzr`/`wzr` (cero) en el resto. `x29` es frame pointer, `x30` link register (dirección de retorno).
- **No hay `rip` implícito**: `pc` existe pero no se escribe directamente.
- **ISA limpia y fija**: todas las instrucciones A64 son de **4 bytes** y alineadas. No hay instrucciones de longitud variable como en x86: facilita el desensamblado.
- **Load/store**: la aritmética **no toca memoria**. `ldr x0, [x1, #8]` y `str w0, [x1, x2, lsl #2]` son el pan de cada día.
- **AAPCS64**: argumentos en `x0–x7`, retorno en `x0`, pila alineada a 16. Prólogo típico: `stp x29, x30, [sp, #-16]!` y `mov x29, sp`; epílogo: `ldp x29, x30, [sp], #16; ret`.
- **32 vs 64 bits**: en A32 hay modos ARM y Thumb (16/32 bits mezclados, bit de estado); en A64 no. Un binario Android puede ser `armeabi-v7a` (A32/Thumb) o `arm64-v8a` (A64): no se analizan igual.
- **Contexto Android**: la app es un APK (ZIP) con `classes.dex` (Java/Kotlin → bytecode) y `lib/<abi>/*.so` (nativo). El reversing de un juego suele ocurrir en el `.so` (Unity IL2CPP, Unreal). `JNI` es el puente Java↔nativo.
- **ARM32 (A32/Thumb)**: sigue siendo la ISA de buena parte del IoT y de malware de routers/cámaras. Registros `r0`–`r15`, `pc` es `r15`, `lr` es `r14`, `sp` es `r13`; argumentos en `r0`–`r3`. Thumb mezcla instrucciones de 16 y 32 bits: un desensamblado que empieza en el offset equivocado produce basura. Se profundiza en el módulo 13.

**Laboratorio guiado**
1. En VM-A: `sudo apt install gcc-aarch64-linux-gnu qemu-user`.
2. Compila el mismo `f.c` del módulo 02: `aarch64-linux-gnu-gcc -O0 -S f.c -o f_arm.s`.
3. Ejecuta con `qemu-aarch64 ./f_arm` y compara salida con la versión x86.
4. `aarch64-linux-gnu-objdump -d f_arm | head -80`: identifica `stp/ldp`, `mov`, `bl`, `ret`.
5. Traza con `gdb-multiarch` + `qemu-aarch64 -g 1234`: `target remote :1234`, `info registers`, `x/8gx $sp`.
6. Compara prólogos x86-64 vs AArch64 en una tabla de dos columnas y explica las diferencias.
7. **Android (opcional pero recomendado)**: instala Android Studio, crea un emulador `arm64-v8a`, compila un `.so` con NDK y examínalo con `llvm-objdump`. Sin dispositivo físico.
8. Reto de lectura: identifica en un `.so` propio la función que suma dos enteros y su llamada desde JNI.

**Ejercicios**
1. ¿Qué hace `stp x29, x30, [sp, #-16]!`? → Reserva 16 bytes y guarda frame pointer y link register; el `!` actualiza `sp`.
2. Traduce a C: `ldr w0, [x1]; add w0, w0, #1; str w0, [x1]`.
3. ¿Por qué no hay `push`/`pop` en A64? → La ISA usa load/store con pre/post-incremento; `push` es azúcar de A32.
4. ¿Dónde está el 5º argumento? → `x4`.
5. ¿Qué implica que un `.so` sea `armeabi-v7a`? → A32/Thumb, no A64; registros y ABI distintos.

**Autoevaluación**
1. ¿Qué es `xzr`? → Registro cero: leer da 0, escribir se descarta.
2. ¿Cuántos bytes mide una instrucción A64? → Siempre 4.
3. ¿Qué registro guarda el retorno de `bl`? → `x30` (link register).
4. ¿La aritmética accede a memoria? → No; solo load/store.
5. ¿Qué capa analizas en un juego Unity? → El `.so` nativo generado por IL2CPP, no el C# original.

**Checklist de dominio**
- Puedo explicar: registros A64, load/store, AAPCS64 y la diferencia con A32/Thumb.
- Puedo hacer: compilar y trazar código AArch64 con qemu y gdb-multiarch.
- Puedo demostrar: tabla comparativa x86-64 vs AArch64 de un mismo código.

**Criterio de avance:** reconocer un prólogo AArch64 en un listado sin etiquetas ni contexto.

---

# Módulo 04 — Internals de sistemas operativos: Windows y Linux

**Nivel:** intermedio · **Duración:** 18 h · **Prerrequisitos:** 02 y 03.

**Objetivos**
1. Distinguir proceso, hilo y sus estructuras internas.
2. Explicar memoria virtual, paginación y fallos de página.
3. Describir el paso de user mode a kernel mode por syscall.
4. Explicar cómo el cargador resuelve imports y qué es el PEB/TEB.
5. Leer la actividad de un proceso con herramientas de sistema.

**Recursos:** R09 (NetAcad, solo enlace, propietario), R10 (Stallings por capítulos, solo referencia), documentación oficial de Windows Internals (Microsoft Learn / Sysinternals) y `man` de Linux.

**Cómo se combinan:** R09 aporta vocabulario estructurado; R10 profundiza en capítulos 3 (procesos), 8 (memoria virtual) y 9 (uniprocesador/multiprocesador); las prácticas son originales sobre la VM. Nada se reproduce.

**Teoría mínima original**
- **Proceso vs hilo**: el proceso es el contenedor (espacio de direcciones, handles, token); el hilo es la unidad de ejecución (pila, contexto de registros, TLS). En Windows: `EPROCESS`/`ETHREAD`; en Linux: `task_struct`.
- **Memoria virtual**: tabla de páginas multinivel (4 niveles en x86-64: PML4 → PDPT → PD → PT). Cada entrada mapea 4 KiB, 2 MiB o 1 GiB. Un acceso a página no presente genera un **page fault** que el SO resuelve (o mata el proceso).
- **User vs kernel mode**: ring 3 vs ring 0. El código de usuario no puede ejecutar instrucciones privilegiadas; para pedir algo, **syscall**.
  - Linux x86-64: `rax` = número, `syscall`, retorno en `rax`.
  - Windows: `syscall` con número en `eax`, parámetros en registros; la tabla **SSDT** mapea número → función del kernel.
  - **WOW64**: un proceso de 32 bits en Windows 64 usa `syscall` con una capa de traducción; desorienta al principiante.
- **Cargador PE**: lee cabeceras, mapea secciones, aplica relocations (si ASLR), resuelve la IAT recorriendo la tabla de imports, ejecuta **TLS callbacks** (punto de entrada oculto muy usado en ofuscación) y salta al entrypoint.
- **Handles y objetos**: el kernel expone recursos como objetos con permisos; un handle es un índice a la tabla del proceso. `ObRegisterCallbacks` (Windows) permite interceptar la apertura de handles: base de muchos anti-cheats.
- **Por qué importa en juegos**: el anti-cheat de kernel ve lo que el de user mode no: handles, hilos ocultos, páginas con permisos raros, drivers cargados.

- **Linux**: el proceso es `task_struct`; `/proc/<pid>/{maps,status,fd}` es la ventana de inspección; los **namespaces** (mnt, pid, net, user) aíslan la vista del sistema y los **cgroups v2** limitan CPU/memoria; **systemd** gestiona servicios, cgroups y journal; `ptrace` es la base de `gdb` y de buena parte del instrumentation.
- **Windows**: objetos y handles, registry como base de configuración, **SCM** para servicios, PEB/TEB por proceso/hilo, job objects y tokens de privilegio.

  | Concepto | Windows | Linux |
  |---|---|---|
  | Proceso | `EPROCESS` | `task_struct` |
  | Servicio | SCM (`services.msc`) | unidad systemd |
  | Mapa de memoria | `VirtualQueryEx` | `/proc/<pid>/maps` |
  | Traza de syscalls | ETW / API Monitor | `strace` / `perf` / `bpftrace` |
  | Depurador | WinDbg / x64dbg | gdb / pwndbg |

**Laboratorio guiado**
1. En VM-A: `strace -f -e trace=openat,mmap,read ./h` y clasifica las llamadas.
2. `cat /proc/self/maps` desde un script propio y localiza heap, stack y libc.
3. Escribe un programa C que haga `mmap` de 1 MiB, escriba y haga `mprotect` a ejecutable; traza con `strace`.
4. En VM-B: Process Explorer → propiedades de `notepad.exe`: pestañas Performance, Threads, TCP/IP, `.NET`. Anota handles e hilos.
5. `listdlls`, `handle`, `procexp` (Sysinternals) sobre un proceso propio.
6. Con Python `psutil`: lista procesos, hilos y memoria RSS; guarda CSV.
7. Inspecciona la IAT de un `.exe` propio con PE-bear y explica qué rellena cada entrada.
8. **Sin kernel todavía**: dibuja el recorrido user→kernel de una llamada `ReadFile` con sus capas (kernel32 → ntdll → syscall → kernel).
9. **Linux, aislamiento**: `unshare -pf --mount-proc bash` y comprueba que dentro eres PID 1; crea un cgroup v2 y limita la CPU de un proceso propio; escribe una unit de systemd para tu binario y lee `journalctl -u`.
10. **Linux, telemetría**: traza `sys_enter_openat` de tu binario con `bpftrace` y compara la salida con `strace`. Anota qué añade cada herramienta.

**Ejercicios**
1. ¿Cuántas entradas tiene una tabla de páginas de 4 niveles para 1 GiB? → 512³ entradas de 4 KiB, o una entrada de 1 GiB en PD.
2. ¿Qué diferencia hay entre un handle heredado y uno duplicado?
3. ¿Por qué un TLS callback puede ejecutarse antes de `main`? → El cargador los invoca durante la inicialización del proceso.
4. ¿Qué ve un anti-cheat de kernel que no ve uno de user mode?
5. Traza en `strace` un `write` a stdout y explica el retorno.

**Autoevaluación**
1. ¿Qué estructura representa un proceso en Windows? → `EPROCESS`.
2. ¿Qué es un page fault? → Excepción por acceso a página no presente; el SO la resuelve o termina el proceso.
3. ¿Qué registro lleva el número de syscall en Linux x86-64? → `rax`.
4. ¿Qué es la SSDT? → Tabla de descriptores de servicio del kernel de Windows.
5. ¿Por qué WOW64 confunde al reversing? → Procesos de 32 bits con transiciones distintas y dos `ntdll`.

**Checklist de dominio**
- Puedo explicar: proceso/hilo, paginación, syscall, carga de PE, handles.
- Puedo hacer: trazar syscalls y mapear memoria de un proceso propio.
- Puedo demostrar: diagrama user→kernel de una llamada concreta con evidencia de `strace`/Process Explorer.

**Criterio de avance:** explicar sin notas qué ocurre desde `fopen` hasta el `read` del kernel.

---

# Módulo 05 — Lenguajes para reversing

**Nivel:** intermedio · **Duración:** 26 h · **Prerrequisitos:** 04.

**Objetivos**
1. Explicar el pipeline de compilación y cómo cada fase deja huellas en el binario.
2. Reconocer construcciones de C++ (vtables, RTTI, STL, excepciones, name mangling).
3. Analizar un assembly .NET a nivel de CIL y su JIT.
4. Analizar bytecode Java/Android con decompiladores.
5. Explicar marshaling e interop (P/Invoke, JNI, COM) y su relevancia en juegos.

**Recursos:** R13 (índice CC BY 4.0, se enlazan libros concretos con su propia licencia), documentación oficial de .NET y de la JVM, R14 (descartado: solo se menciona como alternativa obsoleta). Contenido teórico original.

**Cómo se combinan:** R13 se usa como **mapa**, no como contenido: se eligen 2 libros por lenguaje y se enlazan. La teoría de "cómo se ve el C++ en ensamblador" es propia porque ningún recurso del inventario la cubre bien.

**Teoría mínima original**
- **Pipeline**: fuente → preprocesador → compilador (IR) → optimizador → generador de código → ensamblador → enlazador. Cada `-O` cambia el resultado; `-O0` conserva frames y variables, `-O2` los destruye, `-Os` prioriza tamaño y genera código más raro de leer.
- **C++ en el binario**:
  - **Name mangling**: `_ZN4Game6Player3hitEi` (Itanium) vs `?hit@Player@Game@@QEAAXH@Z` (MSVC). Saber demangler es obligatorio: `c++filt`, `undname`.
  - **Vtables**: un objeto polimórfico guarda un puntero a la tabla de funciones virtuales; la llamada es `call [rax+8]`. Reconocerlo explica la mitad de los "call indirecto" raros.
  - **RTTI**: `type_info` con nombres de clase; en Windows MSVC aparece en `.data` como structures con `.?AV...`.
  - **STL**: `std::string` es un objeto con puntero, tamaño y capacidad (SSO de 16 bytes); `std::vector` es tres punteros. Ver tres punteros contiguos suele ser un vector.
  - **Excepciones**: en MSVC, SEH con `__try/__except`, tablas de unwind en `.pdata`/`.xdata`. En GCC, `__cxa_throw`.
- **.NET/C#**: el assembly contiene **metadata** (tipos, métodos, firmas) y **CIL**. El JIT compila a nativo en tiempo de ejecución, así que el binario en disco es IL, no código máquina. Decompiladores (`ILSpy`, `dnSpy`) recuperan C# casi exacto — por eso los juegos usan **IL2CPP** (Unity): convierte C# a C++ y luego a nativo, matando esa comodidad.
- **Java/Android**: `.class`/`.dex` → bytecode JVM/ART. `jadx` recupera Java legible; en Android el interés está en el `.so` nativo y en el puente JNI.
- **Marshaling**: `DllImport`/`P/Invoke` (C# → nativo), `JNI` (Java → nativo), `COM` (vtable binaria), `extern "C"` (sin mangling). Cada frontera es un punto de interrupción natural para el analista.
- **Rust**: mangling v0 (`_RNv...`), `Result`/`panic` con cadenas de pánico que delatan rutas del código fuente, y `drop` con limpieza determinista. Se reconoce por los símbolos, no por el aspecto del ensamblado.
- **Go**: binarios grandes y estáticos, con **`pclntab`** que contiene la tabla de funciones y a menudo las rutas completas del código. `go tool nm` y `GoReSym` recuperan nombres; sin herramientas, el decompilado es un desierto. Muy común en backends, herramientas y malware reciente.
- **Swift/Objective-C**: si se trabaja con Apple. Mangling Swift (`_$s...`), runtime de ObjC con `objc_msgSend` (dispatch dinámico), y metadatos en `__objc_*`. Solo se profundiza en la pista P4; aquí basta reconocerlos.

**Laboratorio guiado**
1. C++: escribe una clase con método virtual, un `std::vector` y un `std::string`; compila con `-O0` y `-O2`; localiza la vtable y la llamada indirecta.
2. `nm -C` y `c++filt` sobre el binario: lista símbolos y demangle.
3. C#: compila con `dotnet build` una consola con una comprobación de licencia ficticia; ábrela con ILSpy y con `ildasm`; localiza el método y su IL.
4. Modifica el IL con `dnSpy` en **tu propio** assembly y observa el cambio (laboratorio de lectura, no de cracking).
5. Java: compila `javac` un `if` y desensambla con `javap -c`; después abre una app de F-Droid con `jadx` y localiza una comprobación de red.
6. Interop: escribe una función C nativa, expórtala con `extern "C"` y llámala desde C# con `DllImport`; rompe la firma a propósito y documenta el fallo.
7. Tabla final: para el mismo `if`, escribe el equivalente en C, C++ `-O2`, CIL y bytecode JVM.
8. **Rust y Go**: compila el mismo programa en Rust (`rustc -O`) y en Go (`go build`), y recupera nombres de funciones con `nm`, `go tool nm` y Ghidra. Documenta qué metadatos sobreviven en cada caso.

**Ejercicios**
1. Demangle tres símbolos y di a qué clase pertenecen.
2. Encuentra una vtable y sus 3 primeras entradas.
3. ¿Por qué IL2CPP complica el reversing frente a C# puro?
4. Localiza un `std::string` corto y explica por qué no hay heap.
5. Explica qué cambia en el binario al pasar de Debug a Release.

**Autoevaluación**
1. ¿Qué es el name mangling y por qué existe? → Codifica firma y espacio de nombres para el enlazador.
2. ¿El CIL se ejecuta directamente? → No; el JIT lo compila (o AOT en algunos escenarios).
3. ¿Qué es IL2CPP? → Traducción de C# a C++ y compilación nativa, típica de Unity.
4. ¿Qué estructura delata un `std::vector`? → Tres punteros: begin, end, capacity.
5. ¿Qué es P/Invoke? → Mecanismo de .NET para llamar funciones nativas.

**Checklist de dominio**
- Puedo explicar: pipeline, mangling, vtables, CIL, JNI, IL2CPP.
- Puedo hacer: compilar y decompilar C++, C# y Java propios.
- Puedo demostrar: el mismo algoritmo en cuatro representaciones, con capturas.

**Criterio de avance:** identificar lenguaje y compilador probable de un binario opaco en menos de 5 minutos.

---

# Módulo 06 — Herramientas básicas

**Nivel:** intermedio · **Duración:** 20 h · **Prerrequisitos:** 02, 03, 04, 05.

**Objetivos**
1. Ejecutar el triaje de un binario desconocido con herramientas ligeras.
2. Usar Ghidra para análisis estático: autoanálisis, decompilador, tipos y cross-references.
3. Usar x64dbg para análisis dinámico: breakpoints, memoria, pila, parcheo temporal.
4. Usar WinDbg en modo user-mode con símbolos.
5. Usar radare2/rizin y Cutter como alternativa libre y scriptable.
6. Aplicar el flujo **estático → dinámico → decompilado → verificación**.

**Recursos:** R01 (flujo guiado), R02 (LLNL ghidra-101, BSD-3 non-commercial), R11 (Microsoft Learn WinDbg, CC BY 4.0), R12 (comparativa en español, solo enlace), Ghidra oficial (Apache-2.0), x64dbg (`x64dbg/docs`), y r2/rizin.

**Cómo se combinan:** R02 aporta ejercicios concretos de Ghidra; R01 el orden de trabajo; R11 la referencia de WinDbg; R12 el marco comparativo (lectura en español). Traducciones: ninguna. Se resumen y enlazan; las guías paso a paso son originales sobre binarios propios.

**Teoría mínima original**
- **Triaje antes de abrir el decompilador**: `file`, `sha256sum`, strings, entropía, Detect It Easy (compilador, packer, lenguaje), imports sospechosos (`VirtualAlloc`, `IsDebuggerPresent`, `CreateRemoteThread`), secciones anómalas.
- **Ghidra**: proyecto → import → autoanálisis (analizadores: desensamblador, decompilador, referencias). Flujo: listar funciones → renombrar → tipar (`Edit Function Signature`) → decompilador → `Ctrl+Shift+F` referencias. El decompilador miente con elegancia: siempre se valida en el listado.
- **x64dbg**: pestañas CPU (desensamblado + registros + pila), Dump (memoria), Stack, Breakpoints, Symbols. Breakpoints: software (`INT3`, modifica el byte), hardware (registros de depuración, no modifica memoria), memoria. `Follow in Dump` sobre un registro es el gesto más rentable.
- **WinDbg**: `!analyze -v`, `.symfix`, `.reload`, `lm`, `!peb`, `kb`, `dt`, `bp`, `.ecxr`. En user-mode basta con `windbg -o programa.exe`.
- **radare2**: `aaa`, `afl`, `pdf @ main`, `iz`, `/x`, `oo+`? (evitar magia), y `r2 -A`. Cutter da la misma potencia con GUI.
- **Regla del flujo**: la hipótesis nace en estático, se confirma en dinámico y se reescribe en el decompilado. Si el decompilado y el debugger discrepan, gana el debugger.
- **Equivalentes en Linux**: `gdb` + `pwndbg`/GEF para dinámico, `rizin`/Cutter para estático, `ltrace` para llamadas a librería, `perf` y `bpftrace` para trazas de sistema. El flujo es idéntico; cambian los nombres y los atajos. Un analista que solo sabe x64dbg se queda a medias en el día a día profesional, donde hay servidores y clientes Linux.

**Laboratorio guiado (binarios propios)**
1. Escribe `check.c`: pide una clave por `argv[1]`, la compara con una transformación simple (XOR + suma) y devuelve 0/1. Compílalo en VM-A y VM-B.
2. Triaje: `file`, `strings`, entropía con `binwalk -E` o `diec`. Anota en la plantilla de triaje.
3. Ghidra: importa, autoanaliza, localiza `main`, renombra variables, tipa el `char*`, lee el decompilado y **predice la clave** sin ejecutar.
4. Verifica la predicción ejecutando el binario con la clave calculada.
5. x64dbg: pon breakpoint en la comparación (`cmp`), ejecuta con una clave falsa, lee los buffers en Dump y confirma la transformación.
6. Repite la localización en r2: `aaa; afl; s main; pdf`.
7. WinDbg: abre el `.exe`, `bp` en la función de comprobación con símbolos, `kb` para ver el call stack.
8. Rellena una tabla comparativa Ghidra / x64dbg / WinDbg / r2 con: velocidad de carga, calidad del decompilado, scripting, curva de aprendizaje.
9. **Linux**: repite los pasos 3–6 con `gdb` + `pwndbg` sobre el mismo binario compilado en VM-A: breakpoint en la comparación, `x/16gx $rsp`, `vmmap`, `checksec`.
10. **Linux, sin GUI**: resuelve el binario completo en `rizin` y guarda el guion de comandos en `labs/06/solve.r2`. Debe ser reproducible por otra persona.

**Ejercicios**
1. Predice la clave solo con el decompilado y demuéstralo.
2. Localiza el mismo `cmp` en las cuatro herramientas y anota su dirección en cada una.
3. Cambia un `jne` por `je` en x64dbg y explica por qué el parche no sobrevive al reinicio.
4. Identifica el compilador y las flags probables de un binario dado.
5. Escribe un script de Ghidra (Python/Jython) que liste funciones con `strcmp` como referencia.

**Autoevaluación**
1. ¿Breakpoint software vs hardware? → `INT3` modifica un byte; hardware usa DRx y no toca memoria.
2. ¿Por qué el decompilado no es fuente? → Reconstrucción heurística; pierde tipos, macros y a veces el control de flujo.
3. ¿Qué te dice una entropía alta? → Compresión o cifrado (packer), no necesariamente malware.
4. ¿Qué comando de WinDbg muestra los módulos cargados? → `lm`.
5. ¿Cuándo usar r2 en vez de Ghidra? → Automatización, entornos sin GUI, análisis por lotes.

**Checklist de dominio**
- Puedo explicar: el flujo estático→dinámico y las capacidades de cada herramienta.
- Puedo hacer: triaje, decompilado navegable y breakpoint funcional en un binario simple.
- Puedo demostrar: una clave deducida estáticamente y confirmada en el debugger.

**Criterio de avance:** resolver un crackme trivial propio en menos de 30 minutos, con notas reproducibles.

---

# Módulo 07 — Reversing guiado

**Nivel:** intermedio · **Duración:** 28 h · **Prerrequisitos:** 06.

**Objetivos**
1. Aplicar una metodología hipótesis→verificación documentada.
2. Reconocer rutinas comunes: validación de cadenas, checksums, base64, XOR, RC4.
3. Navegar binarios sin símbolos y sin decompilado fiable.
4. Escribir writeups técnicos reproducibles.
5. Resolver retos de dificultad creciente en entornos legales.

**Recursos:** R01 (recorrido), R03 (FLARE Learning Hub), R02 (Ghidra), crackmes.one, pwn.college, picoCTF. Todos: enlace y resumen; nada copiado.

**Cómo se combinan:** R01 y R03 dan secuencias de aprendizaje probadas; crackmes.one y pwn.college aportan los binarios de práctica; el laboratorio propio fija la plantilla de writeup. La metodología y las plantillas son originales.

**Teoría mínima original**
- **Método en 6 pasos**: (1) triaje y objetivo del binario; (2) mapa de funciones y cadenas; (3) hipótesis del algoritmo; (4) verificación dinámica; (5) reconstrucción en pseudocódigo propio; (6) writeup con evidencia.
- **Reconocer algoritmos**: base64 por el alfabeto `A-Za-z0-9+/=` y los shifts de 6 bits; XOR por bucles byte a byte con clave constante; CRC32 por la tabla de 256 enteros; RC4 por dos arrays de 256 y el KSA; hashes por constantes (`0x67452301` MD5/SHA1, `0x6a09e667` SHA-256).
- **Binarios sin símbolos**: empieza por `main` (referencia a `__libc_start_main` en Linux, `GetCommandLineA`/`__scrt_common_main` en Windows), sigue las cadenas y los imports, y usa el grafo de llamadas.
- **Anti-análisis ligero**: `IsDebuggerPresent`, `ptrace`, `rdtsc` timing. Se documenta como observación, no se derrota.
- **Ética operativa del módulo**: solo crackmes publicados, CTFs y binarios propios. Nunca software comercial, nunca parches distribuidos, nunca bypass de licencias reales.
- **Puente a malware**: un binario malicioso se analiza con el mismo método, pero con reglas añadidas: VM sin red, sin carpetas compartidas, snapshot previo, hash antes de tocar, y **nunca** ejecución en el equipo anfitrión. En este módulo solo se hace triaje **estático** de un binario propio con características maliciosas simuladas; las muestras reales viven en el módulo 13.

**Laboratorio guiado (progresión de 4 retos)**
1. **Reto A (crackme propio, dificultad 1)**: clave en texto plano comparada con `strcmp`. Resolver estático y dinámico.
2. **Reto B (crackme propio, dificultad 2)**: clave transformada (XOR con clave derivada del nombre de usuario). Escribir el keygen en Python.
3. **Reto C (crackme público de crackmes.one, dificultad 1–2)**: descargar, verificar hash, resolver sin leer los writeups.
4. **Reto D (CTF de picoCTF, categoría Reverse Engineering)**: resolver y documentar.
5. **Reto E (malware simulado)**: compilas tú mismo un binario que "quiere" persistir (clave `Run` en el registro, copia a `%APPDATA%`) y descargar de `127.0.0.1`. Lo analizas **solo estático** y escribes sus IOCs; después lo ejecutas en la VM aislada, con snapshot, para confirmar el comportamiento.
6. Para cada reto: rellenar `plantilla-writeup.md` con triaje, hipótesis, evidencia (capturas + direcciones), solución, tiempo invertido y qué falló.
7. Sesión de revisión: intercambiar un writeup con otra persona (o autoevaluarlo contra la rúbrica) y corregir.
8. Escribir el keygen de B en Python y validarlo contra 10 entradas aleatorias.

> Nota de seguridad: el Reto E es la primera vez que se ejecuta algo con intención maliciosa. Se hace **solo** en VM sin red, sin portapapeles y con snapshot. Si algo sale mal, se revierte la VM, no se "limpia".

**Ejercicios**
1. Identifica base64 en un binario y extrae la cadena decodificada.
2. Localiza una tabla CRC32 y demuéstralo por su longitud y valores.
3. Resuelve un binario sin decompilador, solo `objdump` + `gdb`.
4. Escribe la reconstrucción en pseudocódigo C del reto C.
5. Cronometra: ¿cuánto tardas en pasar de triaje a primera hipótesis? Objetivo: <10 min.

**Autoevaluación**
1. ¿Cuál es el primer sitio donde miras en un binario sin símbolos? → Entradas del runtime (`main`) y cadenas.
2. ¿Cómo distingues XOR de un cifrado real? → XOR con clave fija y sin difusión; el cifrado real mezcla y expande.
3. ¿Qué debe contener un writeup reproducible? → Pasos, direcciones, hashes, comandos y capturas.
4. ¿Qué haces si el decompilado no cuadra con el debugger? → Confiar en el debugger y revisar el listado real.
5. ¿Puedes resolver un crackme de pago? → Solo si es explícitamente libre y su licencia lo permite; si no, no.

**Checklist de dominio**
- Puedo explicar: la metodología de 6 pasos y el reconocimiento de algoritmos comunes.
- Puedo hacer: resolver 3 retos de dificultad creciente y escribir su writeup.
- Puedo demostrar: un keygen funcional y su validación.

**Criterio de avance:** 3 writeups aprobados por la rúbrica, con evidencia verificable.

---

# Módulo 08.1 — Android y apps móviles

**Nivel:** intermedio · **Duración:** 12 h · **Prerrequisitos:** 03 (ARM), 05 (Java/CIL), 06 (herramientas).

**Objetivos**
1. Diseccionar un APK: manifiesto, DEX, recursos y bibliotecas nativas.
2. Leer smali y el decompilado Java, y saber cuándo el DEX no es el final del camino.
3. Explicar el puente JNI y localizar la función nativa que decide algo importante.
4. Instrumentar una app **propia** con Frida sin repackaging.
5. Reconocer anti-root, anti-debug, anti-tamper y certificate pinning.

**Recursos:** jadx (Apache-2.0), Frida (**licencia a verificar**), Android NDK y documentación oficial, apktool (**PENDIENTE DE VERIFICAR**), OWASP MASTG (**PENDIENTE DE VERIFICAR**).

**Teoría mínima original**
- **APK = ZIP**: `AndroidManifest.xml` (AXML binario), `classes.dex`, `resources.arsc`, `lib/<abi>/*.so`, `META-INF` (firma).
- **DEX y ART**: bytecode Dalvik de registros; ART compila AOT/JIT y guarda `oat`/`vdex`. `smali` es la representación textual; `jadx` intenta Java y falla más de lo que parece.
- **ABI splits**: `arm64-v8a`, `armeabi-v7a`, `x86_64`. El análisis serio se hace sobre `arm64-v8a`.
- **JNI**: `Java_com_empresa_Clase_metodo`; con `RegisterNatives` el símbolo no aparece en la tabla de exportación.
- **Frida**: hooks en Java (`Java.perform`) y nativos (`Interceptor.attach`) sin tocar el APK; requiere dispositivo/emulador con `frida-server`.
- **Protecciones**: ProGuard/R8, anti-root (`su`, `test-keys`), anti-debug (`TracerPid`, `ptrace`), integridad de firma, pinning.

**Laboratorio guiado (solo apps propias o de F-Droid)**
1. Crea `Validadora`: comprobación en Java que llama a `native boolean validate(String)` en C con NDK.
2. `unzip -l`, `jadx-gui`, `apktool d`: anatomía del APK.
3. Localiza en smali la clase de licencia y la declaración `native`.
4. Abre `lib/arm64-v8a/libvalidadora.so` en Ghidra; encuentra `Java_..._validate`.
5. Hook con Frida en emulador propio; observa el retorno con clave falsa.
6. Añade anti-root y anti-debug; verifica que se disparan y documenta cómo se detectarían.
7. Analiza una app open source de F-Droid con código nativo y compara estructura y ofuscación.
8. Informe de 2–3 páginas: anatomía, punto de decisión, protección y detección.

**Ejercicios**
1. ¿Diferencia entre `classes.dex` y `lib/arm64-v8a/*.so`?
2. ¿Por qué `RegisterNatives` complica el análisis?
3. ¿Qué pierde un atacante si ofuscas con R8 y añades pinning?
4. ¿Cómo detectarías un emulador desde la app, y qué haría un atacante para evitarlo? Explícalo, no lo implementes.
5. ¿Por qué el pinning protege el canal y no la lógica?

**Autoevaluación**
1. **¿Qué es AXML?** → Manifiesto en binario; se decodifica con apktool/aapt.
2. **¿Dónde vive la lógica nativa?** → En `lib/<abi>/*.so`, no en el DEX.
3. **¿Qué permite Frida que no permite jadx?** → Ver y modificar estado en ejecución.
4. **¿Qué detecta un anti-tamper?** → Que el APK cambió (firma/hash).
5. **¿Por qué no se analizan APK de Play Store?** → EULA y derechos de autor; se analiza lo propio o lo libre.

**Checklist de dominio**
- Puedo explicar: APK, DEX/ART, JNI, Frida y protecciones.
- Puedo hacer: decompilar, localizar la función nativa y hookear mi app.
- Puedo demostrar: informe con el punto de decisión y la captura de Frida.

**Criterio de avance:** localizar y documentar la función nativa que decide la licencia en tu propia app.

---

# Módulo 08.2 — Motores y formatos de assets

**Nivel:** intermedio · **Duración:** 12 h · **Prerrequisitos:** 05 (C++/CIL) y 06; recomendado 08.1.

**Objetivos**
1. Explicar la arquitectura de un motor (bucle, entidades, recursos) y dónde vive cada dato.
2. Abrir y describir los contenedores habituales: `.pak` (Unreal), `AssetBundle`/`resources.assets` (Unity).
3. Explicar IL2CPP y el papel de `global-metadata.dat`.
4. Escribir un parser propio de una cabecera de contenedor.
5. Tratar los assets como superficie de ataque (parsers en C++).

**Recursos:** juegos open source (SuperTuxKart, GPL; OpenRA, GPL), documentación comunitaria de formatos, AssetRipper/UAssetGUI (**licencias PENDIENTE DE VERIFICAR**). Contenido original.

**Teoría mínima original**
- **Motor**: bucle `input → update → render`, tick fijo, escena/entidades, gestor de recursos. El código dice *cómo*; los assets dicen *qué*.
- **Unity**: `AssetBundle` (LZ4/LZMA), `resources.assets`, `globalgamemanagers`; el código compilado puede ser C# (assemblies) o IL2CPP (nativo + `global-metadata.dat`).
- **Unreal**: `.pak` con índice (versión, offsets comprimidos), `.uasset` con cabecera y tablas de nombres; `.ini` de configuración.
- **Riesgo**: los parsers de assets son C++ expuesto a datos no confiables (mods, descargas). Un `.pak` malformado es una vulnerabilidad clásica de cliente.
- **Ética**: se analizan juegos open source o tus propios builds. Extraer y redistribuir assets con copyright no es parte del curso.

**Laboratorio guiado**
1. Compila un build propio en Unity (o usa SuperTuxKart) y localiza los contenedores.
2. Escribe un parser Python que lea la cabecera de un `AssetBundle`: magic, versión, tamaño, número de bloques.
3. Haz lo mismo con un `.pak` de Unreal: cabecera, índice, offset del primer archivo.
4. En un build IL2CPP, localiza `global-metadata.dat` y explica qué se recupera con él (sin dumpear contenido de terceros).
5. Fuzzéa tu propio parser con entradas mutadas (AFL++ o `radamsa`) y encuentra al menos un crash; corrígelo.
6. Informe: mapa de contenedores, parser propio y análisis de riesgo del parser.

**Ejercicios**
1. ¿Qué diferencia un `AssetBundle` comprimido de uno sin comprimir?
2. ¿Por qué `global-metadata.dat` cambia el juego del análisis?
3. Enumera tres campos de un `.pak` que un atacante puede manipular.
4. ¿Qué validarías primero en un parser de assets?
5. ¿Modding o cheating? Dos ejemplos y su frontera.

**Autoevaluación**
1. **¿Los assets contienen lógica?** → A veces (scripts, tablas, configuración); el código suele estar aparte.
2. **¿Qué es IL2CPP?** → C# → C++ → nativo, con metadatos en un archivo aparte.
3. **¿Por qué fuzzear el parser?** → Porque es la superficie de ataque real del cliente.
4. **¿Qué licencia tienen los assets de un juego comercial?** → Propietaria; no se redistribuyen.
5. **¿Qué gana un analista leyendo assets?** → Configuración, tablas de balance y a veces rutas o URLs.

**Checklist de dominio**
- Puedo explicar: arquitectura de motor, contenedores y IL2CPP.
- Puedo hacer: parser propio de dos formatos y fuzzearlo.
- Puedo demostrar: informe con mapa de contenedores y un crash corregido.

**Criterio de avance:** parser reproducible que lea dos contenedores distintos y resista entradas truncadas.

---

# Módulo 09 — Game hacking y anti-cheat: fundamentos

**Nivel:** intermedio · **Duración:** 16 h · **Prerrequisitos:** 07.

**Objetivos**
1. Delimitar qué es modding legítimo, qué es cheating y qué es investigación de seguridad.
2. Explicar la arquitectura de un motor de juego y dónde vive el estado del juego.
3. Describir a alto nivel cómo funcionan trainers, speedhacks y editores de memoria (concepto, no receta).
4. Enumerar las familias de anti-cheat y qué detecta cada una.
5. Documentar un análisis de un juego open source propio.

**Recursos:** R04 (game-hacking, Unlicense; solo secciones conceptuales), R05 (UltimateAntiCheat, AGPL-3.0; lectura y resumen, sin copiar código), documentación de motores open source.

**Cómo se combinan:** R04 aporta el mapa mental del ecosistema (con filtro ético fuerte: no se enlazan cheats operativos); R05 muestra cómo se ve un anti-cheat real por dentro; el laboratorio usa **AssaultCube** (open source, offline, con bots) para no tocar nada ajeno. Teoría y ejercicios, originales.

**Teoría mínima original**
- **Frontera legal y contractual**: modificar un juego single-player propio o uno open source = legítimo. Alterar un juego online = incumplimiento de EULA y, según jurisdicción, acceso no autorizado. Distribuir cheats = problema adicional. **Este curso no enseña a hacer trampas en online.**
- **Estado del juego**: el motor mantiene un `GameState` en memoria (posiciones, vida, munición). Los trainers localizan esos valores y los escriben. En single-player propio es un ejercicio de lectura de memoria; en online es fraude.
- **Arquitectura de motor**: bucle principal (input → update → render), tick fijo, ECS o herencia de entidades, predicción en red, interpolación. Saber dónde está el tick explica los speedhacks.
- **Familias de anti-cheat**:
  - **Integridad**: hashes de módulos, checksums de memoria de código.
  - **Detección de manipulación**: debuggers, hooks, handles abiertos con permisos de escritura, hilos inyectados.
  - **Validación en servidor**: la más fuerte; el cliente no decide nada importante.
  - **Estadística/heurística**: ratios imposibles, precisión sobrehumana (server-side).
  - **Kernel-mode**: visibility total del sistema (módulo 10).
- **Coste y fricción**: cada capa añade falsos positivos, soporte y riesgo reputacional. Un anti-cheat mal calibrado expulsa jugadores legítimos; eso también es un fallo de ingeniería.
- **Linux y Steam Deck**: buena parte del catálogo de los grandes editores corre en Linux vía **Proton**, que traduce llamadas Win32 a syscalls de Linux. Allí el anti-cheat convive con Wine/Proton, con `ptrace_scope` y con un modelo de permisos distinto; VAC y EAC tienen variantes Linux. Un AC que asume solo Windows deja un agujero, y Steam Deck es un mercado real.
- **Privacidad**: la telemetría de un AC de kernel es sensible. Un RE senior debe saber qué se recoge, por qué y con qué base legal.

**Laboratorio guiado (legal, offline)**
1. Descarga **AssaultCube** (open source, GPL) e instálalo en VM-B **sin conexión a internet**; configura una partida con bots.
2. Localiza el valor de munición con **Cheat Engine** (o `scanmem`/PINCE en Linux): búsqueda inicial, cambio, re-búsqueda, dirección estable.
3. Documenta la cadena de punteros hasta el módulo base (offset estático + offsets internos), **solo como ejercicio de lectura de memoria**.
4. Abre el ejecutable en Ghidra y localiza la función que decrementa la munición; confirma con x64dbg.
5. Escribe un informe de 2 páginas: arquitectura del juego, dónde vive el estado, qué se podría manipular y por qué **no** se hace en online.
6. Analiza el diseño de anti-cheat de un juego open source con AC propio (p. ej. un proyecto con VAC-like en GitHub) y haz una tabla "qué detecta / qué no / falsos positivos".
7. Debate escrito: tres razones por las que la validación en servidor es superior a cualquier AC de cliente.
8. **Linux**: repite el ejercicio de memoria con AssaultCube nativo (paquete de la distro) y `scanmem` en lugar de Cheat Engine. Compara `/proc/<pid>/maps` con la vista de Process Explorer y anota qué información gana y cuál pierde cada plataforma.

**Ejercicios**
1. ¿Por qué una dirección encontrada con Cheat Engine cambia tras reiniciar? → ASLR y reasignación del heap.
2. Explica un speedhack basado en el tick y por qué el servidor puede detectarlo.
3. Enumera 4 señales que un AC de user-mode puede observar sin kernel.
4. Diferencia modding y cheating con dos ejemplos.
5. Escribe la política de uso que aplicarías a un servidor privado.

**Autoevaluación**
1. ¿Qué es un multilevel pointer? → Cadena de offsets desde la base de un módulo hasta el dato.
2. ¿Qué detecta la integridad de código? → Modificaciones de bytes en secciones ejecutables.
3. ¿Por qué el AC de kernel ve más? → Ring 0 puede inspeccionar handles, hilos, páginas y drivers.
4. ¿Qué es un falso positivo en AC y por qué importa? → Detección errónea de un jugador legítimo; destruye confianza.
5. ¿Dónde está el límite ético de este módulo? → Todo lo que afecte a otros jugadores o a servidores ajenos.

**Checklist de dominio**
- Puedo explicar: estado del juego, familias de AC y el límite legal.
- Puedo hacer: localizar y documentar un valor en un juego open source offline.
- Puedo demostrar: informe con cadena de punteros y análisis de un AC real.

**Criterio de avance:** informe aprobado que incluya la sección "por qué esto no se aplica a online".

---

# Módulo 10 — Integridad de sistemas y anti-cheat

**Nivel:** avanzado · **Duración:** 24 h · **Prerrequisitos:** 09.

**Objetivos**
1. Comparar arquitecturas de AC user-mode vs kernel-mode con sus compromisos.
2. Explicar telemetría, heartbeat y correlación cliente-servidor.
3. Describir mecanismos de hardening: callbacks de objeto, protección de procesos, firmas de drivers.
4. Construir un detector propio, ético y documentado, sobre procesos propios.
5. Evaluar un AC con criterios de eficacia, falsos positivos y privacidad.

**Recursos:** R05 (lectura del código AGPL, resumen propio), R03 (módulos de análisis), Microsoft Learn (WDK, `ObRegisterCallbacks`, firma de drivers), y el repositorio de driver samples de Microsoft (**PENDIENTE DE VERIFICAR** licencia MIT antes de reutilizar código).

**Cómo se combinan:** R05 se lee como caso de estudio (no se copia); R03 aporta método de análisis; MS Learn es la fuente normativa. Todo el código del laboratorio es original del alumno.

**Teoría mínima original**
- **User-mode AC**: bajo coste, sin riesgo de BSOD, pero ciego ante manipulación de kernel y limitado por los permisos del proceso. Ve: módulos cargados, memoria de su proceso, handles que él mismo abre, hilos, integridad de sus archivos.
- **Kernel-mode AC**: ve todo el sistema, pero: firma obligatoria (WHQL/EV), riesgo de pantallazo, superficie de ataque enorme (un AC con vulnerabilidad es un vector de escalada), y fricción legal/privacidad. Requiere driver development, no solo reversing.
- **Telemetría**: eventos con timestamp, hash de módulo, PID/TID, flags. Se envía por lotes con **heartbeat**; si el cliente deja de reportar, se sospecha manipulación. La correlación en servidor convierte señales débiles en evidencia.
- **Hardening en Windows**:
  - `ObRegisterCallbacks` para strip de permisos al abrir handles a procesos protegidos.
  - Protección de proceso (`PROCESS_PROTECTION_LEVEL`) en Windows moderno.
  - `PsSetCreateProcessNotifyRoutineEx`, `PsSetLoadImageNotifyRoutine` para eventos.
  - Integridad de código vía hashes de secciones y comparación con imagen en disco.
  - Detección de hilos ocultos y de páginas RWX.
- **Evaluación de un AC**: matriz de amenazas (qué atacante, qué capacidad), tasa de detección, falsos positivos por 1000 sesiones, coste de CPU, impacto en latencia, superficie de ataque del propio AC, cumplimiento de privacidad (GDPR).
- **Linux**: el hardening equivalente existe y no es un juguete: **seccomp-bpf** (filtro de syscalls), **Yama** (`ptrace_scope` restringe la depuración de procesos ajenos), **IMA** (integridad de archivos), **firma de módulos** del kernel con Secure Boot, **eBPF LSM** para políticas en runtime y **fanotify** para eventos de fichero. Un AC o EDR en Linux se construye con estas piezas, no con un driver.
- **AC y EDR comparten ADN**: un EDR es, en la práctica, un anti-cheat generalista: telemetría, callbacks de kernel, hashes de módulos, detección de inyección, respuesta activa. Estudiar AC enseña a leer EDR y viceversa. La diferencia es el modelo de amenaza: el AC defiende la integridad del juego; el EDR, la del endpoint frente a malware. Este curso usa ambos marcos y lo deja explícito en el informe del módulo.
- **Ética de este módulo**: se construye **detección**, no evasión. Publicar cómo se detecta algo es legítimo; publicar cómo evitarlo, no.

**Laboratorio guiado (todo sobre procesos propios)**
1. Escribe en C++ un programa `victima.exe` que haga un bucle y exponga un valor en memoria.
2. Escribe `detector.exe` que, sobre **su propio** proceso o sobre `victima.exe` lanzado por él:
   - compruebe `IsDebuggerPresent` y `CheckRemoteDebuggerPresent`;
   - enumere módulos con `EnumProcessModules` y calcule hashes;
   - detecte páginas con permisos RWX con `VirtualQueryEx`;
   - registre cada evento en un log JSON con timestamp.
3. Añade un "heartbeat" local: si el detector no escribe en 5 s, el registro marca `timeout`.
4. Evalúa tu detector: pruébalo con un debugger adjuntado a **tu** binario y mide cuántos eventos captura y cuántos falsos positivos genera al ejecutar software legítimo (navegador, Office).
5. Documenta 5 formas de evadir tu propio detector **sin implementarlas**, y para cada una indica la mitigación correspondiente. Este es el ejercicio clave: piensas como atacante, entregas como defensor.
6. Lee el código de R05 (AGPL): identifica 3 técnicas y explica su propósito; añade la nota de licencia.
7. Escribe una evaluación de 3 páginas con la matriz de amenazas y la tabla de costes.
8. **Linux**: escribe `detector-linux` (C o Rust) que, sobre procesos propios, compruebe `TracerPid` en `/proc/self/status`, lea `/proc/modules`, detecte ejecutables en `memfd` y registre eventos en JSON. Compáralo con el detector de Windows y documenta qué técnica no tiene equivalente directo en cada lado.

**Ejercicios**
1. ¿Por qué `IsDebuggerPresent` es trivial de evadir y aun así se usa?
2. Diseña un heartbeat que resista pérdida de paquetes.
3. ¿Qué riesgo introduce un AC de kernel con un bug de validación de IOCTL?
4. Calcula el coste: 3 ms de escaneo cada 30 s en 10 000 sesiones.
5. Propón 3 métricas para medir falsos positivos.

**Autoevaluación**
1. ¿Qué permite `ObRegisterCallbacks`? → Interceptar y modificar la concesión de acceso a handles de proceso/hilo.
2. ¿Por qué la firma de driver no basta como seguridad? → Solo acredita origen, no calidad ni ausencia de vulnerabilidades.
3. ¿Qué es un hilo oculto y cómo se detecta? → Hilo no listado por las APIs; se detecta comparando listas y estructuras del kernel.
4. ¿Qué es RWX y por qué es sospechoso? → Página escribible y ejecutable: patrón típico de shellcode.
5. ¿Diferencia entre detección y atribución? → Detectar el hecho; atribuirlo a un jugador concreto y con evidencia.

**Checklist de dominio**
- Puedo explicar: arquitecturas de AC, telemetría, hardening y criterios de evaluación.
- Puedo hacer: un detector propio con logging estructurado y métricas.
- Puedo demostrar: matriz de amenazas y análisis de 5 evasiones con su mitigación (sin implementarlas).

**Criterio de avance:** evaluación aprobada con sección de privacidad y falsos positivos cuantificados.

---

# Módulo 11.1 — Ofuscación y packers

**Nivel:** avanzado · **Duración:** 9 h · **Prerrequisitos:** 07 y 10.

**Objetivos**
1. Distinguir empaquetado, ofuscación y cifrado por sus huellas.
2. Desempaquetar un binario propio con UPX y reconstruir la IAT.
3. Reconocer flattening, predicados opacos y código basura.
4. Entender los protectores con VM (Themida/VMProtect) y por qué no se desvirtualizan a mano.
5. Documentar anti-debug y anti-VM como características del binario.

**Recursos:** UPX (GPL), Scylla, Detect It Easy, Ghidra; literatura primaria de ofuscación (Collberg & Thomborson, **PENDIENTE DE VERIFICAR** disponibilidad y licencia).

**Teoría mínima original**
- **Packer**: comprime/cifra el original y añade un stub que lo reconstruye en memoria; secciones `UPX0`/`UPX1`, entrypoint en el stub, IAT reducida.
- **OEP**: punto de entrada original; el stub termina saltando a él. Se localiza con breakpoints en `VirtualProtect` o en el salto final.
- **Reconstrucción**: dump del proceso + rebuild de imports (Scylla) + verificación de que el volcado ejecuta.
- **Ofuscación de flujo**: flattening (dispatcher + switch), predicados opacos, código muerto, cifrado de cadenas con rutina de descifrado al inicio.
- **Protectores con VM**: interpretan bytecode propio; el análisis rentable es de comportamiento y de huellas, no de desvirtualización manual.
- **Anti-debug/anti-VM**: `IsDebuggerPresent`, `NtQueryInformationProcess`, `rdtsc`, artefactos de VM. Se documentan; no se derrotan.

**Laboratorio guiado**
1. `upx -9` sobre tu binario; compara secciones, entropía y tamaño.
2. Desempaqueta a mano en x64dbg: breakpoint en el salto al OEP, dump con Scylla, rebuild de IAT, verificación.
3. Escribe un binario propio con flattening simple (switch generado) y otro con cadenas cifradas; analízalos y reconstruye la lógica.
4. Añade un predicado opaco y explica cómo lo romperías.
5. Cierra con la tabla: técnica → huella → herramienta → coste de análisis.

**Ejercicios**
1. ¿Por qué UPX es detectable con entropía y `strings`?
2. ¿Qué cambia si el packer usa TLS callbacks?
3. Diseña un predicado opaco y su antídoto.
4. ¿Cuándo merece la pena desvirtualizar y cuándo no?
5. ¿Qué aporta el OEP al informe?

**Autoevaluación**
1. **¿Qué es el stub?** → Código que descomprime y salta al original.
2. **¿Qué es flattening?** → Convertir el flujo en máquina de estados con dispatcher.
3. **¿Por qué la VM de un protector es cara de analizar?** → Hay que interpretar su ISA; el retorno es bajo frente al análisis de comportamiento.
4. **¿Qué revela la entropía?** → Compresión o cifrado, no necesariamente malware.
5. **¿Qué se documenta de un anti-debug?** → Su presencia, su técnica y su efecto, no su bypass.

**Checklist de dominio**
- Puedo explicar: packer vs ofuscador, OEP, IAT, protectores con VM.
- Puedo hacer: desempaquetado manual reproducible.
- Puedo demostrar: tabla técnica/huella/herramienta y un binario propio reconstruido.

**Criterio de avance:** desempaquetado manual desde cero + tabla de huellas.

---

# Módulo 11.2 — Criptografía aplicada al reversing

**Nivel:** avanzado · **Duración:** 8 h · **Prerrequisitos:** 06 y 07; recomendado 11.1.

**Objetivos**
1. Identificar algoritmos por constantes y estructura, no por adivinación.
2. Distinguir codificación, cifrado y hash.
3. Reconocer cifrado de cadenas y extraer claves.
4. Analizar el uso (y el mal uso) de cripto en malware y en protección de software.
5. Escribir el script que reproduzca el descifrado.

**Recursos:** documentación de referencia de algoritmos, CyberChef, scripts propios. Contenido original.

**Teoría mínima original**
- **Codificar ≠ cifrar ≠ hashear**: base64 no protege; un hash no se revierte (se ataca por diccionario); el cifrado simétrico necesita clave.
- **Constantes que delatan**: S-box AES `63 7c 77 7b f2 6b 6f c5`; RC4 con dos arrays de 256 y KSA/PRGA; CRC32 con tabla de 256 enteros; SHA-256 con `6a09e667`; MD5 con `67452301`.
- **Modos**: ECB (bloques repetidos visibles), CBC (IV), CTR/GCM (flujo + autenticación). Un IV fijo o una clave embebida son los fallos reales.
- **Cifrado de cadenas**: rutina única que descifra muchas cadenas; se localiza por la llamada repetida y se automatiza.
- **En malware**: ransomware con AES + RSA, configuraciones cifradas, C2 con TLS o con cripto casera.
- **En protección**: checksums, hashes de integridad, licencias firmadas. Todo se ataca en el punto de comparación, no en el algoritmo.

**Laboratorio guiado**
1. Identifica RC4 en un binario propio y extrae la clave del KSA.
2. Localiza una S-box AES y demuestra el modo con un par de bloques repetidos.
3. Binario propio con 20 cadenas cifradas por XOR con clave derivada; escribe el script de descifrado automático.
4. Rompe un esquema con IV fijo que hayas implementado (ECB/CBC mal usado) y explica el fallo de diseño.
5. Analiza una config cifrada de malware simulado propio: identifica algoritmo, clave y formato.
6. Tabla final: primitiva → constante/huella → herramienta → tiempo de identificación.

**Ejercicios**
1. ¿Cómo distingues base64 de cifrado en un dump?
2. ¿Por qué ECB filtra estructura?
3. ¿Dónde está el punto débil de una licencia firmada?
4. ¿Qué indica un IV constante?
5. Escribe un detector de cadenas cifradas por entropía local.

**Autoevaluación**
1. **¿Qué hace el KSA de RC4?** → Inicializa y permuta el estado con la clave.
2. **¿Por qué el hash no es cifrado?** → Es unidireccional por diseño.
3. **¿Qué revela un bloque repetido?** → ECB o ausencia de IV.
4. **¿Cómo se ataca una comparación de licencia?** → En el punto de comparación, no en la firma.
5. **¿Qué automatizas primero?** → El descifrado de cadenas: es repetitivo y de alto valor.

**Checklist de dominio**
- Puedo explicar: codificación/cifrado/hash, modos y fallos típicos.
- Puedo hacer: identificar RC4/AES/XOR por estructura y extraer claves.
- Puedo demostrar: script que descifra un binario propio completo.

**Criterio de avance:** identificar y descifrar tres esquemas distintos sin ayuda.

---

# Módulo 11.3 — Protocolos, netcode y canales encubiertos

**Nivel:** avanzado · **Duración:** 7 h · **Prerrequisitos:** 04 y 11.2.

**Objetivos**
1. Reconstruir el framing de un protocolo binario propio.
2. Leer protobuf y FlatBuffers sin esquema, y con él.
3. Separar compresión, cifrado y codificación en una captura.
4. Explicar la validación en servidor y por qué el cliente no es de fiar.
5. Detectar un canal encubierto simple por análisis de series temporales.

**Recursos:** protobuf (BSD-3), FlatBuffers (Apache-2.0), Wireshark, CyberChef; R16 covert channels (**sin licencia: solo enlace y resumen**).

**Teoría mínima original**
- **Framing**: magic, versión, longitud, tipo, payload, checksum. Sin framing no hay parser.
- **protobuf**: tags `(field_number << 3) | wire_type`; `protoc --decode_raw` revela estructura sin `.proto`.
- **FlatBuffers**: acceso por offset, sin parseo; el esquema manda y los bytes son menos legibles.
- **Compresión**: zlib/LZ4 dejan cabeceras reconocibles (`78 9c`, `04 22 4d 18`).
- **Netcode**: tick, snapshot, predicción, interpolación; el servidor debe validar posición, daño y economía. Todo lo que el cliente decide es manipulable.
- **Canales encubiertos**: campos no usados (IP ID, TTL), temporización, LSB en imágenes/audio. Se detectan por distribución anómala, no por firma.

**Laboratorio guiado**
1. Cliente/servidor propio en localhost que habla un framing binario; captura con Wireshark y reconstruye el formato.
2. Define el mismo mensaje en protobuf y en FlatBuffers; compara `--decode_raw`, tamaño y legibilidad.
3. Añade compresión y cifrado propios; identifica cada capa en la captura.
4. Implementa un canal encubierto por temporización entre dos procesos propios y detecta la anomalía con un script.
5. Esteganografía LSB en un PNG propio y medición del histograma.
6. Informe: gramática del protocolo (en texto), capas y detección.

**Ejercicios**
1. ¿Cómo reconoces un mensaje protobuf sin `.proto`?
2. ¿Por qué la compresión antes del cifrado y no al revés?
3. ¿Qué validaría un servidor de un shooter?
4. ¿Qué hace detectable un canal por TTL?
5. ¿Qué límite ético tiene este laboratorio?

**Autoevaluación**
1. **¿Qué es el wire type en protobuf?** → El tipo de codificación del campo (varint, 64-bit, length-delimited...).
2. **¿FlatBuffers necesita parseo?** → No; acceso directo por offset.
3. **¿Qué capa revela `78 9c`?** → zlib.
4. **¿Por qué el cliente no es de fiar?** → Está en manos del atacante; solo el servidor puede validar.
5. **¿Cómo se detecta un canal encubierto?** → Por desviación estadística del comportamiento normal.

**Checklist de dominio**
- Puedo explicar: framing, protobuf/FlatBuffers, capas y validación en servidor.
- Puedo hacer: reconstruir un protocolo propio desde la captura.
- Puedo demostrar: parser propio + detección de un canal encubierto.

**Criterio de avance:** protocolo propio documentado y parser que lo decodifique desde pcap.

---

# Módulo 12 — Avanzado: kernel en Windows y Linux

**Nivel:** avanzado · **Duración:** 28 h · **Prerrequisitos:** 10 y 11.1–11.3.

**Objetivos**
1. Configurar depuración de kernel con dos VMs y WinDbg.
2. Analizar un driver: `DriverEntry`, `IRP` dispatch, `IOCTL`, device objects.
3. Automatizar análisis con Ghidra headless, Unicorn y scripts propios.
4. Aplicar fundamentos de emulación y ejecución simbólica.
5. Producir un informe técnico de nivel profesional.

**Recursos:** OpenSecurityTraining2 (**licencia por curso: PENDIENTE DE VERIFICAR**), Microsoft Learn (WDK, kernel debugging), repositorio `microsoft/Windows-driver-samples` (**PENDIENTE DE VERIFICAR** licencia), Ghidra (Apache-2.0), Unicorn, angr.

**Cómo se combinan:** OST2 aporta profundidad de kernel; MS Learn la referencia operativa; los samples dan binarios legales para analizar; el resto es laboratorio original.

**Teoría mínima original**
- **Kernel debugging**: host con WinDbg + VM objetivo con `bcdedit /debug on`, `bcdedit /dbgsettings net hostip:... port:... key:...`. Alternativa: pipe con nombre o serie. `!analyze -v` para crashes, `lm` para módulos, `!drvobj <DriverName> 3` para ver dispatch, `!devobj`, `!irp`.
- **Anatomía de un driver WDM**: `DriverEntry` crea el device object (`IoCreateDevice`), el symbolic link (`IoCreateSymbolicLink`), y fija `MajorFunction[IRP_MJ_*]`. Los **IOCTL** llegan por `IRP_MJ_DEVICE_CONTROL` con `Parameters.DeviceIoControl.IoControlCode`.
- **Decodificar un IOCTL**: el código de control codifica device type, función, método de acceso y flags. `CTL_CODE(DeviceType, Function, Method, Access)`.
- **Riesgos**: IOCTL sin validación de buffer = escritura arbitraria en kernel. Es la vulnerabilidad clásica de drivers de anti-cheat y de malware.
- **Automatización**: Ghidra headless (`analyzeHeadless`) con scripts de post-análisis para extraer funciones, strings y llamadas; Unicorn para emular un fragmento y extraer una clave sin ejecutar el binario; angr para exploración simbólica básica (coste alto, úsese con criterio).
- **Rootkits y hypervisors**: un rootkit de kernel oculta procesos, archivos y claves de registro manipulando listas del kernel (`EPROCESS`/`PsActiveProcessHead`) o hooks. Un hypervisor (ring -1) puede ocultar aún más, y es la frontera tecnológica de los anti-cheats modernos. En este módulo se estudia **cómo se detectan** (`!chkimg`, comparación de listas, detección de hooks por integridad), no cómo se implementan.
- **El otro ring 0: LKM en Linux**. Un módulo (`init_module`/`cleanup_module` o `module_init`) registra `file_operations` y expone `ioctl` por `/dev`. Las herramientas son distintas: `ftrace`, `kprobes`, `bpftrace`, `dmesg`, y **QEMU con `-s -S` + `gdb`** para depurar el kernel. La lógica de análisis es la misma que en Windows: entrada, tabla de despacho, validación de buffers, superficie expuesta.
- **eBPF**: permite observabilidad (y ocultación) sin escribir un módulo; un rootkit eBPF es hoy más frecuente que un LKM malicioso. Se estudia cómo se detecta (mapas, programas cargados, `bpftool prog list`) y por qué Secure Boot + firma de módulos no lo detiene.
- **Firma y Secure Boot**: en Windows, WHQL/EV; en Linux, `module.sig_enforce` y MOK. Ninguna de las dos acredita calidad: solo origen.
- **Informe**: resumen ejecutivo, alcance, método, hallazgos con evidencia, limitaciones, recomendaciones, anexos. Formato y rúbrica en el capstone.

**Laboratorio guiado**
1. Configura las dos VMs: host con WinDbg (SDK), VM-B con `bcdedit` y red interna. Verifica con un `break` en `nt!DbgBreakPoint`.
2. Carga el driver sample `Echo` (o similar) compilado en modo test (firma desactivada en la VM de test) y localiza `DriverEntry` con `!drvobj`.
3. Pon breakpoint en el dispatch de `IRP_MJ_DEVICE_CONTROL` y envía un IOCTL desde un programa propio; inspecciona `!irp` y el buffer.
4. Desensambla el driver en Ghidra e identifica el switch de IOCTLs; documenta cada código con su `CTL_CODE`.
5. Busca validación de `SystemBuffer` y `Information`; documenta si falta y qué implica (sin explotarlo).
6. Automatización: script de Ghidra headless que liste los IOCTL handlers y sus constantes; ejecútalo en lote.
7. Emulación: extrae una función de descifrado y ejecútala en Unicorn con entradas controladas.
8. Escribe el informe del módulo (4–6 páginas) con la rúbrica de calidad.
9. **Linux**: compila un LKM `hola.ko` en una VM desechable, cárgalo con `insmod`, comprueba `dmesg` y descárgalo con `rmmod`. Después escribe un LKM con un `ioctl` deliberadamente vulnerable (copia sin comprobar longitud) y un programa de usuario que lo invoque.
10. Depura ese LKM con QEMU (`-s -S`) y `gdb`: breakpoint en el `ioctl`, inspección de argumentos y del buffer. Compara el flujo con el de WinDbg del paso 3.
11. Enumera con `bpftool prog list` los programas eBPF cargados en la VM y explica cuáles podrían ocultar información.

**Ejercicios**
1. Decodifica un `IoControlCode` en sus cuatro campos.
2. ¿Por qué `METHOD_NEITHER` es peligroso?
3. Escribe un script que detecte drivers sin `IRP_MJ_CREATE`.
4. ¿Qué ventaja tiene Unicorn frente a ejecutar el binario?
5. Enumera 3 límites de la ejecución simbólica.

**Autoevaluación**
1. ¿Qué estructura recibe los IOCTL? → `IRP` con `Parameters.DeviceIoControl`.
2. ¿Qué hace `IoCreateSymbolicLink`? → Expone el device al espacio de usuario con un nombre.
3. ¿Qué es un BSOD provocado por un driver? → Fallo no controlado en ring 0 que el SO no puede aislar.
4. ¿Qué permite `!drvobj <name> 3`? → Ver el objeto de driver y su tabla de dispatch.
5. ¿Por qué automatizar con headless? → Análisis por lotes y reproducibilidad en CI.

**Checklist de dominio**
- Puedo explicar: carga de un driver, flujo de IRP, IOCTL y riesgos.
- Puedo hacer: depurar kernel con dos VMs y analizar un driver en Ghidra.
- Puedo demostrar: script de automatización funcional y su salida.

**Criterio de avance:** informe de driver aprobado + script reproducible.

---

# Módulo 13 — Malware, patch diffing y arquitecturas alternativas

**Nivel:** avanzado · **Duración:** 34 h · **Prerrequisitos:** 10 y 11.1–11.3 (y, en la práctica, todo lo anterior: es un módulo de síntesis).

**Objetivos**
1. Ejecutar el pipeline completo de análisis de malware: triaje, estático, dinámico, IOCs, YARA y mapeo ATT&CK.
2. Analizar un binario MIPS y otro RISC-V con el mismo método que usaste en x86 y ARM.
3. Reconocer las diferencias de PowerPC y WebAssembly que rompen la intuición de x86.
4. Hacer patch diffing con BinDiff y Diaphora sobre un CVE público y reconstruir la causa raíz.
5. Documentar todo con el rigor de un informe de inteligencia técnica.

**Recursos**
- **R03** FLARE Learning Hub (Apache-2.0): método de análisis de malware.
- **OST2** (`ost2.fyi`, 32 cursos; licencia **por curso: PENDIENTE DE VERIFICAR**): arquitecturas y malware.
- **BinDiff** (`google/bindiff`, Apache-2.0, verificado): diffing de funciones.
- **Diaphora** (`joxeankoret/diaphora`, **AGPL-3.0**): diffing con IDA/Ghidra; se usa, no se copia código.
- **PMA Labs** (`mikesiko/PracticalMalwareAnalysis-Labs`): binarios de práctica; **sin licencia declarada → PENDIENTE DE VERIFICAR**, y el libro es de No Starch (copyright). Hasta confirmar: no redistribuir, solo usar en local si la licencia lo permite.
- **Mirai** (`jgamblin/Mirai-Source-Code`, GPL-3.0, archivado): **solo lectura estática** de código fuente y binarios compilados por terceros. Nunca se compila ni se ejecuta.
- **RISC-V asm manual** (`riscv-non-isa/riscv-asm-manual`, **CC BY 4.0**): ABI y pseudoinstrucciones.
- **wabt** (`WebAssembly/wabt`, Apache-2.0): `wasm2wat`, `wasm-objdump`.

**Cómo se combinan:** R03 y OST2 dan método; BinDiff/Diaphora son las herramientas del patch diffing; los manuales de ISA se consultan para encoding y ABI; PMA y Mirai son el material de práctica, con las restricciones marcadas. La teoría, el pipeline, las plantillas de informe y todos los laboratorios son originales. No se traduce ningún recurso.

## Teoría mínima original

### 12.1 Pipeline de análisis de malware

1. **Cuarentena**: hash SHA-256, tamaño, tipo (`file`, Detect It Easy), firma digital (¿está firmado? ¿revocado?), timestamp de compilación (a menudo falsificado).
2. **Triaje estático**: strings relevantes (URLs, claves de registro, rutas), imports (`CreateRemoteThread`, `WriteProcessMemory`, `CryptEncrypt`, `InternetOpen`), entropía por sección, recursos embebidos, secciones anómalas (RWX, nombre raro), TLS callbacks.
3. **Clasificación funcional**: loader/dropper, downloader, RAT, stealer, ransomware, botnet, rootkit, wiper, minero. Muchas muestras son **compuestas**: un loader que descarga un stealer.
4. **Análisis dinámico en sandbox**: proceso, árbol de procesos, archivos, registro, red (DNS, HTTP, TLS SNI), inyección en otros procesos. En Windows: Procmon, Process Explorer, API Monitor, Wireshark. En Linux: `strace`, `inotify`, `tcpdump`.
5. **Extracción de IOCs**: hashes, dominios, IPs, rutas, claves de registro, mutex, User-Agent. Un IOC caduca; un **comportamiento** no.
6. **Mapeo ATT&CK**: persistencia (T1547), ejecución (T1059), defensa evadida (T1027 ofuscación, T1497 anti-VM), exfiltración (T1041).
7. **Detección**: regla YARA (estructural, no solo cadenas), regla Sigma para logs, y propuesta de mitigación.

**Regla de oro del analista:** el malware se analiza **en la VM, con red aislada, sin carpetas compartidas, sin portapapeles, con snapshot, y con el hash anotado antes de tocar nada**. Y la muestra no se redistribuye: se cita el hash de procedencia.

- **Windows vs Linux en la práctica**: la persistencia cambia de forma, no de concepto. En Windows: clave `Run`, servicios, tareas programadas, `AppData`. En Linux: unidades systemd, `cron`, `LD_PRELOAD`, `.bashrc`, `memfd_create`. La pregunta de detección es la misma en ambos: qué se ejecuta, con qué permisos, desde dónde y con qué firma.
- **Malware ELF**: botnets IoT (Mirai y derivados), mineros, webshells y, más recientemente, implantes basados en eBPF. Se analiza con `readelf`, `strace`, `ltrace` y reglas YARA con `uint32(0) == 0x464c457f` (`\x7fELF`).

**Aviso legal**: la posesión y el análisis de malware con fines de investigación y defensa no son delito en sí en la mayoría de jurisdicciones, pero la **difusión** de muestras y el uso de las capacidades sí pueden serlo. **Verificar la normativa aplicable** antes de descargar cualquier muestra real. En este curso no se descargan muestras de la wild: se usan binarios propios, EICAR y material académico con licencia.

### 12.2 Patch diffing

- **Qué es**: comparar el binario vulnerable con el parcheado para localizar exactamente qué cambió y por qué. Es la técnica que convierte un boletín en un análisis de causa raíz.
- **De dónde salen los binarios**: paquetes públicos de distribuciones (antes/después), Microsoft Update Catalog, releases de proyectos open source. Todo legal y verificable por hash.
- **Workflow**:
  1. Identificar versiones y **confirmar el hash** de ambos binarios.
  2. Cargar en BinDiff (o Diaphora) y ajustar el matching: firmas de función, grafo de llamadas, strings, constantes.
  3. Filtrar funciones **no emparejadas** y funciones con **similitud baja**: ahí suele estar el parche.
  4. Reconstruir la función en Ghidra/IDA, comparar lado a lado.
  5. Identificar la validación añadida (comprobación de longitud, de índice, de tipo) y describir la causa raíz.
  6. Escribir el informe: versión afectada, función, condición, impacto, mitigación. **Sin exploit.**
- **Limitaciones**: recompilación con distinto compilador rompe el matching; el inlining mueve código; LTO renombra; los parches de seguridad a veces van acompañados de refactors que enmascaran el cambio real.
- **Por qué importa en la industria**: es la base del análisis de 1-day, del threat intelligence y de la evaluación de parches en anti-cheat y EDR.

### 12.3 Arquitecturas alternativas

| ISA | Registros | ABI | Detalle que rompe esquemas | Dónde se ve |
|---|---|---|---|---|
| **MIPS32** | `$t0–$t9`, `$a0–$a3`, `$s0–$s7`, `$ra`, `$sp` | args en `$a0–$a3`, retorno en `$v0` | **Delay slots**: la instrucción tras un salto se ejecuta igual | IoT, routers, botnets (Mirai) |
| **RISC-V (RV64)** | `x0–x31` (`a0–a7`, `s0–s11`, `ra`, `sp`) | args en `a0–a7`, retorno en `a0` | **No hay registro de flags**: las comparaciones son instrucciones (`slt`, `beq`) | Embebido, firmware nuevo, académico |
| **PowerPC** | `r0–r31`, `LR`, `CTR`, `CR` | args en `r3–r10` | `LR` guarda el retorno; el `CTR` se usa para bucles | Consolas, automoción, aeroespacial |
| **WebAssembly** | pila, no registros | — | Máquina de pila, memoria lineal, tipos estáticos | Juegos web, plugins, droppers |

- **MIPS y los delay slots**: tras `jal funcion` la siguiente instrucción **se ejecuta antes** del salto. Un decompilador mal calibrado descoloca toda la función. Es el error clásico al analizar Mirai.
- **RISC-V sin flags**: no existe `cmp`/`jne`; hay `beq/bne/blt/bge` y `slt`. Quien viene de x86 busca ZF y no lo encuentra.
- **PowerPC en consolas**: `stwu r1,-N(r1)` es el prólogo, `blr` el retorno. Menos común en juegos modernos, pero aparece en títulos legacy y en middleware.
- **WebAssembly**: se compila desde C/C++/Rust; el binario `.wasm` es un módulo con secciones (type, import, function, code, data). `wasm2wat` lo devuelve a texto legible; el "ensamblador" es una pila. Relevante en juegos web y en droppers que ejecutan lógica en el navegador.
- **Herramientas multi-ISA**: Ghidra cubre todas; r2 también; `qemu-user` ejecuta MIPS/RISC-V/PowerPC en x86; `binwalk` extrae firmware.

## Laboratorio guiado (escalonado, todo legal)

1. **EICAR + YARA**: crea la cadena de prueba EICAR (no es malware, es un test), escribe una regla YARA que la detecte y valida con `yara regla.yar archivo`.
2. **Malware simulado propio**: escribe `sim.exe` que crea una clave `Run`, se copia a `%APPDATA%`, escribe un archivo cifrado con XOR y hace una petición HTTP a `127.0.0.1:8080`. Analízalo estático y dinámico (Procmon, Wireshark), extrae IOCs, escribe la regla YARA y mapea 4 técnicas ATT&CK.
3. **Malware ELF simulado propio**: el equivalente Linux de `sim.exe`: binario que se instala como unidad systemd de usuario, escribe una copia en `~/.local/share`, cifra un archivo con XOR y abre un socket a `127.0.0.1`. Analízalo con `readelf`, `strace` y `ltrace`, extrae IOCs y escribe una regla YARA para ELF.
4. **Muestras académicas (condicional)**: si se confirma la licencia de PMA Labs, analiza `Lab01-01.exe` **solo estático** y documenta. Si no se confirma: se sustituye por una muestra de un curso OST2 con licencia verificada, o se omite sin penalización (los laboratorios 2 y 3 ya cubren el pipeline en PE y ELF).
5. **MIPS**: descarga una imagen de **OpenWrt** (GPL, legal), extrae con `binwalk -e` y localiza un binario MIPS. Desensámblalo con `objdump -d` (binutils-mips) y `qemu-mips`. Identifica el prólogo, la ABI y **un delay slot**.
6. **Mirai, solo lectura**: abre en Ghidra una función del protocolo de ataque del código fuente (no compilado por ti) y explica en 10 líneas cómo se construye el paquete. **No se compila, no se ejecuta, no se despliega.**
7. **RISC-V**: `riscv64-linux-gnu-gcc -O0 -S` del mismo `f.c`, ejecución con `qemu-riscv64`, y localiza una comparación (`beq`) donde en x86 habría `cmp/je`.
8. **WASM**: compila una función de validación a wasm32 (`clang --target=wasm32` o `emcc`), conviértela con `wasm2wat` y localiza el `if` en la pila.
9. **Patch diffing real**: elige un CVE público con parche en un proyecto open source (por ejemplo, una corrección de desbordamiento en una librería C). Descarga la versión anterior y la parcheada, compílalas tú, y diffea con Diaphora. Localiza la función corregida, describe la comprobación añadida y redacta la causa raíz **sin escribir exploit**.
10. **Informe (5–7 páginas)** con: pipeline, IOCs, regla YARA, mapeo ATT&CK, análisis del CVE y limitaciones.

## Ejercicios

1. Escribe una regla YARA que detecte tu `sim.exe` por estructura y otra que detecte una variante con las cadenas cambiadas. ¿Cuál es más robusta y por qué?
2. Clasifica cinco comportamientos de tu muestra simulada en técnicas ATT&CK con su ID.
3. Encuentra un delay slot en un binario MIPS y explica qué ejecuta realmente la CPU.
4. ¿Por qué un cambio de compilador arruina el matching de BinDiff? Propón dos mitigaciones.
5. Analiza la diferencia entre IOC y TTP con un ejemplo de tu informe.

## Autoevaluación

1. **¿Cuál es el primer dato que se registra de una muestra?** → Su hash SHA-256, antes de ejecutarla o abrirla.
2. **¿Qué diferencia hay entre un loader y un dropper?** → El dropper escribe/extrae el payload en disco; el loader lo carga en memoria (a menudo sin tocar disco).
3. **¿Por qué el patch diffing no es "buscar el CVE en Google"?** → Porque el objetivo es localizar el cambio exacto en el binario y entender la condición que faltaba, no repetir un PoC.
4. **¿Qué hace especial a MIPS frente a x86 al leer un salto?** → Los delay slots: la instrucción siguiente se ejecuta antes de que el salto tome efecto.
5. **¿Por qué WebAssembly no tiene registros?** → Es una máquina de pila por diseño, para ser verificable y portable.

## Checklist de dominio

- Puedo explicar: el pipeline de malware, la diferencia IOC/TTP y el workflow de patch diffing.
- Puedo hacer: triaje + dinámico de una muestra propia, regla YARA funcional y un diff de dos versiones.
- Puedo demostrar: análisis MIPS/RISC-V/WASM con la misma metodología que x86, y un informe con causa raíz de un CVE.

**Criterio de avance:** informe aprobado (≥80/100 con la rúbrica del capstone) + una regla YARA que detecte la muestra y no dispare con software legítimo del sistema.

---

# Taller T0 — Explotación de binarios propios (obligatorio)

**Nivel:** avanzado · **Duración:** 16 h · **Prerrequisitos:** 07 (reversing guiado).

**Por qué es obligatorio:** no se entiende un parche, un crash o una mitigación sin haber explotado algo propio una vez. Un analista que nunca construyó un exploit lee el parche como si fuera magia; uno que lo construyó reconoce al instante la comprobación que faltaba. Lo mismo vale para los cheats: sin haber manipulado memoria propia no se diseña una detección creíble.

**Reglas de este taller (no negociables)**
- Se explotan **binarios escritos por ti** o retos públicos de CTF/ROP Emporium. Nunca software de terceros.
- Todo en VM con snapshot y red aislada.
- El entregable incluye siempre **el exploit y su defensa**: el parche que lo mata.
- No se publica ni se comparte un exploit que funcione contra un producto real. En el repositorio del curso se guardan metodología, capturas y el binario propio, no armas.

**Objetivos**
1. Provocar y analizar un desbordamiento de pila, calculando el offset exacto.
2. Controlar el flujo con `ret2win`, `ret2libc` y ROP.
3. Entender NX, canary, PIE, ASLR y RELRO desde dentro, no de memoria.
4. Escribir un exploit con fuga de información (leak) y calcular la base en runtime.
5. Cerrar el ciclo: parchear el fuente y demostrar que el exploit muere.

**Teoría mínima original**
- **Corrupción de memoria**: escribir más allá del buffer sobrescribe el `saved rbp` y el `saved rip`. Al retornar, la CPU salta a donde tú digas.
- **Offset**: se calcula con un patrón cíclico (`pattern_create`/`pattern_offset` de `pwntools` o `msf-pattern_*`), nunca a ojo.
- **ret2win**: si existe una función `win()` en el binario, basta con poner su dirección en el `saved rip`. Requiere `-no-pie`.
- **NX**: la pila no es ejecutable; ya no sirve meter shellcode. Se salta a código existente: `ret2libc` (`system("/bin/sh")`) o **ROP** (gadgets `pop rdi; ret`).
- **Canary**: valor aleatorio antes del `saved rbp`; si cambia, `__stack_chk_fail`. Se vence con un **leak** (format string o lectura previa) o no se vence.
- **PIE + ASLR**: las direcciones cambian; el exploit necesita filtrar una dirección y calcular la base del módulo.
- **RELRO**: con `full RELRO`, la GOT es de solo lectura; reescribirla ya no es opción y hay que ir a ROP o a otra primitiva.
- **Heap (concepto)**: UAF y desbordamientos de heap son la otra mitad del mundo real; aquí solo se demuestra un UAF mínimo y su detección con ASAN.
- **Del exploit al parche**: la defensa es una comprobación de longitud, un tipo correcto o un canary. El taller termina siempre ahí.

**Laboratorio guiado (5 escalones)**
1. `vuln.c` con `strcpy` a un buffer de 64 bytes, compilado con `-fno-stack-protector -z execstack -no-pie`. Crash controlado, patrón, offset exacto, `ret2win` con `win()`.
2. Reactiva NX (`-z noexecstack`): mismo binario, ahora ROP con `pop rdi; ret` y `system`.
3. Reactiva canary (`-fstack-protector-all`): mide el fallo y consigue el leak por `printf(buf)` mal usado.
4. Reactiva PIE + ASLR: filtra una dirección, calcula la base y repite el ataque.
5. **Cierre**: parchea `vuln.c` (longitud + `snprintf`), recompila con todas las mitigaciones y demuestra que el exploit ya no funciona. Documenta el diff.
6. Extra: escribe el mismo ataque en `pwntools`, con log de cada paso, y compáralo con el análisis estático del binario en Ghidra.
7. Extra 2: lectura de un CVE público y mapeo de la primitiva (qué se corrompe, qué se controla) sin escribir exploit contra el producto.

**Variante Windows (obligatoria si trabajas en PC)**: repite los escalones 1–3 con MSVC y WinDbg. Diferencias que tienes que documentar: `/GS` (canary) y `/DYNAMICBASE` activos por defecto, shadow space en las llamadas, SEH en lugar de unwind tables, y el uso de `!analyze -v`, `kp`, `dt` y breakpoints de acceso (`ba`). Para reproducir el punto de partida, compila con `/GS-` y `/DYNAMICBASE:NO`. El exploit cambia de forma; la primitiva es la misma.

**Ejercicios**
1. Calcula el offset sin `pattern_offset`, a mano, mirando el frame.
2. ¿Por qué `ret2libc` necesita a veces un gadget de alineación (`ret`)?
3. ¿Qué cambia `full RELRO` en tu estrategia?
4. Encuentra un UAF en 20 líneas de C propio y detecta con ASAN.
5. Escribe la defensa mínima para cada uno de los 5 escalones.

**Autoevaluación**
1. **¿Qué sobrescribe un desbordamiento de pila?** → Datos locales, `saved rbp` y `saved rip`.
2. **¿Qué impide NX?** → Ejecutar código desde la pila o el heap.
3. **¿Cómo se vence un canary?** → Filtrando su valor; si no hay leak, no hay bypass.
4. **¿Qué es un gadget ROP?** → Secuencia corta de instrucciones terminada en `ret`.
5. **¿Por qué el taller exige el parche?** → Porque el objetivo es entender la defensa, no solo el ataque.

**Checklist de dominio**
- Puedo explicar: layout del frame, mitigaciones y primitivas básicas.
- Puedo hacer: exploit propio en 3 de los 5 escalones, con `pwntools`.
- Puedo demostrar: parche que anula el exploit y el diff correspondiente.

**Criterio de avance:** 4 de 5 escalones resueltos + writeup con defensa. El escalón 5 (parche) es obligatorio aunque fallen otros.

---

# Capstone — Análisis completo de un binario

**Objetivo:** demostrar, con un artefacto verificable, que puedes hacer el trabajo de un Senior RE: tomar un binario desconocido, caracterizarlo, reconstruir su lógica, verificarla y documentarla con rigor.

**Alcance permitido (elige uno)**
- Un crackme de crackmes.one de dificultad 3 o superior.
- Un reto de picoCTF / pwn.college de categoría reversing.
- Un binario propio compilado con ofuscación y empaquetado.
- Un **informe de malware** sobre una muestra de laboratorio autorizada (PMA/OST2), con IOCs, regla YARA y mapeo ATT&CK.
- Un **patch diffing** de un CVE público en un proyecto open source, con reconstrucción de la causa raíz y sin exploit.

**Restricciones**
- Prohibido el software comercial, los anti-cheats en producción y cualquier sistema de terceros.
- El binario será **PE (Windows) o ELF (Linux)**; si es de terceros, se cita la fuente, el hash y su licencia.
- Todo el análisis en VM con red aislada y snapshot previo.
- Si el binario es de terceros, se cita la fuente y su licencia.

**Entregables (8–12 páginas + anexos)**
1. **Ficha de triaje**: hash SHA-256, tamaño, arquitectura, compilador probable, entropía, secciones, imports.
2. **Mapa estático**: funciones identificadas, grafo de llamadas, cadenas relevantes, hipótesis.
3. **Análisis dinámico**: breakpoints, trazas, capturas de x64dbg/Ghidra, discrepancias con lo estático.
4. **Reconstrucción**: pseudocódigo C del núcleo lógico + diagrama de flujo en texto.
5. **Solución o hallazgo**, según la vía elegida: (a) clave + keygen en Python con validación sobre 10 entradas; (b) informe de malware con IOCs, regla YARA validada y mapeo ATT&CK; (c) patch diffing con la función corregida identificada, la comprobación añadida explicada y la causa raíz descrita sin exploit.
6. **Automatización**: un script (Ghidra headless, Unicorn o Python) que reproduzca parte del análisis.
7. **Limitaciones y trabajo futuro**.
8. **Declaración ética y de licencias**.
9. **Anexos**: logs, hashes, comandos exactos.

**Rúbrica (100 puntos)**
- Triaje completo y correcto — 15
- Metodología y evidencia — 20
- Reconstrucción lógica / causa raíz correcta — 25
- Artefacto funcional: keygen validado, YARA sin falsos positivos, o diff verificado — 20
- Automatización reproducible — 10
- Documentación y claridad — 10

**Criterio de aprobación:** ≥80 puntos y reproducción por un tercero siguiendo solo el informe.

---

# Verificación de las reglas de secuencia

| Regla | Dónde se cumple |
|---|---|
| Ninguna herramienta avanzada antes del ensamblador | Ghidra/debuggers aparecen en 06; antes solo `objdump`, `readelf`, `gdb` básico |
| Cada arquitectura empieza por lo básico | 02 y 03 son registros/instrucciones/ABI antes de cualquier GUI |
| Herramientas sobre binarios simples | 06 usa binarios propios de <100 líneas |
| Anti-cheat tras reversing guiado | 09 exige 07 completo |
| Kernel/ofuscación/capstone al final | 10–13, taller y capstone |
| Laboratorios legales | VMs, snapshots, binarios propios, crackmes, CTF, AssaultCube offline, firmware OpenWrt, muestras académicas |
| Malware tras reversing guiado | triaje en 07, packers en 10, pipeline completo en 12 |
| Patch diffing al final | 12, tras dominar BinDiff/Diaphora y lectura de ensamblador |
| Arquitecturas nuevas con el mismo orden | 13: registros → ABI → instrucciones → herramienta |
| Android tras ARM y lenguajes | 08 requiere 03, 05 y 06 |
| Explotación antes del capstone | T0 obligatorio, después de 07 |

# Evaluación global del curso

- **Evaluación continua**: checklist de cada módulo + laboratorio aprobado.
- **Evaluación de retención**: al final de cada 3 módulos, un reto cronometrado de 90 minutos sin apuntes.
- **Evaluación final**: capstone con rúbrica + defensa oral de 15 minutos grabada.
- **Portafolio**: 3 writeups (07), 1 informe de app Android (08), 1 informe de juego (09), 1 evaluación de AC (10), 1 desempaquetado (11), 1 informe de driver (12), 1 informe de malware + 1 patch diffing (13), el exploit propio del T0 (con su writeup) y el capstone. Ese conjunto es exactamente lo que se enseña en una entrevista senior.
