# 11.1 — Ofuscación y packers

**Nivel:** avanzado · **Duración:** 9 h · **Prerrequisitos:** 07 y 10

Un binario empaquetado no es un binario imposible: es un binario con una capa delante. La diferencia entre rendirse y resolverlo está en saber qué capa es, dónde termina y qué deja detrás.

## Páginas del módulo

- [01 · Taxonomía y huellas](01-taxonomia-y-huellas.md) — **disponible**: cadenas, entropía y secciones.
- [02 · Un packer casero](02-packer-casero.md) — **disponible**: `memfd`, `fexecve` y verificación.
- [03 · Desempaquetar](03-desempaquetar.md) — **disponible**: volcado de `memfd` y verificación.
- [04 · Ofuscación de código](04-ofuscacion-de-codigo.md) — **disponible**: flattening, predicados y basura.
- [05 · Ejercicios](05-ejercicios.md) — **disponible**: cinco cuentas sobre el empaquetado.

## Objetivos

1. Distinguir empaquetado, ofuscación y cifrado por sus huellas.
2. Desempaquetar un binario propio con UPX y reconstruir la IAT.
3. Reconocer flattening, predicados opacos y código basura.
4. Entender los protectores con VM y por qué no se desvirtualizan a mano.
5. Documentar anti-debug y anti-VM como características del binario.

## 1. Taxonomía

| Tipo | Qué hace | Ejemplo |
|---|---|---|
| **Compresor** | comprime y añade stub | UPX, MPRESS |
| **Protector** | cifra + anti-debug + integridad | Themida, VMProtect |
| **Crypter** | cifra para evadir AV, stub polimórfico | malware |
| **Dropper** | escribe/ejecuta un payload | malware |
| **Ofuscador de código** | reescribe sin cambiar semántica | OLLVM, Tigress |

La diferencia práctica: un compresor se deshace; un protector se **rodea**; un crypter se analiza por comportamiento.

## 2. UPX por dentro

```bash
upx -9 binario
readelf -S binario | head -20
```

Aparecen `UPX0` (destino, sin datos en disco) y `UPX1` (stub comprimido). El entrypoint cae en `UPX1`; la IAT queda reducida a `LoadLibraryA` y `GetProcAddress`.

Flujo del stub:

```
push registros → descomprimir UPX0 → reconstruir IAT → saltar al OEP
```

## 3. Encontrar el OEP

Tres técnicas, de menos a más fina:

1. **Breakpoint en `VirtualProtect`**: el stub marca `.text` como ejecutable justo antes de saltar.
2. **Salto final**: seguir el flujo hasta el `jmp` que sale de `UPX1` hacia `UPX0`.
3. **ESP trick**: breakpoint de hardware en `rsp`; al retornar el stub, cae en el OEP.

Comprobación de que el OEP es correcto: prólogo coherente, código real en `.text`, imports con sentido.

## 4. Reconstruir la IAT

1. Volcar el proceso con Scylla (o `dump` de x64dbg) cuando ya está en el OEP.
2. Scylla → *IAT Autosearch* → *Get Imports*.
3. Revisar entradas inválidas (`?`), corregirlas a mano si hace falta.
4. *Fix Dump* sobre el volcado.
5. Ejecutar el binario reconstruido: si arranca, la IAT está bien.

Errores típicos: volcar antes del OEP (código aún comprimido), no arreglar la sección, o dejar el entrypoint apuntando al stub.

## 5. Ofuscación de flujo

### Flattening

```c
// original
a(); b(); c();

// flattening
int estado = 0;
while (1) {
  switch (estado) {
    case 0: a(); estado = 1; break;
    case 1: b(); estado = 2; break;
    case 2: c(); estado = 3; break;
    case 3: return;
  }
}
```

El grafo pasa de cadena a estrella. Antídoto: identificar el dispatcher, reconstruir la variable de estado y volver a ordenar los bloques.

### Predicados opacos

- `(x*x + x) % 2 == 0` siempre cierto.
- `(x | 1) != 0` siempre cierto.
- `x*(x+1)*(x+2) % 6 == 0` siempre cierto.

Se rompen evaluando con un valor concreto en el depurador y observando qué rama se toma siempre.

### Código basura

Bloques inalcanzables, llamadas a funciones vacías, saltos redundantes. Antídoto: ejecución y comparación con el estático; lo que nunca se ejecuta, se ignora.

## 6. Protectores con VM

Themida/VMProtect traducen el código a un bytecode propio con una VM embebida. Desvirtualizar a mano es un proyecto de semanas. Estrategia rentable:

- **comportamiento**: APIs, archivos, red;
- **huellas**: versión, secciones, cadenas del protector;
- **transiciones**: puntos donde el bytecode llama a código nativo (ahí se pone el breakpoint).

## 7. Anti-debug y anti-VM

| Técnica | Señal |
|---|---|
| `IsDebuggerPresent` | PEB→BeingDebugged |
| `NtQueryInformationProcess` | `ProcessDebugPort`, `DebugFlags` |
| `ptrace(PTRACE_TRACEME)` | fallo si ya está trazado |
| `rdtsc` | saltos de tiempo |
| Artefactos VM | `VBoxGuest`, `vmware`, MAC de VM |

Se documentan; no se derrotan en este curso.

## 8. Entropía y detección

- Entropía por sección: >7,2 bits/byte sugiere compresión o cifrado.
- Secciones con nombre raro o tamaño desproporcionado.
- Imports mínimos (solo `LoadLibrary`/`GetProcAddress`).
- `strings` con muy poco texto legible.

Ninguna señal basta sola; juntas describen un empaquetado con alta probabilidad.

## Laboratorio guiado

1. Empaqueta tu binario con `upx -9`; compara secciones, entropía y tamaño.
2. Localiza `UPX0`/`UPX1` y explica qué contiene cada una.
3. Desempaqueta a mano: breakpoint en `VirtualProtect`, OEP, dump con Scylla, rebuild, verificación.
4. Repite con el **ESP trick** y compara cuál es más rápido.
5. `upx -d` sobre el mismo binario: compara el resultado con tu volcado manual (diff de secciones).
6. Escribe un binario con flattening simple y otro con 20 cadenas cifradas; reconstruye la lógica.
7. Añade un predicado opaco y demuestra con gdb qué rama se toma siempre.
8. Tabla final: técnica → huella → herramienta → coste de análisis.

## Ejercicios

1. ¿Por qué UPX es detectable con entropía y `strings`?
2. ¿Qué cambia si el packer usa TLS callbacks?
3. Diseña un predicado opaco y su antídoto.
4. ¿Cuándo merece la pena desvirtualizar y cuándo no?
5. ¿Qué aporta el OEP al informe?
6. ¿Por qué `upx -d` puede fallar en un binario empaquetado con UPX?

### Soluciones

1. El código comprimido eleva la entropía y oculta las cadenas originales.
2. El stub se ejecuta antes de `main`; el breakpoint debe ir en el callback.
3. `(x*x + x) % 2 == 0`; antídoto: evaluar con un valor concreto.
4. Solo si el objetivo está dentro de la VM y no hay otra vía.
5. Prueba de que el volcado es el binario real, no el stub.
6. Porque el stub fue modificado (protección o cabecera alterada).

## Autoevaluación

1. **¿Qué es el stub?** → Código que descomprime y salta al original.
2. **¿Qué es flattening?** → Convertir el flujo en máquina de estados con dispatcher.
3. **¿Por qué la VM de un protector es cara?** → Hay que interpretar su ISA.
4. **¿Qué revela la entropía?** → Compresión o cifrado.
5. **¿Qué se documenta de un anti-debug?** → Presencia, técnica y efecto.
6. **¿Qué valida un volcado correcto?** → Que ejecuta y conserva imports coherentes.

## Checklist de dominio

- **Puedo explicar**: packer vs ofuscador, OEP, IAT, protectores con VM.
- **Puedo hacer**: desempaquetado manual reproducible.
- **Puedo demostrar**: tabla técnica/huella/herramienta y un binario propio reconstruido.

**Criterio de avance:** desempaquetado manual desde cero + tabla de huellas.

## Tiempo estimado

| Tarea | Horas |
|---|---|
| Taxonomía y UPX | 2 |
| OEP e IAT | 4 |
| Flattening y predicados | 2 |
| Tabla e informe | 1 |

## Fuentes

- UPX (GPL), Scylla, Detect It Easy, Ghidra (Apache-2.0).
- Literatura primaria de ofuscación (Collberg & Thomborson): **PENDIENTE DE VERIFICAR**.
- Contenido original bajo CC BY-NC-SA 4.0.
