# Reverse Engineering en castellano

Curso completo, gratuito y en abierto para formarse como **reverse engineer**. No está atado a un sector: sirve para seguridad de producto, análisis de malware, investigación de vulnerabilidades, respuesta a incidentes o integridad de sistemas.

## Qué es esto

Un curso de **362 horas de núcleo** (17 bloques), más un catálogo de **siete pistas de especialización** y tres talleres transversales. Empieza por los fundamentos de los binarios y termina escribiendo exploits contra tus propios binarios, analizando drivers en kernel y haciendo diffing de parches.

Tres principios lo ordenan todo:

1. **Progresión cognitiva, no catálogo de herramientas.** Ningún debugger antes de leer ensamblador; ninguna GUI antes de entender el formato.
2. **Todo laboratorio es legal por construcción.** VMs con snapshot, binarios propios, crackmes publicados, CTF, juegos open source y parches públicos. Nunca sistemas de terceros.
3. **Castellano primero.** Todo lo que la licencia permite traducir, se traduce. Lo que no, se cita y se resume con palabras propias.

## Por dónde empezar

- [Cómo usar el curso](como-usar.md) — requisitos, método de estudio y convenciones.
- [Ruta de aprendizaje](ruta-de-aprendizaje.md) — los 17 bloques, horas, objetivos y laboratorios.
- [Módulo 00](00-nivelacion/index.md) — monta el laboratorio antes que nada.

## Estructura

**Núcleo (obligatorio, 362 h)**

- 00 Nivelación, laboratorio y ética
- 01 Fundamentos de binarios · 02 x86/x64 · 03 ARM/AArch64
- 04 Internals de SO (Windows y Linux) · 05 Lenguajes · 06 Herramientas
- 07 Reversing guiado · 08.1 Android · 08.2 Motores y assets
- 09 Game hacking · 10 Integridad y anti-cheat
- 11.1 Ofuscación · 11.2 Criptografía · 11.3 Protocolos
- 12 Kernel en Windows y Linux · 13 Malware y patch diffing
- Taller T0 de explotación · Capstone

**Pistas (catálogo abierto)**: P1 defensa y anti-cheat · P2 exploit development · P3 red team · P4 plataformas · P5 automatización e IA · P6 ingeniería de seguridad · P7 hardware.

## Estado del proyecto

| Parte | Estado |
|---|---|
| Inventario y licencias | ✅ auditado (27 recursos) |
| Diseño curricular | ✅ completo (núcleo + pistas) |
| Sitio y repositorio | ✅ funcional |
| Contenido de los módulos | ✅ núcleo 00–13 + T0 + capstone completos |
| Traducciones | ✅ 3 páginas publicadas (R24, R01, R06) y 8 secciones integradas |

## Licencia y ética

- Contenido: **CC BY-NC-SA 4.0**. Código y scripts: **MIT**.
- Se puede estudiar, copiar y compartir sin venderlo, citando autoría y manteniendo la misma licencia.
- Los recursos de terceros conservan **su** licencia: mira [Fuentes, licencias y uso ético](anexos/fuentes-licencias.md).
- Antes de ejecutar cualquier cosa: [Uso ético](anexos/uso-etico.md) y [Marco legal](anexos/marco-legal.md).

> Este curso no enseña a eludir protecciones en producción ni a atacar sistemas ajenos. Todo lo ofensivo se practica contra binarios propios, en una VM aislada, y se entrega junto a la defensa que lo neutraliza.
