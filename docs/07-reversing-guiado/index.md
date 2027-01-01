# 07 — Reversing guiado

**Nivel:** intermedio · **Duración:** 28 h · **Prerrequisitos:** 06

Aquí empieza el portafolio. Hasta ahora has aprendido piezas; en este módulo las juntas para resolver binarios que no conoces, con método, en tiempo limitado y dejando un writeup que otra persona pueda reproducir. Es la habilidad que se evalúa en una entrevista.

## Objetivos

1. Aplicar una metodología de hipótesis→verificación documentada.
2. Reconocer rutinas comunes: validación de cadenas, checksums, base64, XOR, CRC32, RC4.
3. Navegar binarios sin símbolos y con decompilado poco fiable.
4. Escribir writeups técnicos reproducibles.
5. Resolver retos de dificultad creciente en entornos legales.

## 1. El método en seis pasos

1. **Triaje y objetivo**: qué hace el binario y qué significa "resolverlo" (clave, flag, parche).
2. **Mapa**: funciones, cadenas, imports, grafo de llamadas.
3. **Hipótesis**: dónde está la decisión y qué transformación aplica.
4. **Verificación dinámica**: breakpoint en la hipótesis, entrada controlada, observación.
5. **Reconstrucción**: pseudocódigo propio, con nombres reales.
6. **Writeup**: evidencia con direcciones, hashes y comandos.

**Regla de oro:** una hora sin hipótesis es una hora perdida. Si no sabes qué buscas, vuelve al triaje.

## 2. Reconocer algoritmos por su huella

| Algoritmo | Huella |
|---|---|
| Base64 | alfabeto `A–Za–z0–9+/=`, bucles de 3→4 bytes, shifts de 6 bits |
| XOR simple | bucle byte a byte con clave constante o derivada del índice |
| XOR con clave derivada | mezcla del nombre de usuario, longitud o un hash |
| CRC32 | tabla de 256 enteros de 4 bytes en `.rdata`, bucle con `>> 8` |
| RC4 | dos arrays de 256, KSA (swap) y PRGA (`i = (i+1)`, `j = (j+S[i])`) |
| SHA-256 | constantes `6a09e667`, `bb67ae85`, rotaciones y 64 rondas |
| MD5 | `67452301`, `efcdab89`, 64 operaciones con `rol` |
| AES | S-box `63 7c 77 7b f2 6b 6f c5`, `SubBytes`/`MixColumns` |
| zlib | cabecera `78 9c`, bucle de descompresión |

No hace falta memorizar constantes: hace falta **sospechar** y comprobarlas. Un array de 256 entradas en `.rodata` es una tabla; el contexto dice de qué.

## 3. Binarios sin símbolos

Puntos de entrada:

- **Linux**: `main` se referencia desde `__libc_start_main`. Busca `lea rdi, [main]` antes de la llamada.
- **Windows**: `mainCRTStartup` → `__scrt_common_main` → `main`. Con MSVC, busca `GetCommandLineA`/`GetCommandLineW`.
- **Cadenas**: `"correcto"`, `"clave inválida"`, `"flag{"`. Casi siempre llevan a la decisión.
- **Imports**: `strcmp`, `memcmp`, `atoi`, `CryptDecrypt`, `IsDebuggerPresent`.
- **Grafo de llamadas**: funciones que solo se llaman desde `main` suelen ser la lógica del reto.

## 4. Anti-análisis ligero

- `IsDebuggerPresent`, `CheckRemoteDebuggerPresent`, `NtQueryInformationProcess`.
- `ptrace(PTRACE_TRACEME)` en Linux.
- Comprobación de tiempo con `rdtsc` o `clock_gettime`.
- Suma de comprobación del propio código (rompe breakpoints software).

En este curso **se documentan**, no se derrotan: el objetivo es reconocerlos y saber qué implican para el análisis.

## 5. Ética operativa del módulo

Solo crackmes publicados, CTFs y binarios propios. Nunca software comercial, nunca parches distribuidos, nunca bypass de licencias reales. Si un reto no declara licencia, no se redistribuye: se resuelve en local y se documenta el método.

## 6. Plantilla de writeup

Cada reto se documenta con la plantilla de `docs/anexos/plantillas/writeup.md`:

- Ficha: hash, procedencia, licencia, dificultad, tiempo.
- Triaje en tabla.
- Hipótesis inicial.
- Estático: funciones renombradas, punto de decisión, direcciones.
- Dinámico: breakpoints y discrepancias.
- Reconstrucción en pseudocódigo.
- Solución y validación con 10 entradas.
- Qué falló y qué aprendiste.
- Declaración ética.

**Criterio de un buen writeup:** otra persona lo reproduce sin hablar contigo.

## Laboratorio guiado (progresión de 5 retos)

### Reto A — crackme propio, dificultad 1

```c
// a.c: clave en texto plano
if (strcmp(argv[1], "s3cr3t-2026") == 0) puts("ok");
```

Resuélvelo primero en Ghidra (sin ejecutar) y después en x64dbg. Anota en qué se diferencian ambos caminos.

### Reto B — crackme propio, dificultad 2

Clave derivada del nombre de usuario:

```c
// b.c: transforma usuario y compara
unsigned h = 0x811c9dc5;
for (int i = 0; user[i]; i++) { h ^= (unsigned char)user[i]; h *= 0x01000193; }
if (h == 0x4f3a2b1c) puts("ok");
```

Escribe el **keygen en Python** y valida que genera usuarios válidos.

### Reto C — crackme público (crackmes.one, dificultad 1–2)

Descarga, **verifica el hash**, resuelve sin leer los writeups. Si te atascas 40 minutos, lee **solo** la pista del autor, no la solución.

### Reto D — CTF (picoCTF, categoría Reverse Engineering)

Resuelve uno de dificultad media y documenta el flag y el camino.

### Reto E — malware simulado

Compila tú mismo un binario que "quiera" persistir (clave `Run` en el registro o unidad systemd) y descargar de `127.0.0.1`. Analízalo **solo estático**, escribe sus IOCs y después ejecútalo en la VM aislada, con snapshot, para confirmar el comportamiento.

> **Aviso de seguridad:** el Reto E es la primera vez que ejecutas algo con intención maliciosa. Solo en VM sin red, sin portapapeles y con snapshot. Si algo sale mal, se revierte; no se "limpia".

## Ejercicios

1. Identifica base64 en un binario y extrae la cadena decodificada.
2. Localiza una tabla CRC32 y demuéstralo por su longitud y sus valores.
3. Resuelve un binario sin decompilador, solo `objdump` + `gdb`.
4. Escribe la reconstrucción en pseudocódigo C del Reto C.
5. Cronometra: ¿cuánto tardas del triaje a la primera hipótesis? Objetivo: menos de 10 minutos.

### Soluciones

1. Alfabeto en `.rodata` + bucles de 3 bytes a 4; decodifica con `base64 -d` o un script.
2. 1024 bytes (256 × 4) de enteros que empiezan por `0x00000000, 0x77073096, 0xEE0E612C…`.
3. Localiza `strcmp` en la PLT, pon breakpoint, lee los argumentos en `rdi`/`rsi`.
4. Depende del reto; lo importante es que los nombres y los tipos sean coherentes.
5. Si tardas más, el triaje está incompleto: faltan cadenas o imports.

## Autoevaluación

1. **¿Dónde empiezas en un binario sin símbolos?** → Entradas del runtime (`main`) y cadenas.
2. **¿Cómo distingues XOR de un cifrado real?** → XOR con clave fija no difunde: cada byte de salida depende solo de un byte de entrada.
3. **¿Qué debe contener un writeup reproducible?** → Pasos, direcciones, hashes, comandos y capturas.
4. **¿Qué haces si el decompilado no cuadra con el debugger?** → Confiar en el debugger y revisar el listado real.
5. **¿Puedes resolver un crackme de pago?** → Solo si es libre y su licencia lo permite; si no, no.
6. **¿Qué indica un array de 256 enteros en `.rodata`?** → Una tabla de CRC32 o una caja de sustitución; el contexto lo confirma.

## Checklist de dominio

- **Puedo explicar**: el método de seis pasos y las huellas de los algoritmos comunes.
- **Puedo hacer**: resolver tres retos de dificultad creciente y escribir su writeup.
- **Puedo demostrar**: un keygen funcional y su validación con 10 entradas.

**Criterio de avance:** tres writeups aprobados con la rúbrica, con evidencia verificable.

## Rúbrica del writeup (100 puntos)

| Criterio | Puntos |
|---|---|
| Triaje completo y correcto | 15 |
| Metodología y evidencia | 25 |
| Reconstrucción lógica | 25 |
| Solución validada | 20 |
| Claridad y reproducibilidad | 15 |

Aprueba con 80. Un writeup que no se puede reproducir no aprueba aunque la solución sea correcta.

## Tiempo estimado

| Tarea | Horas |
|---|---|
| Metodología y reconocimiento de algoritmos | 5 |
| Retos A y B (propios) | 6 |
| Reto C (crackmes.one) | 5 |
| Reto D (CTF) | 4 |
| Reto E (malware simulado) | 4 |
| Writeups y autoevaluación | 4 |

## Fuentes

- [R01 mytechnotalent/Reverse-Engineering](https://github.com/mytechnotalent/Reverse-Engineering) (Apache-2.0) — recorrido práctico; resumen propio.
- [R03 Mandiant FLARE Learning Hub](https://github.com/mandiant/flare-learning-hub) (Apache-2.0) — método de análisis.
- [crackmes.one](https://crackmes.one/) y [picoCTF](https://picoctf.org/) — retos; cada uno con su licencia y reglas.
- [Plataformas de práctica](../anexos/plataformas-practica.md) — pwn.college, pwnable.kr, pwnable.tw y directorios de CTF, con el orden recomendado.
- [R06 · Instrucciones y movimiento](../traducciones/r06-x86-64/instrucciones-y-movimiento.md) — repaso rápido de `mov`, corchetes y `lea` antes de leer listados.
- [pwn.college](https://pwn.college/) — práctica adicional.
- Contenido original del curso bajo CC BY-NC-SA 4.0.

## Cuando el binario es real

Los ejercicios de este módulo usan binarios propios. Para dar el salto a software real con CVE, hay un bloque de [laboratorios reales](../labs/reales/index.md): PwnKit, Vulnserver y la puerta trasera de vsftpd 2.3.4, con reglas de VM y de legalidad.

## Mapa del módulo

- [01 · Crackme propio](01-crackme-propio.md) — **disponible**: `strings`, `strcmp`, XOR y parcheo.
- [02 · Leyendo código](02-leyendo-codigo.md) — **disponible**: acumulador, tabla e inversión.
- [03 · Retos de Python](03-pyrun.md) — **disponible**: `.pyc`, `marshal` y `dis`.
- [04 · ROP Emporium](04-rop-emporium.md) — **disponible**: `ret2win` propio y la cadena ROP.
- [05 · Microcorruption](05-microcorruption.md) — **disponible**: 16 bits, pila y payloads.
- [06 · CTF](06-ctf.md) — **disponible**: formatos, triaje, ficha y reglas.
- [07 · El writeup](07-writeup.md) — **disponible**: estructura, evidencia, mitigación y rúbrica.
- [08 · Ejercicios](08-ejercicios.md) — **disponible**: cinco cálculos de retos.
