# Propuesta de temario v3 — Ampliación más allá de juegos y malware

> Documento de decisión. No sustituye a la ruta actual: propone **qué añadir**, **dónde** y **con qué coste**, para que el curso cubra reversing y ciberseguridad en sentido amplio (incluido red team) sin romper la progresión de los módulos 00–13.

## 1. Criterio de selección

Cada bloque candidato pasa cuatro filtros:

1. **Valor profesional**: ¿lo usaría un reverse engineer senior en su primer trimestre, en cualquier sector?
2. **Transferibilidad**: ¿sirve también fuera del gaming (seguridad de producto, respuesta a incidentes, threat intel)?
3. **Legalidad y material**: ¿existen binarios/labs públicos, con licencia clara, sin necesidad de atacar nada?
4. **Coste/retorno**: ¿aporta destreza nueva o es una variante de algo ya cubierto?

Un bloque que falla el filtro 3 se descarta aunque sea interesante (por eso no hay un módulo de Denuvo).

## 2. Catálogo de bloques candidatos

### Familia A — Vulnerabilidades y análisis de parches

| # | Bloque | Horas | Nivel | Por qué | Recursos verificados |
|---|---|---|---|---|---|
| A1 | **Fuzzing y triaje de crashes** | 18 | Avanzado | Encontrar el bug antes de que lo encuentre otro; base del trabajo de seguridad de producto | AFL++ (AGPL-3.0), libFuzzer/ASAN (LLVM), *The Fuzzing Book* (licencia **PENDIENTE DE VERIFICAR**) |
| A2 | **Heap, mitigaciones y primitivas** | 20 | Avanzado | Entender ASLR/DEP/CFG/CET y el heap explica por qué un parche importa | `shellphish/how2heap` (MIT), pwn.college, manuales de glibc |
| A3 | **Desarrollo de exploits (propios)** | 30 | Avanzado | Sin haber construido un exploit no se lee un parche: se memoriza. Amplía el taller T0 del núcleo con heap, format strings, evasión de mitigaciones y automatización con pwntools | ROP Emporium, `shellphish/how2heap` (MIT), pwn.college, pwntools (MIT), `guyinatuxedo/nightmare` (**sin licencia → solo enlace**) |
| A4 | **Patch diffing de parches de Windows** | 12 | Avanzado | Complementa el 13 con el caso real de Patch Tuesday y BinDiff | BinDiff (Apache-2.0), Diaphora (AGPL-3.0), Update Catalog |
| A5 | **Explotación de kernel en laboratorio** | 16 | Avanzado | El escalón que separa al analista de drivers del que entiende su superficie: UAF, pool overflow, IOCTL vulnerable, en kernel propio | Driver propio vulnerable, Microsoft Learn (WDK), QEMU+VMs |

### Familia B — Red team y adversary emulation

> **Marco ético de toda la familia B**: se trabaja **solo** en un laboratorio propio (VMs, dominio de prueba, red aislada), con objetivos que tú posees. No se ataca infraestructura ajena, no se publican evasiones operativas de productos comerciales y cada técnica se estudia **con su detección** (enfoque purple team). El objetivo es que un defensor sepa cómo piensa un atacante, no fabricar atacantes.

| # | Bloque | Horas | Nivel | Por qué | Recursos verificados |
|---|---|---|---|---|---|
| B1 | **Implants y C2: anatomía** | 20 | Avanzado | Analizar un implant (beacons, jitter, perfiles, canales) es reversing puro y alimenta la detección | Sliver (GPL-3.0), Mythic (**NOASSERTION → verificar**), documentación de perfiles |
| B2 | **Living off the land (LOLBAS/GTFOBins)** | 12 | Intermedio | El atacante moderno usa lo que ya está instalado; detectarlo exige conocerlo | LOLBAS (GPL-3.0), GTFOBins (GPL-3.0) |
| B3 | **Telemetría y EDR internals** | 16 | Avanzado | ETW/Sysmon es la materia prima de la detección; sin esto, el AC se diseña a ciegas | Microsoft Learn (ETW), Sysmon (EULA gratuito), SilkETW (Apache-2.0, archivado) |
| B4 | **Evasión: conceptos y detección** | 14 | Avanzado | Se estudian las familias de evasión (unhooking, inyección, AMSI) **para detectarlas**; no se entrega código funcional | Documentación de Microsoft, ATT&CK (**licencia PENDIENTE DE VERIFICAR**) |
| B5 | **Tradecraft .NET/PowerShell** | 12 | Avanzado | Mucho malware y muchos cheats son .NET; el análisis de scripts es pan de cada día | Docs de .NET, AMSI docs, análisis propio |

### Familia C — Plataformas

| # | Bloque | Horas | Nivel | Por qué | Recursos verificados |
|---|---|---|---|---|---|
| C1 | **Android y juegos móviles** | 20 | Intermedio | Todo gran editor publica en móvil; APK + `.so` + anti-root es un dominio propio | jadx (Apache-2.0), Frida (**licencia a verificar**), NDK |
| C1-bis | **Motores y assets (Unity/Unreal)** | 16 | Intermedio | `.pak`, `.uasset`, `AssetBundle`: datos de juego, configuraciones y parsers atacables | AssetRipper/UAssetGUI (**licencia PENDIENTE**), juegos open source |
| C2 | **Firmware e IoT** | 18 | Avanzado | MIPS/ARM, binwalk, emulación; base de la botnet que analizaste en 12 | binwalk (MIT), Qiling (GPL-2.0), OpenWrt (GPL) |
| C3 | **Windows internals profundo** | 16 | Avanzado | PDBs, estructuras (`EPROCESS`), pools, callbacks: el idioma del kernel en Windows | Microsoft Learn, símbolos públicos, Vergilius Project (**licencia PENDIENTE**) |
| C4 | **macOS/iOS: Mach-O y codesign** — **OPT-IN** | 14 | Avanzado | Mach-O, dyld, entitlements y firma. **No entra en la recomendación** | Apple Developer docs |
| C5 | **Consolas y DRM: conceptos y límites** | 12 | Avanzado | Entender la protección de contenido sin cruzar la línea legal | **Solo teoría y casos públicos**; sin circunvención (DMCA §1201) |
> **Por qué macOS/iOS es opt-in y no núcleo.** No es una decisión pedagógica: es logística y legal.
> - Requiere **hardware Apple** (un Mac, aunque sea de segunda mano) o un Mac en la nube (~30–100 €/mes). No se virtualiza legalmente en PC.
> - iOS exige **Apple ID y cuenta de desarrollador (99 €/año)** para firmar, más un dispositivo propio. Sin firma no hay ejecución; el jailbreak no es una vía aceptable en un curso.
> - La depuración de apps de App Store está limitada por el EULA y por el sandbox.
> - Consecuencia: el bloque se publica completo, pero **no bloquea el avance** ni cuenta para la evaluación. Quien tenga Mac lo hace; quien no, lo salta sin penalización.

### Familia E — Ingeniería de seguridad (lo que falta alrededor del reversing)

| # | Bloque | Horas | Nivel | Por qué | Recursos |
|---|---|---|---|---|---|
| E1 | **Threat modeling y revisión de diseño** | 12 | Intermedio | Un RE senior no solo analiza: prioriza qué merece análisis. STRIDE, superficies, DFD | Microsoft Threat Modeling Tool, OWASP Threat Dragon (**PENDIENTE**) |
| E2 | **Detección como código** | 12 | Avanzado | Reglas versionadas, CI y tests: de "tengo una regla" a "tengo un producto" | Sigma (**PENDIENTE**), KQL, ATT&CK |
| E3 | **Respuesta a incidentes y forense** | 16 | Avanzado | Cerrar el ciclo: del binario al timeline del incidente | Volatility 3 (**verificar**), Zimmerman tools, Sysinternals |
| E4 | **Gestión de vulnerabilidades y divulgación** | 10 | Intermedio | CVSS, CWE, triaje, SLA de parche, divulgación coordinada y bounty legal | FIRST CVSS, MITRE CWE |
| E5 | **Cloud y backend de juego** | 14 | Avanzado | El juego no acaba en el cliente: IAM, buckets, economía, abuso de APIs | Docs AWS/Azure/GCP, OWASP |
| E6 | **IA aplicada a seguridad y reversing** | 12 | Avanzado | Asistentes sobre decompilado, adversarial ML, seguridad de LLM | OWASP LLM Top 10 (**PENDIENTE**), ATLAS (**PENDIENTE**) |


### Familia D — Automatización e IA

| # | Bloque | Horas | Nivel | Por qué | Recursos verificados |
|---|---|---|---|---|---|
| D1 | **Emulación y ejecución simbólica** | 18 | Avanzado | Escalar el análisis: Unicorn, Qiling, angr | Unicorn (GPL-2.0), Qiling (GPL-2.0), angr (BSD-2) |
| D2 | **Internals del decompilador** | 14 | Avanzado | Entender por qué Ghidra se equivoca te hace mejor analista y mejor ingeniero | Ghidra (Apache-2.0), RetDec (MIT) |
| D3 | **ML aplicado a seguridad y anti-cheat** | 16 | Avanzado | Detección estadística, adversarial ML y seguridad de LLM | OWASP LLM Top 10 (**licencia PENDIENTE**), MITRE ATLAS (**PENDIENTE**), labs propios de prompt injection |
| D4 | **Forense de memoria** | 12 | Avanzado | Complemento natural del análisis de malware y de IR | Volatility 3 (**licencia NOASSERTION → verificar**) |

## 3. Límites: qué sí y qué no

**Sí, y es obligatorio en el núcleo**: explotar binarios que escribes tú (taller T0), y en la pista P2 ir más lejos con heap, ROP avanzado, evasión de mitigaciones y kernel propio. Es la única forma de que el reversing de un parche o de un crash tenga fundamento. Igual con los cheats: construir un trainer contra **AssaultCube offline** o contra tu propio juego es parte del módulo 09, porque sin un adversario real la detección es teoría.

**No, y no es negociable**:
- **Exploits contra productos de terceros** o contra sistemas que no controlas. Ahí no hay laboratorio, hay delito.
- **Desarrollo de 0-day y weaponización**: el curso enseña primitivas y causas raíz, no cadenas listas para usar.
- **Publicar bypasses operativos de anti-cheats o EDR comerciales**. Se estudian las familias de evasión y se entrega la detección; no el código.
- **Distribuir cheats**, y por supuesto usarlos en online.
- **Circunvención de DRM** (Denuvo, Widevine): ilegal en varias jurisdicciones y sin material legítimo de práctica.
- **Hardware reversing con equipo especializado** (JTAG, ChipWhisperer): excelente, pero 300–600 € de material para algo que no pide el puesto.

Este es el punto donde un curso de reversing se convierte en un problema legal o en un activo profesional. La diferencia no es la técnica, es el objetivo: **binario propio y VM aislada, sí; sistema ajeno, no**.

## 4. Estructura definitiva: núcleo + catálogo abierto de pistas

```
NÚCLEO OBLIGATORIO 00–13 + T0 ......................... 362 h
  00 Nivelación · 01 Binarios · 02 x86/x64 · 03 ARM/AArch64
  04 SO · 05 Lenguajes · 06 Herramientas · 07 Reversing guiado
  08.1 Android · 08.2 Motores y assets · 09 Game hacking
  10 Integridad y anti-cheat · 11.1 Ofuscación · 11.2 Cripto
  11.3 Protocolos · 12 Kernel · 13 Malware y diffing
  T0 Explotación de binarios propios (16 h)
  Capstone (40 h)

CATÁLOGO ABIERTO DE PISTAS (se elige después del núcleo)
  P1 Defensa y anti-cheat .......... 74 h
  P2 Exploit development y vuln res. 96 h
  P3 Red team / adversary emulation . 74 h
  P4 Plataformas ................... 64 h  (C2, C3, C1-bis, C4 opt-in)
  P6 Ingeniería de seguridad ....... 76 h  (E1–E6)
  P7 Hardware y firmware ........... 94 h  (opt-in; 56 h en modo teoría, 0 € posibles)
  P5 Automatización e IA ........... 60 h

TALLERES TRANSVERSALES (obligatorios en cualquier pista, 24 h)
  T1 YARA y Sigma · T2 Ghidra scripting · T3 Informe técnico y defensa oral
```

**Reglas**
0. **Paridad de plataformas**: Windows y Linux son obligatorios en todo el núcleo (dos VMs, dos toolchains, dos formatos: PE y ELF). Android entra como tercer eje en el módulo 08. Ninguna pista sustituye esa base: P4 añade plataformas, no las cambia.
1. El núcleo es cerrado y común: nadie elige pista antes de terminarlo.
2. El catálogo está abierto: las seis pistas se publican completas en el sitio; el alumno cursa las que quiera y en el orden que quiera, salvo las dependencias internas (P2 exige T0; P3 exige B3 antes de B4).
3. Cada bloque de pista termina en un entregable de portafolio.
4. Los talleres T1–T3 son obligatorios: son lo que se evalúa en entrevista.

**Carga**
- Núcleo: 362 h.
- Una pista: 60–96 h.
- Talleres: 24 h.
- **Total con una pista: 446–482 h** (≈ 26–29 semanas a 17 h/semana).
- Catálogo completo (las siete): ~924 h (≈ 54 semanas). Es un plan de año largo, no de un trimestre.

## 5. Pistas recomendadas

**Recomendación base: P1 + P3** (148 h), con P2 como siguiente si el objetivo es security research.

### P1 · Defensa y anti-cheat (74 h)

| Orden | Bloque | Entregable |
|---|---|---|
| 1 | B3 Telemetría y EDR internals (16 h) | Pipeline ETW→Sigma con 3 reglas que detecten tu propio detector del módulo 10 |
| 2 | B4 Evasión: conceptos y detección (14 h) | Matriz de 8 técnicas con su detección y su coste de falsos positivos (sin implementarlas) |
| 3 | D3 ML aplicado (16 h) | Clasificador de telemetría sintética + análisis de sesgos |
| 4 | C3 Windows internals profundo (16 h) | Ficha de 6 estructuras del kernel y su uso en un AC real |
| 5 | T1 + T3 (12 h) | Reglas YARA/Sigma + informe defendido |

### P2 · Exploit development y vulnerability research (96 h)

| Orden | Bloque | Entregable |
|---|---|---|
| 1 | A2 Heap y mitigaciones (20 h) | 4 técnicas de how2heap reproducidas y explicadas |
| 2 | A3 Desarrollo de exploits (30 h) | Exploit propio con heap y ASLR bypass, automatizado con pwntools |
| 3 | A1 Fuzzing (18 h) | Fuzzer sobre binario propio + triaje de 3 crashes con ASAN |
| 4 | A5 Explotación de kernel (16 h) | UAF/IOCTL vulnerable en driver propio, con parche |
| 5 | A4 Patch diffing Windows (12 h) | 1-day documentado a partir de un parche público |

### P3 · Red team / adversary emulation (74 h)

| Orden | Bloque | Entregable |
|---|---|---|
| 1 | B2 LOLBAS/GTFOBins (12 h) | Catálogo de 15 binarios abused + regla de detección |
| 2 | B1 Implants y C2 (20 h) | Análisis de un perfil de C2 en tu lab: beacon, jitter, canal |
| 3 | B3 Telemetría (16 h) | Detección del beacon anterior con ETW/Sysmon |
| 4 | B4 Evasión y detección (14 h) | Informe purple team: técnica → evidencia → detección → mitigación |
| 5 | B5 .NET/PowerShell (12 h) | Script ofuscado propio + regla |

> En P2 y P3 el alumno **construye el ataque solo contra su propio laboratorio** y entrega siempre la defensa junto a la técnica. Es el formato purple y el que encaja con la cultura de seguridad de una empresa de videojuegos.

## 6. Impacto en la documentación y el repositorio

- `docs/00-nivelacion/` … `docs/13-malware-diffing/` + `docs/taller-t0/` (núcleo, cerrado).
- `docs/pistas/p1-defensa-anticheat/`, `p2-exploit-development/`, `p3-red-team/`, `p4-plataformas/`, `p5-automatizacion-ia/`.
- `docs/talleres/t1-yara-sigma/`, `t2-ghidra-scripting/`, `t3-informe-tecnico/`.
- `docs/anexos/marco-legal.md`: reglas de enfrentamiento, alcance permitido, qué no se publica, y el texto de "binario propio o nada".
- `nav` de `mkdocs.yml` y `SUMMARY.md` de GitBook: el núcleo numerado 00–13 y, debajo, "Pistas de especialización" como sección con seis entradas. Así el catálogo abierto no rompe la numeración del núcleo.

## 7. Decisiones adoptadas

| Pregunta | Decisión |
|---|---|
| ¿Cuántas pistas? | **Seis, como catálogo abierto** publicado completo (se añadió P6 de ingeniería de seguridad) |
| ¿P3 red team? | **Sí, entra en la recomendación** (P1 + P3) |
| ¿Estructura? | **Pistas**, no módulos 13+ |
| ¿C1 Android? | **Sí, al núcleo** como módulo 08 (20 h), justo tras reversing guiado |
| ¿Exploits? | **Obligatorio en el núcleo** (T0) y ampliado en P2; solo contra binarios propios |
| ¿macOS/iOS? | **Opt-in**: publicado en P4, fuera del núcleo y de la evaluación, por hardware y firma |
| ¿Nuevas pistas? | **P6 Ingeniería de seguridad** (76 h) y **P7 Hardware** (94 h, opt-in) añadidas |
| ¿Objetivo del curso? | **Generalista**: el videojuego es el hilo de ejemplos, no la meta |
| ¿Idioma? | **Castellano**, traduciendo todo lo que la licencia permita; BY-SA se mantiene |

Pendiente de verificar antes de publicar: licencias de *The Fuzzing Book*, ATT&CK, ATLAS, OWASP LLM Top 10, Vergilius Project, Volatility 3, Frida, Mythic, apktool, OWASP MASTG y **la ficha de cada curso de OST2** (el sitio declara licencias abiertas, pero no publica una única licencia global).

## 9. Revisión experta: qué faltaba en la formación

Revisión hecha con criterio de "¿qué le pediría yo a un RE senior en su primer trimestre en cualquier empresa de producto?" y "¿qué se rompe si no lo sabe?". Ordenado por prioridad.

### P0 — Huecos reales que ya están en el núcleo

| Hueco | Por qué importa | Dónde queda |
|---|---|---|
| **Rust y Go** | El backend de juegos, las herramientas internas y buena parte del malware reciente ya no son C++. Un binario Go sin `pclntab` interpretado es ilegible; Rust delata rutas y `panic` | 05 (26 h) + lab de `go tool nm` / `nm` |
| **Swift/ObjC** | Solo si se toca Apple. Reconocer `objc_msgSend` y el mangling Swift evita diagnosticar mal un binario | 05 (teoría) y C4 (opt-in) |
| **Formatos de assets** | `.pak`, `.uasset`, `AssetBundle`: parsers en C++ sin validación (superficie de ataque) y datos de juego (configuraciones, tablas, a veces lógica) | 08 (24 h) + parser propio en Python |
| **Protocolos binarios** | Sin protobuf/FlatBuffers no se revierte netcode: framing, tags, cifrado vs codificación | 11 (24 h) + cliente/servidor propio |
| **Cadena de custodia** | Hash antes de tocar, snapshot, registro de acciones: es lo que separa un informe de un relato | 00 y 13 (transversal) |

### P1 — Falta alrededor del reversing: pista P6 (76 h)

- **E1 Threat modeling (12 h)**: saber qué analizar primero. Un RE que no prioriza es un cuello de botella.
- **E2 Detección como código (12 h)**: Sigma versionado, tests en CI, métricas de falsos positivos.
- **E3 IR y forense (16 h)**: del binario al timeline; memoria, disco, logs, correlación.
- **E4 Vulnerabilidades y divulgación (10 h)**: CVSS/CWE, triaje, SLA, divulgación coordinada, bug bounty legal.
- **E5 Cloud y backend (14 h)**: IAM, buckets, APIs, economía del juego; el atacante no siempre empieza por el cliente.
- **E6 IA aplicada (12 h)**: asistentes LLM sobre decompilado (y sus errores), adversarial ML, seguridad de LLM.

### P2 — Opt-in, con coste explícito

- **macOS/iOS (C4, 14 h)**: hardware Apple + firma. Publicado, no obligatorio.
- **Consolas y DRM (C5, 12 h)**: solo teoría y casos públicos.
- **Firmware/IoT (C2, 18 h)**: barato en material (OpenWrt + QEMU) pero nicho.

**Corrección de mi recomendación anterior.** Dije que hypervisor, TEE, side channels, UEFI y fault injection quedaban fuera por coste. Revisado: **la mayor parte se puede hacer con 0 €** (QEMU/OVMF, OP-TEE en QEMU, KVM, `vcan`, ataques de temporización) y el resto con **10–60 €** de material barato o de segunda mano. El coste no era la barrera real; lo era que no había mirado la ruta de emulación. Por eso pasan a la **pista P7** (94 h, opt-in), con dos itinerarios: teoría + emulación (56 h) y práctica física (94 h). Detalle en [el anexo de P7](../pistas/p7-hardware/detalle.md).

### Lo que no es técnico y también faltaba

- **Portafolio y entrevista**: T3 incluye defensa oral de 15 minutos. Un senior se contrata por cómo explica un hallazgo, no solo por encontrarlo.
- **Escritura técnica**: plantillas de writeup e informe con rúbrica; se practica en 07, 13 y capstone.
- **Reproducibilidad**: cada laboratorio deja comandos y hashes; el capstone exige que un tercero lo reproduzca.

### Cómo comprobar que ya no falta nada

Contrastar la matriz de módulos con la descripción real del puesto y con un marco externo: **NIST NICE** (roles *Exploitation Analyst* / *Vulnerability Assessment Analyst*) y **MITRE ATT&CK** para la parte ofensiva. Si un requisito del puesto no aparece en la matriz, es un hueco; si aparece dos veces, es redundancia. Ese contraste se hace en la Fase 5 como control de calidad, no ahora.

## 10. Licencias cuando el curso es personal y gratuito

El curso lo hace una persona por su cuenta y no se vende. Eso **no cambia el análisis de compatibilidad**: lo que manda es la licencia de la obra que se publica, no la intención de quien la publica.

- **Contenido original + resúmenes**: CC BY-SA 4.0. Cualquiera puede reutilizarlo, incluso comercialmente, citando.
- **Material NC** (R07 0xAX/asm CC BY-NC-SA; R02 ghidra-101 BSD-3 no comercial; algunos cursos OST2): no se traduce ni se incorpora, porque al relicenciarse como BY-SA se permitiría un uso que el NC prohíbe. Se enlaza y se resume con palabras propias.
- **Código**: MIT, salvo que se incorpore código AGPL/GPL, que se usa como herramienta externa y nunca se copia.
- **Si algún día se quisiera traducir literalmente** R07 o un curso OST2 con NC, habría que publicar el contenido como **CC BY-NC-SA 4.0**. El código seguiría en MIT. Es un cambio de una línea en `LICENSE` y afecta a todo el repo: no se puede mezclar.
- **Aviso sobre `ost2.com`**: ese dominio no es OpenSecurityTraining2; es un proveedor de licencias de software con EULA de pago. OST2 está en **`ost2.fyi`** y declara materiales abiertos, con licencia concreta por curso.
