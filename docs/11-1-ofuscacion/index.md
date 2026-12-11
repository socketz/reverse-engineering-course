# 11.1 — Ofuscación y packers

**Nivel:** avanzado · **Duración:** 9 h · **Prerrequisitos:** 07 y 10

Un binario empaquetado no es un binario imposible: es un binario con una capa delante. La diferencia entre rendirse y resolverlo está en saber qué capa es, dónde termina y qué deja detrás.

## Objetivos

1. Distinguir empaquetado, ofuscación y cifrado por sus huellas.
2. Desempaquetar un binario propio con UPX y reconstruir la IAT.
3. Reconocer flattening, predicados opacos y código basura.
4. Entender los protectores con VM y por qué no se desvirtualizan a mano.
5. Documentar anti-debug y anti-VM como características del binario.

## 1. Tres cosas distintas

| Técnica | Qué hace | Huella |
|---|---|---|
| **Empaquetado** | comprime/cifra el original y añade un stub que lo reconstruye | entropía alta, imports mínimos, sección de stub |
| **Ofuscación** | reescribe el código sin cambiar su semántica | código enrevesado, cadenas cifradas |
| **Cifrado** | protege datos o secciones con una clave | rutina de descifrado y clave embebida |

UPX es empaquetado. Themida es empaquetado + ofuscación + VM. Un crypter de malware es empaquetado con stub polimórfico.

## 2. UPX y el OEP

```bash
upx -9 binario            # empaquetar
upx -d binario            # desempaquetar (si no está modificado)
```

En el empaquetado aparecen secciones `UPX0`/`UPX1`, el entrypoint cae en el stub y la IAT queda reducida a `LoadLibrary`/`GetProcAddress`.

**Desempaquetado manual** (sobre binarios propios):

1. Breakpoint en `VirtualProtect` o en el salto final del stub.
2. Llegar al **OEP**: la primera instrucción del código original.
3. Volcar el proceso con Scylla.
4. Reconstruir imports y validar que el volcado ejecuta.

Señales de que el OEP es correcto: prólogo coherente, sección `.text` con código real, imports que tienen sentido.

## 3. Ofuscación de flujo

- **Flattening**: el flujo se convierte en un `switch` gigante con un estado; el grafo se vuelve una estrella.
- **Predicados opacos**: condiciones siempre verdaderas o falsas (`x*(x+1) % 2 == 0`).
- **Código basura**: bloques que nunca se ejecutan pero complican el grafo.
- **Cifrado de cadenas**: una rutina descifra cada cadena al usarla; se localiza por la llamada repetida.

Antídotos: ejecutar y comparar con el estático, simplificar el grafo, y romper el predicado con un valor concreto en el depurador.

## 4. Protectores con VM

Themida/VMProtect traducen el código a un bytecode propio interpretado por una VM embebida. Desvirtualizar a mano es un proyecto de semanas. La estrategia rentable:

- analizar **comportamiento** (qué APIs llama, qué archivos toca);
- buscar **huellas** de versión y configuración;
- atacar los puntos donde el bytecode sale a código nativo (transiciones).

## 5. Anti-debug y anti-VM

`IsDebuggerPresent`, `NtQueryInformationProcess`, `ptrace`, `rdtsc`, detección de artefactos de VM (`VBoxGuest`, `vmware`). Se documentan; no se derrotan en este curso.

## Laboratorio guiado

1. Empaqueta tu propio binario con `upx -9` y compara secciones, entropía y tamaño.
2. Desempaquétalo a mano en x64dbg: breakpoint, OEP, dump con Scylla, rebuild de IAT, verificación.
3. Escribe un binario propio con flattening simple (dispatcher + switch) y otro con 20 cadenas cifradas; reconstruye la lógica.
4. Añade un predicado opaco y explica cómo lo romperías.
5. Ejecuta `upx -d` sobre el mismo binario y compara el resultado con tu volcado manual.
6. Tabla final: técnica → huella → herramienta → coste de análisis.

## Ejercicios

1. ¿Por qué UPX es detectable con entropía y `strings`?
2. ¿Qué cambia si el packer usa TLS callbacks?
3. Diseña un predicado opaco y su antídoto.
4. ¿Cuándo merece la pena desvirtualizar y cuándo no?
5. ¿Qué aporta el OEP al informe?

### Soluciones

1. Comprime el código: entropía alta y cadenas del stub en lugar de las originales.
2. El código del stub se ejecuta antes de `main`; hay que poner el breakpoint ahí.
3. `(x*x + x) % 2 == 0` siempre cierto; antídoto: evaluar con un valor concreto.
4. Solo si el objetivo está dentro de la VM y no hay otra vía; casi nunca.
5. Es la prueba de que el volcado es el binario real, no el stub.

## Autoevaluación

1. **¿Qué es el stub?** → Código que descomprime y salta al original.
2. **¿Qué es flattening?** → Convertir el flujo en máquina de estados con dispatcher.
3. **¿Por qué la VM de un protector es cara?** → Hay que interpretar su ISA; el retorno es bajo frente al análisis de comportamiento.
4. **¿Qué revela la entropía?** → Compresión o cifrado, no necesariamente malware.
5. **¿Qué se documenta de un anti-debug?** → Su presencia, su técnica y su efecto, no su bypass.
6. **¿Qué valida un volcado correcto?** → Que el binario reconstruido ejecuta y conserva imports coherentes.

## Checklist de dominio

- **Puedo explicar**: packer vs ofuscador, OEP, IAT, protectores con VM.
- **Puedo hacer**: desempaquetado manual reproducible.
- **Puedo demostrar**: tabla técnica/huella/herramienta y un binario propio reconstruido.

**Criterio de avance:** desempaquetado manual desde cero + tabla de huellas.

## Tiempo estimado

| Tarea | Horas |
|---|---|
| Teoría de empaquetado y ofuscación | 2 |
| UPX y desempaquetado manual | 4 |
| Flattening y cadenas cifradas | 2 |
| Tabla e informe | 1 |

## Fuentes

- UPX (GPL), Scylla, Detect It Easy, Ghidra (Apache-2.0).
- Literatura primaria de ofuscación (Collberg & Thomborson): **PENDIENTE DE VERIFICAR** disponibilidad y licencia.
- Contenido original bajo CC BY-NC-SA 4.0.
