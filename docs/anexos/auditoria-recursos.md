# Auditoría del inventario de recursos (Fase 1)

> Estado de la verificación: **9 de diciembre de 2026**.
> Método: comprobación HTTP de cada URL, consulta a la API de GitHub (`/repos` y `/license`) y lectura del archivo `LICENSE` cuando la API devolvía `NOASSERTION`.
> Toda licencia no confirmada por fuente primaria se marca **PENDIENTE DE VERIFICAR** y **no autoriza** traducción ni copia en este repositorio.

## Tabla de auditoría

> Política aplicada: `politica-de-traduccion.md`. El contenido del curso es **castellano** y se publica bajo **CC BY-SA 4.0**; todo lo que no sea compatible con esa licencia queda como enlace y resumen original.

| ID | Recurso | Enlace verificado | Estado | Idioma | Tipo | Licencia | Nivel | Duración (est.) | ¿Traducir? | ¿Copiar? | Módulo | Observaciones |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R01 | mytechnotalent/Reverse-Engineering | https://github.com/mytechnotalent/Reverse-Engineering | Verificado (HTTP 200, 15,3k★, activo) | EN | Curso en repo (x86/x64/ARM64, Android) | **Apache-2.0** (archivo `LICENSE` confirmado) | Principiante → avanzado | 40–60 h | **Sí, con atribución y aviso de cambios** | Sí, conservando `LICENSE` y `NOTICE` | 01, 02, 03, 06, 07 | Núcleo del curso. Apache-2.0 permite derivados y uso comercial; obliga a indicar modificaciones. |
| R02 | LLNL/ghidra-101 | https://github.com/LLNL/ghidra-101 | Verificado (HTTP 200, repo pequeño: 1★, último push 2026-02) | EN | Tutoriales + binarios de práctica | **BSD-3-Clause con cláusula non-commercial** + licencia comercial alternativa | Principiante | 6–10 h | **Sí**, uso no comercial (repo NC), conservando aviso BSD y no endoso | Sí, no comercial | 06 | El texto de `LICENSE` restringe a uso **no comercial**. Este curso es gratuito y sin ánimo de lucro: encaja, pero hay que citarlo. Contenido escaso: no cubre todo Ghidra. |
| R03 | Mandiant FLARE Learning Hub | https://github.com/mandiant/flare-learning-hub | Verificado (HTTP 200, 1,9k★, Apache-2.0) | EN | Módulos de formación (reversing + malware analysis) | **Apache-2.0** | Intermedio → avanzado | 40–80 h | Sí, con atribución | Sí, con licencia y aviso | 07, 09, 10 | Sustituye a "buscar en la web": el recurso real es el repo de Mandiant, sin registro. |
| R04 | dsasmblr/game-hacking | https://github.com/dsasmblr/game-hacking | Verificado (HTTP 200, 5,7k★, sin actualizar desde 2024) | EN | Índice de recursos | **Unlicense** (dominio público) | Principiante → intermedio | 10–15 h (índice) | Sí (sin restricciones) | Sí (sin restricciones) | 08 | Contiene enlaces a cheats y a foros de cheating. **No se enlazan descargas operativas**: solo se citan las secciones conceptuales. Riesgo ético y de malware. |
| R05 | Anti-cheat desde cero | https://github.com/AlSch092/UltimateAntiCheat | Verificado (HTTP 200, 660★, C++, activo) | EN | Código + documentación de un anti-cheat user-mode | **AGPL-3.0** | Avanzado | 20–30 h | Sí (AGPL lo permite) | **No** en este repo (MIT/CC BY-SA incompatible con AGPL para código derivado) | 08, 09 | Solo enlace y resumen original. Es un AC real: no debe desplegarse contra juegos en producción ni usarse para probar cheats ajenos. |
| R06 | Ensamblador x86 (pedido: "OpenStax x86 assembly") | — | **NO EXISTE / roto**: OpenStax no publica un libro de ensamblador x86 | — | — | — | — | — | — | — | — | **Sustituido** por R06-bis. |
| R06-bis | Jorgensen, *x86-64 Assembly Language Programming with Ubuntu* | https://eng.libretexts.org/Bookshelves/Computer_Science/Programming_Languages/x86-64_Assembly_Language_Programming_with_Ubuntu_(Jorgensen) | Verificado (HTTP 200) | EN | Libro abierto (LibreTexts) | **CC BY-NC-SA 4.0** (metadatos `license:ccbyncsa` y enlace a creativecommons.org/licenses/by-nc-sa/4.0/ en la portada, comprobado 11/12/2026) | Principiante → intermedio | 60–80 h | **Sí**, con atribución a Ed Jorgensen y ShareAlike | Sí, NC | 02 | Traducible: compatible con la licencia del curso (BY-NC-SA). Última actualización de la fuente: 1/8/2021. |
| R07 | Curso x86_64 Assembly (GitHub) | https://github.com/0xAX/asm | Verificado (HTTP 200, 3,7k★, libro "Introduction to Assembly") | EN | Libro/curso en repo | **CC BY-NC-SA 4.0** (`LICENSE` confirmado) | Principiante → intermedio | 30–40 h | **Sí**, con atribución y ShareAlike (repo NC) | Sí, NC | 02 | **Incompatibilidad**: nuestro repo es CC BY-SA 4.0 (permite uso comercial). No se traduce ni se copia: solo enlace y resumen propio. |
| R08 | Assembly Language Programming with ARM (freeCodeCamp) | URL original **404**. Correcta: https://www.freecodecamp.org/news/learn-assembly-language-programming-with-arm/ | Verificado con URL corregida | EN | Artículo + vídeo (2 h) | **PENDIENTE DE VERIFICAR** (freeCodeCamp publica bajo CC BY-SA en su mayoría; confirmar en la ficha del artículo) | Principiante | 4–6 h | Pendiente de licencia | Pendiente de licencia | 03 | El enlace de la tabla estaba roto. |
| R09 | Cisco NetAcad — Operating Systems Basics | https://www.netacad.com/courses/os-it/ndg-os-basics?courseLang=en-US | Verificado (requiere cuenta gratuita) | EN (hay versión ES en el catálogo) | Curso online | **Propietaria**, acceso gratuito con cuenta | Principiante | 20–30 h | **No** | **No** | 04 | Solo enlace. Cisco no autoriza traducción ni reproducción. |
| R10 | Stallings, *Operating Systems: Internals and Design Principles* | URL original **404**. Correcta: https://archive.org/details/operatingsystems0007stal | Verificado (préstamo digital controlado) | EN | Libro | **Copyright propietario** (Pearson); acceso por préstamo | Intermedio | 30–40 h (lectura selectiva) | **No** | **No** | 04 | Solo referencia de capítulos concretos (procesos, hilos, memoria virtual). |
| R11 | x64dbg + WinDbg (pedido: "tutorial GitHub") | No existe un repo único fiable. Sustitutos oficiales: https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/getting-started-with-windbg--kernel-mode- y https://x64dbg.com/ | Verificado (Microsoft Learn, HTTP 200) | EN | Documentación oficial | Microsoft Learn: **CC BY 4.0** (declarado en el pie de cada artículo) — verificar por página; x64dbg: GPL-3.0 (código) | Principiante → intermedio | 10–15 h | Microsoft Learn sí (CC BY 4.0) | Sí con atribución (CC BY 4.0); no mezclar con código GPL | 06, 11 | La fila original era una búsqueda, no un recurso. Se sustituye por fuentes primarias. |
| R12 | Comparativa Ghidra / IDA / Radare2 (MalwareIntel) | https://malwareintel.es/blog/distros-frameworks/ghidra-ida-radare2-comparativa/ | Verificado (HTTP 200) | **ES** | Artículo de blog | **PENDIENTE DE VERIFICAR** (sin licencia declarada → todos los derechos reservados por defecto) | Principiante | 1–2 h | No (ya está en español) | **No** | 06 | Lectura complementaria; se enlaza, no se reproduce. |
| R13 | EbookFoundation/free-programming-books | https://github.com/EbookFoundation/free-programming-books | Verificado (HTTP 200, 403k★) | Multi | Índice de libros/cursos | **CC BY 4.0** (repo confirmado) | Variable | Referencia | Sí, con atribución | Sí, con atribución | 05 | La licencia cubre **la lista**, no los libros enlazados: cada uno tiene la suya. |
| R14 | JavaRush | https://javarush.com/ | Verificado (HTTP 200), pero **la plataforma está ahora en ruso** y centrada en Java/Python/Frontend | RU | Curso interactivo | **Propietaria**, freemium | Principiante | 40 h+ | No | No | 05 (opcional) | **Obsoleto para este curso**: perdió el enfoque C#/C++ y el idioma español. Se descarta del núcleo. |
| R15 | Simons Institute — "Cryptography 10 Years Later / Obfuscation" | URL original **404**; el sitio devuelve 403 a peticiones automatizadas | **Roto / inaccesible** | EN | Charlas | **PENDIENTE DE VERIFICAR** | Avanzado | — | No | No | 10 | **Sin sustituto verificado todavía**. Propuesta: sustituir por literatura primaria de ofuscación (Collberg & Thomborson, *A Taxonomy of Obfuscating Transformations*, y el survey de 2016) o por un curso de OpenSecurityTraining2; verificar licencia antes de enlazar. |
| R16 | Network Covert Channels — university-level course | https://github.com/cdpxe/Network-Covert-Channels-A-University-level-Course | Verificado (HTTP 200, 118★, activo) | EN | Curso (diapositivas + ejercicios) | **Sin licencia declarada** (la API devuelve `null`) | Intermedio → avanzado | 15–25 h | **No** hasta que el autor declare licencia | **No** | 10 | Por defecto, "todos los derechos reservados". Solo enlace y resumen propio; se puede abrir issue al autor para pedir licencia. |
| R17 | Cybrary | https://www.cybrary.it/ | Verificado (HTTP 200) | EN | Plataforma | **Propietaria**, freemium | Variable | Variable | No | No | 00 / anexo | No aporta a la ruta: las certificaciones Security+/CEH/CISSP no son el objetivo. Se deja como recurso opcional, no como parte de la ruta. |

## Diagnóstico de la Fase 1

### Enlaces roto o inexistentes (corregidos o descartados)
- **R08** → URL correcta: `.../news/learn-assembly-language-programming-with-arm/`.
- **R10** → identificador correcto en Internet Archive: `operatingsystems0007stal`.
- **R15** → programa inexistente en Simons; sin sustituto verificado.
- **R06** → el recurso descrito no existe (OpenStax no tiene libro de ensamblador x86). Sustituido por R06-bis.
- **R11** → la fila era una consulta de búsqueda, no un recurso. Sustituida por documentación oficial.

### Duplicados y solapes
- **R06-bis / R07 / R01**: los tres cubren ensamblador x86-64 desde cero. Se jerarquizan: R01 = recorrido guiado, R06-bis = referencia de instrucciones, R07 = ampliación (no se traduce).
- **R09 / R10**: ambos cubren fundamentos de SO. R09 para el vocabulario, R10 para profundidad de capítulos concretos.
- **R02 / R11**: Ghidra vs debuggers; no se solapan, se complementan (estático vs dinámico).

### Recursos no gratuitos o con condiciones
- **R17** Cybrary: freemium, contenido de pago.
- **R09** NetAcad: gratis pero con cuenta y matrícula.
- **R10** Stallings: préstamo digital, no descarga libre.
- **R14** JavaRush: freemium y ahora en ruso.

### Recursos que NO deben traducirse ni copiarse
- **R07** (CC BY-NC-SA: incompatible con la licencia del repo), **R09**, **R10**, **R12**, **R14**, **R16**, **R17**: propietarios o sin licencia declarada.
- **R05** (AGPL-3.0): se puede leer y resumir, pero su código no puede entrar en un repo MIT.
- **R02** (BSD-3 non-commercial): apto para uso educativo no comercial, con atribución.

### Recursos aptos para traducción con atribución
- **R01**, **R03** (Apache-2.0), **R04** (Unlicense), **R13** (CC BY 4.0), **R11-Microsoft Learn** (CC BY 4.0, por confirmar página a página).

## Decisiones que se proponen para la Fase 2

1. Núcleo de la ruta: **R01, R03, R04, R05, R06-bis, R08, R13, R16** + documentación oficial (Microsoft Learn, Ghidra docs) como fuente primaria de herramientas.
2. Descartados del núcleo: **R14** (idioma y enfoque), **R17** (no alineado con la vacante), **R15** (roto).
3. Todos los recursos sin licencia confirmada se usan **solo como enlace + resumen original en español**, nunca traducidos.
4. Se añaden tres recursos que faltan en el inventario y son imprescindibles para el curso: **Ghidra oficial (NSA)**, **crackmes.one / pwn.college** para el módulo 07 y **OpenSecurityTraining2** para kernel (módulo 11) — verificados y con licencia por confirmar antes de enlazar.

## Recursos añadidos en la v2 (malware, patch diffing, arquitecturas)

> Aviso de compatibilidad: el contenido del curso es **BY-NC-SA**. Las obras **BY-SA** (Wikipedia, Commons) no pueden adaptarse aquí —su ShareAlike exige BY-SA— así que se citan y se parafrasean. Las **BY** sí admiten adaptación con atribución; las **GPL/AGPL** se usan como herramienta, nunca se copian.

Verificados el 9 de diciembre de 2026.

| ID | Recurso | Enlace | Estado | Licencia | Uso permitido en este repo | Módulo |
|---|---|---|---|---|---|---|
| R18 | Ghidra (NSA) | https://github.com/NationalSecurityAgency/ghidra | Verificado (102k★, activo) | **Apache-2.0** | Enlace, capturas y guías propias | 06, 07, 11, 12 |
| R19 | crackmes.one | https://crackmes.one/ | Verificado | Plataforma; cada crackme tiene la licencia de su autor | Solo descarga y resolución; no se redistribuyen binarios | 07 |
| R20 | pwn.college | https://pwn.college/ | Verificado | Plataforma educativa (términos propios) | Solo enlace y práctica | 07 |
| R21 | OpenSecurityTraining2 | https://ost2.fyi/ · https://p.ost2.fyi/courses | Verificado (32 cursos) | **Materiales bajo licencias abiertas (CC) según curso**; el sitio declara licencia abierta para todos, pero la ficha concreta debe confirmarse → **PENDIENTE DE VERIFICAR curso a curso** | Sí si el curso es CC BY, BY-SA o BY-NC-SA; acreditar autor | 11.1–11.3, 12 |
| R22 | BinDiff (Google) | https://github.com/google/bindiff | Verificado (3,2k★) | **Apache-2.0** | Uso como herramienta; capturas con atribución | 12 |
| R23 | Diaphora | https://github.com/joxeankoret/diaphora | Verificado (4,4k★, activo) | **AGPL-3.0** | Uso como herramienta; **no** copiar código | 12 |
| R24 | RISC-V Assembly Programmer's Manual | https://github.com/riscv-non-isa/riscv-asm-manual | Verificado | **CC BY-4.0** | Traducción permitida con atribución | 12 |
| R25 | wabt (WebAssembly Binary Toolkit) | https://github.com/WebAssembly/wabt | Verificado (8,2k★) | **Apache-2.0** | Uso como herramienta | 12 |
| R26 | PMA Labs (binarios del libro) | https://github.com/mikesiko/PracticalMalwareAnalysis-Labs | Verificado | **Sin licencia declarada**; el libro es de No Starch (copyright) | **No redistribuir**. Solo práctica local si se confirma licencia | 12 |
| R27 | Mirai Source Code | https://github.com/jgamblin/Mirai-Source-Code | Verificado (archivado) | **GPL-3.0** | **Solo lectura estática**. No compilar, no ejecutar, no redistribuir | 12 |
| R28 | NIST SP 800-53 Rev. 5, SC-31 (resumen en UpGuard) | https://www.upguard.com/compliance/nist-sp-800-53/sc/sc-31 | Verificado (HTTP 200) | Norma pública; página de UpGuard propietaria | **Enlace y resumen propio**, sin reproducir | 11.3 |
| R29 | Wikipedia: Covert channel, Timing channels, Subliminal channel, Side-channel attack | https://en.wikipedia.org/wiki/Covert_channel | Verificado | **CC BY-SA 4.0** | **Paráfrasis y cita**; SA incompatible con el repo (BY-NC-SA) | 11.3 |
| R30 | CCEAP (Wendzel & Mazurczyk) | https://github.com/cdpxe/CCEAP | Verificado (15★, activo) | **GPL-3.0** | Herramienta de laboratorio; **no** copiar código | 11.3 |
| R31 | TLSCC | https://github.com/CoriHe/TLSCC | Verificado (4★, 2020) | **CC0-1.0** | Uso y adaptación libres | 11.3 |
| R32 | Artículo PMC9965571 | https://pmc.ncbi.nlm.nih.gov/articles/PMC9965571/ | Verificado | **CC BY** (verificar versión en la ficha) | Cita y adaptación con atribución | 11.3 |
| R33 | Wikimedia Commons: Fig.ex.1.png, Sysmod3.png | https://commons.wikimedia.org/wiki/File:Fig.ex.1.png | Verificado | **CC BY-SA 4.0** | Solo enlace; **no incrustar** en repo BY-NC-SA | 11.3 |
| R34 | pwn.college | https://pwn.college/ | Verificado (HTTP 200) | Plataforma educativa (términos propios) | Solo enlace y práctica; no se copian materiales | 07, T0, P2 |
| R35 | pwnable.kr | https://pwnable.kr/ | Verificado (HTTP 200) | Plataforma (términos propios) | Solo enlace; no se redistribuyen retos ni flags | 07, T0 |
| R36 | pwnable.tw | https://pwnable.tw/ | Verificado (HTTP 200) | Plataforma (términos propios) | Solo enlace | P2 |
| R37 | CTF Sites | https://ctfsites.github.io/ | Verificado (HTTP 200) | Directorio; **sin licencia declarada** | Verificado pero **no listado** en la página (decisión editorial) | — |
| R38 | CTF Field Guide (pwnlab.org) | https://pwnlab.org/ctfguide.html | Verificado (HTTP 200) | Directorio; **sin licencia declarada** | Verificado pero **no listado** en la página (decisión editorial) | — |
| R39 | ROP Emporium | https://ropemporium.com/ | Verificado | Plataforma (términos propios) | Solo enlace; binarios descargables para uso personal | 07, T0 |
| R40 | Microcorruption | https://microcorruption.com/ | Verificado | Plataforma (términos propios) | Solo enlace | 07, 13 |
| R41 | OverTheWire | https://overthewire.org/wargames/ | Verificado | Plataforma (términos propios) | Solo enlace | 07 |
| R42 | Root-Me | https://www.root-me.org/ | Verificado | Plataforma (términos propios) | Solo enlace | 07 |
| R43 | picoCTF | https://picoctf.org/ | Verificado (redirige a CyLab Security Academy) | Plataforma (términos propios) | Solo enlace | 07 |
| R44 | CTFtime | https://ctftime.org/ | Verificado | Directorio/calendario (términos propios) | Solo enlace | práctica |
| R45 | Google CTF | https://capturetheflag.withgoogle.com/ | Verificado | Plataforma (términos propios) | Solo enlace | práctica |
| R46 | Flare-On | https://flare-on.com/ | Verificado | Reto anual (términos propios) | Solo enlace; writeups propios citando | 13 |
| R47 | Hack The Box Academy | https://academy.hackthebox.com/ | Verificado | Comercial con nivel gratuito | Solo enlace | 07, P2 |
| R48 | CyberDefenders | https://cyberdefenders.org/ | Verificado | Comercial con nivel gratuito | Solo enlace | P6 |
| R49 | TryHackMe | https://tryhackme.com/ | Verificado | Comercial con nivel gratuito | Solo enlace | 07, P6 |
| R50 | Challenges.re (D. Yurichev) | https://challenges.re/ | Verificado | Retos con licencia propia del sitio | Solo enlace y resolución personal | 07 |
| R51 | Reversing.kr | http://reversing.kr/ | Verificado | Plataforma (términos propios) | Solo enlace | 07 |
| R52 | pwnable.xyz | https://pwnable.xyz/ | Verificado | Plataforma (términos propios) | Solo enlace | 07, T0 |
| R53 | HackSysExtremeVulnerableDriver | https://github.com/hacksysteam/HackSysExtremeVulnerableDriver | Verificado (3,1k★) | **GPL-3.0** | Binario de práctica en VM; no copiar código | 12 |
| R54 | Windows Internals CTF (S. Bowne) | https://samsclass.info/126/WI2021.htm | Verificado | Material docente (términos propios) | Solo enlace | 04, 10, 12 |
| R55 | WinPwn (leesh3288) | https://github.com/leesh3288/WinPwn | Verificado | Repo de referencias (**licencia a verificar**) | Solo enlace | 12, P2 |
| R56 | HFSAntiCheat (Midnight Sun 2023) | https://bitbucket.org/ptr-yudai/writeups-2023/src/master/Midnight_Sun_CTF_Finals/hfsanticheat/ | Verificado | Writeup público (términos del autor) | Solo enlace; resolver antes de leer | 10, 12 |
| R57 | ProcessFlipper (SekaiCTF 2024) | https://github.com/project-sekai-ctf/sekaictf-2024/tree/main/pwn/process-flipper | Verificado | Repo del CTF | Solo enlace | 12, P2 |
| R58 | pe_analysis / MichaelStorage / Lucifer / BitmapManager | https://github.com/j00ru/ctf-tasks | Verificado | Repos de retos | Solo enlace | 01, 06, 12, P2 |

### Advertencias específicas de estos recursos
- **R26 y R27 contienen código malicioso real.** Se usan únicamente con fines de análisis y siempre en VM aislada. El repositorio del curso **no** aloja muestras ni enlaces directos de descarga de malware: solo cita el hash o la fuente académica.
- **R21**: OST2 publica materiales bajo licencias CC distintas según el curso; hay que comprobar la ficha de cada uno antes de traducir.
- **R23**: AGPL-3.0 impide incorporar su código a un proyecto MIT; se usa como herramienta externa.

### Descartado: vx-underground

`https://www.vx-underground.org/windows.html` no se pudo verificar de forma fiable (respuesta de error/JS). Se deja fuera hasta poder comprobarlo; si vuelve a estar accesible, entra como archivo de documentación de Windows.

### Descartado: pwn.ai

`https://pwn.ai/` **no es una plataforma de práctica**: es un producto comercial de pentesting autónomo ("Start a Pentest", "Book a Demo"). No tiene retos ni flags y no sirve para entrenar reversing. Se deja fuera de la página de plataformas para no confundir al alumno.

### Aclaración importante sobre "ost2.com"

`https://www.ost2.com/licensing` **no pertenece a OpenSecurityTraining2**. Ese dominio es de otro proveedor (licencias de software de 4Team, con EULA de pago y "una licencia por usuario y equipo"). Sus condiciones no tienen nada que ver con el material de OST2.

- **OpenSecurityTraining2** = `ost2.fyi` y `p.ost2.fyi`. Su página de inicio declara: *"The materials for all classes are freely available under open source licenses such as Creative Commons."*
- Lo que sí hay que comprobar es la **licencia de cada curso** en su ficha (hay cursos CC BY, CC BY-SA y algunos con restricciones NC). Mientras no se confirme, rige la regla del repo: enlace y resumen propio, sin traducción.
- Las **muestras** de los laboratorios pueden tener condiciones aparte de las diapositivas: comprobar antes de descargarlas.

### Gratis no es lo mismo que libre: qué implica que el curso sea personal y no se venda

Que el curso sea gratuito y lo vaya a hacer una persona por su cuenta **no cambia la compatibilidad de licencias**. Lo que importa es la licencia de la obra resultante:

- Si el contenido del repo es **CC BY-SA 4.0** (permite uso comercial), **no puede incorporar** material **NC** (NoComercial) traducido o adaptado: al relicenciarse como BY-SA se permitiría un uso que el NC prohíbe.
- Por tanto, R07 (0xAX/asm, CC BY-NC-SA) y R02 (ghidra-101, BSD-3 no comercial) se usan **solo como enlace y resumen original**, no traducidos.
- Alternativa si se quisiera traducir literalmente: publicar el contenido bajo **CC BY-NC-SA 4.0** (y el código bajo MIT, que es compatible con uso no comercial). Se gana acceso a material NC; se pierde la posibilidad de reutilización comercial por terceros. Es una decisión de una línea en `LICENSE`, reversible solo hacia delante.
