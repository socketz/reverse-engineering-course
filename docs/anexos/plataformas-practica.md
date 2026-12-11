# Plataformas de práctica

El curso da laboratorios guiados, pero ningún laboratorio enseña a **improvisar**. Eso se aprende resolviendo retos que nadie ha preparado para ti, con un flag al final y sin pistas. Estas son las plataformas que merecen la pena, en el orden en que conviene usarlas.

## Regla común

Solo se ataca **lo que la plataforma pone a tu disposición**. Nunca sistemas reales, nunca infraestructura de la propia plataforma, nunca retos de otros resueltos por ti sin citarlos. Y se respetan las normas de cada sitio: algunas prohíben el escaneo automatizado o el DoS, aunque sea "para probar".

## Las que importan

| Plataforma | Qué es | Nivel | Coste | Cuándo |
|---|---|---|---|---|
| [pwn.college](https://pwn.college/) | "Dojo" interactivo con cinturones: de Linux y ensamblador a explotación de kernel | Principiante → avanzado | Gratis, con cuenta | Desde el módulo 07; base para T0 |
| [pwnable.kr](https://pwnable.kr/) | Wargame clásico de binarios, con retos por dificultad ("toddler", "rookie"…) | Principiante → intermedio | Gratis | Tras el módulo 07, en paralelo a T0 |
| [pwnable.tw](https://pwnable.tw/) | Wargame de explotación de binarios, más duro; servicios en Docker antiguos | Intermedio → avanzado | Gratis | En la pista P2 |
| [ctfsites.github.io](https://ctfsites.github.io/) | Directorio de plataformas y CTFs, con categorías | — | Gratis | Para buscar CTF cuando ya sabes lo básico |
| [CTF Field Guide (pwnlab.org)](https://pwnlab.org/ctfguide.html) | Lista curada de sitios de CTF y entrenamiento | — | Gratis | Como índice alternativo al anterior |

### pwn.college

Es la más útil para este curso porque **enseña haciendo**: cada módulo tiene lecturas y retos con verificación automática, y el progreso se mide en cinturones. Cubre desde lo más básico (shell, permisos, ensamblador) hasta explotación de kernel, que es exactamente la progresión de los módulos 02 → T0 → P2.

Cómo usarla: crea cuenta, empieza por el *dojo* de introducción y no saltes al kernel hasta tener claros los retos de memoria. Si un reto te bloquea más de una hora, lee la teoría del módulo correspondiente y vuelve.

### pwnable.kr

Wargame veterano, con acceso por SSH a los retos. Es perfecto para el taller T0 porque los primeros niveles son pequeños, están bien delimitados y obligan a leer ensamblador y a calcular offsets de verdad.

Advertencia práctica: algunos retos son antiguos y dependen de binarios de 32 bits o de configuraciones concretas. Si algo no compila en tu VM, no es tu culpa: documenta el entorno.

### pwnable.tw

Sube el nivel: heap, format strings, protección real y menos pistas. No es para empezar. Encaja en P2, después de haber resuelto varios retos de pwnable.kr y de haber hecho el T0 completo.

## Cómo encajarlas en el curso

| Momento | Plataforma | Objetivo |
|---|---|---|
| Después del módulo 07 | pwn.college (introducción) | soltarse con retos sin guion |
| Durante el taller T0 | pwnable.kr (primeros niveles) | calcular offsets y leer ensamblador |
| Pista P2 | pwnable.tw + pwn.college (memoria/kernel) | heap, mitigaciones, explotación real |
| Cuando ya hay nivel | ctfsites / pwnlab | elegir un CTF y competir |

## Una que no está en la lista, y por qué

**[pwn.ai](https://pwn.ai/)** no es una plataforma de práctica: es un **producto comercial de pentesting autónomo** ("Start a Pentest", "Book a Demo"), orientado a lanzar un agente contra una aplicación propia y recibir un informe. No tiene retos, no tiene flags y no enseña reversing. Incluirla aquí confundiría al alumno.

Si en algún momento interesa el tema, su sitio es un buen ejemplo de cómo se presenta una herramienta ofensiva comercial, y nada más. Para practicar, las de arriba.

## Reglas de etiqueta

1. **No publiques soluciones de retos activos** sin permiso: arruinas el ejercicio a los demás.
2. **No compartas flags**: el flag es la prueba de que lo has hecho tú.
3. **No ataques la infraestructura** de la plataforma (escaneos masivos, fuerza bruta, DoS). Te expulsan y, en algunos países, es delito.
4. **Cita la plataforma** cuando publiques un writeup y respeta su política.
5. Si el reto es de un CTF con reglas propias (equipos, horarios, categorías), esas reglas mandan sobre estas.

## Coste y cuentas

Todas las de la tabla son gratuitas. pwn.college pide cuenta; pwnable.kr y pwnable.tw dan acceso por SSH con registro. No hace falta tarjeta ni suscripción, y si un sitio empieza a pedir pago para lo básico, avísame y lo revisamos.
