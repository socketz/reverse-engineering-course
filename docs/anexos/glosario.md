# Glosario inglés → castellano

Criterio: **se traduce siempre que exista término castellano asentado**; si el uso profesional en castellano mantiene el inglés, se conserva y se explica la primera vez. Nunca se inventan traducciones raras: «heap» no es «montículo» en la práctica.

## Registros, memoria y ejecución

| Inglés | Castellano | Uso recomendado |
|---|---|---|
| register | registro | traducir |
| stack | pila | traducir (stack) la primera vez |
| heap | heap / memoria dinámica | mantener «heap» |
| stack frame | marco de pila | traducir |
| return address | dirección de retorno | traducir |
| calling convention | convención de llamada | traducir |
| instruction | instrucción | traducir |
| opcode | código de operación (opcode) | mixto |
| operand | operando | traducir |
| endianness | orden de bytes (endianness) | mixto |
| padding | relleno (padding) | mixto |
| alignment | alineación | traducir |
| page table | tabla de páginas | traducir |
| page fault | fallo de página | traducir |
| virtual memory | memoria virtual | traducir |
| context switch | cambio de contexto | traducir |

## Formatos y análisis

| Inglés | Castellano | Uso recomendado |
|---|---|---|
| binary | binario | traducir |
| disassembler | desensamblador | traducir |
| decompiler | descompilador | traducir |
| bytecode | bytecode | mantener |
| entry point | punto de entrada | traducir |
| section | sección | traducir |
| import table | tabla de importaciones | traducir |
| relocation | reubicación | traducir |
| symbol | símbolo | traducir |
| cross-reference | referencia cruzada | traducir |
| call graph | grafo de llamadas | traducir |
| breakpoint | punto de interrupción | traducir (breakpoint) |
| trace | traza | traducir |
| memory dump | volcado de memoria | traducir |
| checksum | suma de comprobación | traducir |
| entropy | entropía | traducir |
| string | cadena | traducir |

## Vulnerabilidades y explotación

| Inglés | Castellano | Uso recomendado |
|---|---|---|
| vulnerability | vulnerabilidad | traducir |
| exploit | exploit | mantener |
| payload | carga útil (payload) | mixto |
| shellcode | shellcode | mantener |
| gadget | gadget | mantener |
| buffer overflow | desbordamiento de búfer | traducir |
| use-after-free (UAF) | uso después de liberar (UAF) | mixto |
| canary | canario (canary) | mixto |
| mitigation | mitigación | traducir |
| attack surface | superficie de ataque | traducir |
| threat model | modelo de amenaza | traducir |
| patch | parche | traducir |
| patch diffing | diffing de parches | mixto |
| fuzzing | fuzzing | mantener |
| crash | fallo (crash) | mixto |
| triage | triaje | traducir |

## Sistemas operativos y kernel

| Inglés | Castellano | Uso recomendado |
|---|---|---|
| kernel | núcleo (kernel) | mixto |
| user mode / kernel mode | modo usuario / modo núcleo | traducir |
| syscall | llamada al sistema (syscall) | mixto |
| driver | controlador (driver) | mixto |
| handle | handle (identificador) | mantener |
| thread | hilo | traducir |
| process | proceso | traducir |
| scheduler | planificador | traducir |
| mutex | mutex | mantener |
| semaphore | semáforo | traducir |
| race condition | condición de carrera | traducir |
| namespace | espacio de nombres (namespace) | mixto |
| cgroup | cgroup | mantener |
| rootkit | rootkit | mantener |

## Malware y defensa

| Inglés | Castellano | Uso recomendado |
|---|---|---|
| malware | malware | mantener |
| implant | implante | traducir |
| beacon | beacon | mantener |
| dropper | dropper (liberador) | mixto |
| loader | cargador (loader) | mixto |
| persistence | persistencia | traducir |
| C2 (command and control) | C2 (mando y control) | mixto |
| IOC | IOC (indicador de compromiso) | mixto |
| TTP | TTP | mantener |
| sandbox | entorno aislado (sandbox) | mixto |
| telemetry | telemetría | traducir |
| detection | detección | traducir |
| false positive | falso positivo | traducir |
| disclosure | divulgación | traducir |

## Juegos y protección

| Inglés | Castellano | Uso recomendado |
|---|---|---|
| game loop | bucle de juego | traducir |
| tick | tick (ciclo) | mantener |
| netcode | netcode | mantener |
| replay | repetición (replay) | mixto |
| savegame | partida guardada | traducir |
| cheat | trampa (cheat) | mixto |
| aimbot | aimbot | mantener |
| speedhack | speedhack | mantener |
| anti-cheat | anti-cheat | mantener |
| integrity check | comprobación de integridad | traducir |
| asset bundle | AssetBundle | mantener |

## Hardware y firmware

| Inglés | Castellano | Uso recomendado |
|---|---|---|
| firmware | firmware | mantener |
| bootloader | gestor de arranque (bootloader) | mixto |
| Secure Boot | arranque seguro (Secure Boot) | mixto |
| TEE | TEE (entorno de ejecución de confianza) | mixto |
| side channel | canal lateral | traducir |
| fault injection | inyección de fallos | traducir |
| logic analyzer | analizador lógico | traducir |
| probe | sonda | traducir |
| soldering | soldadura | traducir |

## Falsos amigos que arruinan una traducción

| Inglés | NO es | Es |
|---|---|---|
| actually | actualmente | en realidad |
| eventually | eventualmente | finalmente, con el tiempo |
| library | librería (tienda) | biblioteca |
| realize | realizar | darse cuenta |
| sensible | sensible (que siente) | sensato, razonable |
| assist | asistir (a un evento) | ayudar |
| support | soportar (aguantar) | admitir / dar soporte |
| argument | argumento (discusión) | argumento (de función) / parámetro |
| control | control (vigilancia) | control / mando |
| instruction | instrucción (orden) | instrucción (de máquina) |
| application | aplicación | aplicación / solicitud |
| figure | figura | figura / cifra |

## Reglas de estilo

1. Primera aparición de un término técnico: **castellano (inglés)**.
2. A partir de ahí, solo castellano, salvo los términos de la columna «mantener».
3. Los nombres de herramientas, funciones, APIs y comandos **no se traducen nunca**.
4. Los mensajes de error se citan **en el idioma original**, con traducción entre corchetes si aporta.
5. Nada de anglicismos innecesarios cuando existe la palabra: «fichero» o «archivo» (elegir uno y mantenerlo; este curso usa **archivo**).
