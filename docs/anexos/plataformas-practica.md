# Plataformas de práctica

El curso da laboratorios guiados, pero ningún laboratorio enseña a **improvisar**. Eso se aprende resolviendo retos que nadie ha preparado para ti, con un flag al final y sin pistas. Esta es la selección que de verdad aporta a un curso de reversing: no todo lo que existe, sino lo que encaja con cada fase.

## Regla común

Solo se ataca **lo que la plataforma pone a tu disposición**. Nunca sistemas reales, nunca la infraestructura del sitio, nunca retos resueltos por otro sin citarlo. Cada plataforma tiene sus normas: algunas prohíben el escaneo automatizado o el DoS, aunque sea "para probar".

## Para empezar: retos guiados

| Plataforma | Qué entrena | Nivel | Coste |
|---|---|---|---|
| [pwn.college](https://pwn.college/) | Dojo con cinturones: Linux, ensamblador, memoria, kernel | Principiante → avanzado | Gratis con cuenta |
| [ROP Emporium](https://ropemporium.com/) | ROP desde cero, con binarios descargables y guía | Principiante → intermedio | Gratis |
| [Microcorruption](https://microcorruption.com/) | Reversing de firmware y explotación embebida en el navegador | Principiante → intermedio | Gratis |
| [OverTheWire](https://overthewire.org/wargames/) | Wargames de shell y binarios (Narnia, Behemoth) | Principiante | Gratis |
| [picoCTF](https://picoctf.org/) | Retos de iniciación, con categoría de reversing | Principiante | Gratis (archivo) |
| [Root-Me](https://www.root-me.org/) | Retos por categoría, con validación y puntuación | Principiante → avanzado | Gratis, con cuenta |

**Cómo usarlas sin perder el tiempo:** pwn.college para la base y la constancia; ROP Emporium cuando el taller T0 llegue a ROP; Microcorruption si te interesa firmware y arquitecturas raras; OverTheWire para soltura con la shell y los binarios de sistema.

## Wargames de binarios

| Plataforma | Qué entrena | Nivel |
|---|---|---|
| [pwnable.kr](https://pwnable.kr/) | Retos clásicos por dificultad, acceso por SSH | Principiante → intermedio |
| [pwnable.tw](https://pwnable.tw/) | Explotación real: heap, format strings, mitigaciones | Intermedio → avanzado |
| [pwnable.xyz](https://pwnable.xyz/) | Pwnables para principiantes, con binarios pequeños | Principiante |
| [pwn.college](https://pwn.college/) (módulos de memoria) | Explotación con verificación automática | Avanzado |

Estos son los que encajan con el **taller T0** y con la **pista P2**. Los retos de pwnable.kr son antiguos: si algo no compila en tu VM, documenta el entorno en vez de pelearte con él.

## Reversing puro (sin explotar)

| Plataforma | Qué entrena | Nivel |
|---|---|---|
| [crackmes.one](https://crackmes.one/) | Crackmes de dificultad variable, con licencia por autor | Principiante → avanzado |
| [Flare-On](https://flare-on.com/) | Reto anual de reversing de Mandiant/Google, con retos de malware y ofuscación | Avanzado |
| [Challenges.re](https://challenges.re/) | Retos de reversing de Dennis Yurichev, de triviales a muy duros | Intermedio → avanzado |
| [Reversing.kr](http://reversing.kr/) | Cracking y reversing clásico, por entornos | Intermedio |
| [Hack The Box Academy](https://academy.hackthebox.com/) | Rutas guiadas con módulos de reversing y análisis | Intermedio → avanzado |
| [pwn.college](https://pwn.college/) (módulos de RE) | Retos de desensamblado y análisis | Intermedio |

Flare-On es el examen informal del módulo 13: retos de un mes, dificultad creciente y writeups públicos al terminar. No hace falta terminarlo; llegar al reto 5 ya dice mucho.

## Competir

| Recurso | Para qué |
|---|---|
| [CTFtime](https://ctftime.org/) | Calendario mundial de CTFs, con puntuación y archivo de retos |
| [Google CTF](https://capturetheflag.withgoogle.com/) | CTF de alto nivel, con categoría de reversing y pwn |
| DEF CON CTF quals | El circuito más duro; solo cuando lo anterior se quede corto |

**Aviso realista**: muchos dominios de CTF caducan o cambian de dueño. Durante la preparación de esta página, un CTF universitario conocido había pasado a ser una web de apuestas y otro tenía el certificado caducado. Por eso aquí solo se listan los que responden hoy; si alguno deja de funcionar, abre un issue.

## Blue team y malware

El curso también cubre análisis de malware y DFIR, así que dos plataformas defensivas tienen sentido:

| Plataforma | Qué entrena | Nivel |
|---|---|---|
| [CyberDefenders](https://cyberdefenders.org/) | Retos de análisis forense y triaje de incidentes | Intermedio |
| [TryHackMe](https://tryhackme.com/) | Rutas guiadas de fundamentos, malware y SOC | Principiante → intermedio |

## Windows: internals y explotación

El curso es Windows-first en varios módulos, así que conviene practicar ahí también. Estos recursos son específicos de Windows y encajan en 04, 10, 12 y P2.

### Para aprender

| Recurso | Qué aporta | Nivel |
|---|---|---|
| [Windows Internals CTF](https://samsclass.info/126/WI2021.htm) | Laboratorios y retos de internals de Windows (procesos, memoria, objetos), con material docente | Intermedio |
| [WinPwn](https://github.com/leesh3288/WinPwn) | Seminario y referencias de explotación en Windows: heap, kernel, mitigaciones | Avanzado |

### Retos concretos (repos públicos)

| Reto | Tema | Dónde encaja |
|---|---|---|
| [HFSAntiCheat](https://bitbucket.org/ptr-yudai/writeups-2023/src/master/Midnight_Sun_CTF_Finals/hfsanticheat/) | Kernel + anti-cheat: el caso más cercano a este curso | 10, 12 |
| [ProcessFlipper](https://github.com/project-sekai-ctf/sekaictf-2024/tree/main/pwn/process-flipper) | Kernel, manipulación de procesos | 12, P2 |
| [pe_analysis](https://github.com/epicleet/write-ups/tree/master/2021/Pwn2Win/pwn-pe_analysis/deploy) | Formato PE, análisis de binario | 01, 06 |
| [MichaelStorage](https://github.com/scwuaptx/CTF/tree/master/2020-writeup/hitcon/MichaelStorage) | Segment heap en modo usuario | P2 |
| [Lucifer](https://github.com/scwuaptx/CTF/tree/master/2020-writeup/hitcon/lucifer) | Segment heap en kernel | 12, P2 |
| [BitmapManager](https://github.com/j00ru/ctf-tasks/tree/master/Dragon%20CTF%202020/BitmapManager) | Kernel, gestión de objetos | 12 |

**Cómo usarlos**: clona el reto, lee el enunciado y intenta resolverlo **antes** de abrir el writeup. Los writeups enlazados están para después, no para empezar. Todo en VM con snapshot: son binarios y drivers reales, no juguetes.

## Qué usar en cada momento

| Momento del curso | Plataforma | Objetivo |
|---|---|---|
| Después del módulo 07 | pwn.college + picoCTF | soltarse con retos sin guion |
| Taller T0 | ROP Emporium + pwnable.kr | offsets, ROP y lectura de ensamblador |
| Pista P2 | pwnable.tw + pwn.college (memoria/kernel) | heap, mitigaciones, explotación real |
| Módulos 10 y 12 | Windows Internals CTF + HFSAntiCheat | telemetría, kernel y anti-cheat en Windows |
| Módulo 13 | crackmes.one + Flare-On | reversing puro y ofuscación |
| Pista P6 | CyberDefenders | forense y respuesta |
| Cuando ya hay nivel | CTFtime + Google CTF | competir y medirse |

## Reglas de etiqueta

1. **No publiques soluciones de retos activos** sin permiso: arruinas el ejercicio a los demás.
2. **No compartas flags**: el flag es la prueba de que lo has hecho tú.
3. **No ataques la infraestructura** de la plataforma (escaneos masivos, fuerza bruta, DoS).
4. **Cita la plataforma** cuando publiques un writeup y respeta su política.
5. Si el reto pertenece a un CTF con reglas propias (equipos, horarios, categorías), esas reglas mandan.

## Una que no está, y por qué

**[pwn.ai](https://pwn.ai/)** no es una plataforma de práctica: es un producto comercial de pentesting autónomo ("Start a Pentest", "Book a Demo"), sin retos ni flags. No enseña reversing y no ayuda a prepararse; se queda fuera.

## Coste

Todas las de las tablas son gratuitas o tienen nivel gratuito suficiente. pwn.college, Root-Me y HTB Academy piden cuenta; pwnable.kr y pwnable.tw dan acceso por SSH con registro. Ninguna requiere tarjeta para lo básico.
