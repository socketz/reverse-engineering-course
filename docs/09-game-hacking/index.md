# 09 — Game hacking y anti-cheat: fundamentos

**Nivel:** intermedio · **Duración:** 16 h · **Prerrequisitos:** 07

Aquí se cruza la técnica con el contrato. Entender cómo se manipula el estado de un juego es la mitad del trabajo; la otra mitad es saber qué está permitido y qué no. Sin esa frontera, este módulo sería un manual de trampas.

## Páginas del módulo

- [01 · La frontera](01-frontera-legal.md) — **disponible**: modding, cheating e investigación; laboratorio.
- [02 · Estado en memoria](02-estado-en-memoria.md) — **disponible**: gdb, `/proc/<pid>/mem` y candidatos.
- [03 · Trainer](03-trainer-lectura-escritura.md) — **disponible**: `fork`, `maps`, `mem` y escritura.
- [04 · Detecciones](04-detecciones.md) — **disponible**: integridad, rango y servidor.
- [05 · Ejercicios](05-ejercicios.md) — **disponible**: cinco cuentas sobre el trainer.

## Objetivos

1. Delimitar modding legítimo, cheating e investigación de seguridad.
2. Explicar la arquitectura de un motor y dónde vive el estado del juego.
3. Describir a alto nivel trainers, speedhacks y editores de memoria.
4. Enumerar las familias de anti-cheat y qué detecta cada una.
5. Documentar el análisis de un juego open source offline.

## 1. La frontera, con ejemplos

| Actividad | Situación | Por qué |
|---|---|---|
| Modificar tu partida single-player | Legítimo | No afecta a nadie más |
| Analizar un juego open source | Legítimo | Licencia y código disponible |
| Cambiar una textura en un juego propio | Legítimo | Modding |
| Modificar estado en una partida online | Fraude | Afecta a otros jugadores |
| Distribuir un cheat | Problema legal añadido | Facilita el fraude a escala |
| Investigar un anti-cheat para mejorar detección | Legítimo | Es el trabajo del defensor |

La diferencia no es la técnica —leer memoria es leer memoria— sino **el objetivo y el permiso**. Un `WriteProcessMemory` contra tu propio proceso es un ejercicio; contra el proceso de otro, en una partida online, es otra cosa.

## 2. Dónde vive el estado del juego

### Memoria

Un motor mantiene el estado en el **heap**, en estructuras que se repiten por entidad:

```c
struct Entidad {
    float  pos[3];       // 0x00
    float  vel[3];       // 0x0C
    int    vida;         // 0x18
    int    municion;     // 0x1C
    char   nombre[32];   // 0x20
};
```

Los campos se acceden por offset constante (`[rax+0x18]`). Ese offset es la mitad del trabajo: la otra mitad es encontrar el puntero a la entidad.

### Cadenas de punteros

Un valor rara vez está en una dirección estática. Está en `módulo + 0x1A2B3C` → `+0x10` → `+0x28` → valor. Al reiniciar, ASLR mueve la base y el heap; por eso la dirección "cambia sola". La cadena de **offsets** se mantiene.

Herramientas: *pointer scan* de Cheat Engine, o búsqueda manual en x64dbg con `Find references`.

### Tick y tiempo

El bucle principal ejecuta `update(dt)` con un delta fijo o variable. Un speedhack multiplica ese `dt`, o acelera el reloj del que depende. En red, el servidor puede comparar tiempo de simulación con tiempo real y detectar la deriva.

## 3. Cómo se manipula (concepto, no receta)

| Técnica | Idea | Por qué se detecta |
|---|---|---|
| Trainer | escribe valores en memoria | patrón de escritura y valores imposibles |
| Speedhack | altera el delta de tiempo | deriva temporal respecto al servidor |
| Aimbot | calcula ángulo a un objetivo | precisión y tiempos de reacción sobrehumanos |
| Wallhack | lee datos de entidades no visibles | el cliente recibe información que no debería |
| Macro | automatiza input | cadencia perfecta y repetitiva |
| Save editing | modifica partidas guardadas | checksums y coherencia de progresión |

El wallhack es el más interesante para el defensor: revela un **fallo de diseño** (enviar al cliente datos que no necesita ver), no solo una manipulación local.

## 4. Arquitecturas de motor y su efecto

| Patrón | Cómo se ve en memoria | Consecuencia |
|---|---|---|
| Array de entidades | structs contiguos, mismo tamaño | recorrer es trivial |
| ECS | arrays paralelos por componente | recorrer requiere dos índices |
| Árbol de escena | punteros padre/hijo | recorrido más caro |
| Pool con handles | índice + generación | un handle obsoleto se detecta |

Los motores con handles generacionales complican el "pointer scan" y, de paso, hacen más robusto el juego frente a mods accidentales.

## 5. Familias de anti-cheat

| Familia | Señales | Coste |
|---|---|---|
| Integridad de código | hash de `.text`, checksums propios, comparación con imagen en disco | medio |
| Integridad de datos | validación de structs, rangos, coherencia | alto (diseño) |
| Detección de manipulación | debugger, hooks, handles con escritura, hilos inyectados | medio, falsos positivos |
| Validación en servidor | posición, daño, economía, cadencia | alto (infraestructura) |
| Estadística | ratios, precisión, tiempos | medio, necesita datos |
| Kernel-mode | handles, páginas, drivers, hilos ocultos | alto y con riesgo |

**Regla de diseño:** cuanto más decide el servidor, menos importa lo que haga el cliente. Un juego con autoridad de servidor y predicción validada es caro de trucar; uno que confía en el cliente, no.

## 6. El coste de un anti-cheat

- **Rendimiento**: cada escaneo compite con el juego. 3 ms cada 30 s es aceptable; 20 ms cada segundo, no.
- **Falsos positivos**: un jugador legítimo expulsado es peor que diez tramposos sin detectar, en términos de confianza.
- **Soporte**: cada detección genera apelaciones.
- **Privacidad**: la telemetría de kernel es dato personal; hay que declararla, minimizarla y protegerla.
- **Superficie de ataque**: un AC con un bug es una escalada de privilegios instalada a propósito.

## 7. Linux y Steam Deck

Gran parte del catálogo corre en Linux vía **Proton**, que traduce Win32 a syscalls. Allí el AC convive con Wine, con `ptrace_scope` y con otro modelo de permisos. VAC y EAC tienen variantes Linux; un AC que asume solo Windows deja fuera una plataforma con usuarios reales.

## Laboratorio guiado (offline y legal)

1. Instala **AssaultCube** (open source, GPL) en VM-B **sin internet**; configura una partida con bots.
2. Localiza la munición con **Cheat Engine**: búsqueda del valor, cambio, re-búsqueda, dirección estable.
3. Haz un **pointer scan** y documenta la cadena hasta la base del módulo.
4. Reinicia el juego y comprueba que la cadena sigue válida; explica por qué.
5. Abre el ejecutable en Ghidra, localiza la función que decrementa la munición y confírmala en x64dbg.
6. Repite en Linux con `scanmem` sobre el binario nativo y compara `/proc/<pid>/maps` con Process Explorer.
7. Analiza el diseño de un AC open source (R05) y rellena la tabla «qué detecta / qué no / falsos positivos».
8. Informe de 2–3 páginas: arquitectura, estado, qué se podría manipular y **por qué no se hace online**.

> Todo el laboratorio es single-player y offline sobre un juego libre. No se conecta a servidores, no se distribuye nada y no se modifica el cliente de nadie.

## Laboratorio 2 — Del hallazgo a la detección

1. Coge la cadena de punteros del laboratorio anterior y responde: ¿qué **señal** produce esa manipulación?
2. Propón tres detecciones, una por familia:
   - integridad (hash de `.text` antes/después);
   - servidor (validación de un valor que el cliente no debería decidir);
   - estadística (distribución de valores imposibles).
3. Implementa la más barata: un script que compare el hash de la sección `.text` con el esperado y registre el resultado.
4. Evalúa su coste: tiempo de ejecución y falsos positivos sobre el juego recién instalado.
5. Escribe la conclusión: ¿qué detección aporta más por euro invertido?

**Entregable:** tabla de tres detecciones con coste, cobertura y FP estimados, y el script de integridad funcionando.

## Ejercicios

1. ¿Por qué una dirección encontrada cambia tras reiniciar, pero la cadena de offsets no?
2. Explica un speedhack basado en el tick y cómo lo detectaría el servidor.
3. Enumera cuatro señales que un AC de user-mode ve sin kernel.
4. Diferencia modding y cheating con dos ejemplos y su impacto.
5. ¿Qué política aplicarías a un servidor privado?
6. ¿Por qué un wallhack es un fallo de diseño y no solo una trampa?

### Soluciones

1. ASLR y reasignación del heap cambian la base; los offsets dentro de las estructuras son constantes.
2. Multiplicar `dt` acelera la simulación; el servidor compara tiempo simulado con tiempo real y posiciones.
3. Módulos cargados, hashes de archivos, debugger adjunto, handles abiertos con permiso de escritura.
4. Modding: textura propia en single-player. Cheating: vida infinita en online. El segundo afecta a terceros.
5. Reglas claras, sanciones proporcionales, transparencia y derecho de apelación.
6. Porque el cliente recibe datos de entidades que no debería poder ver; el fallo está en el protocolo.

## Autoevaluación

1. **¿Qué es un multilevel pointer?** → Cadena de offsets desde la base del módulo hasta el dato.
2. **¿Qué detecta la integridad de código?** → Modificaciones de bytes en secciones ejecutables.
3. **¿Por qué el AC de kernel ve más?** → Ring 0 inspecciona handles, hilos, páginas y drivers.
4. **¿Qué es un falso positivo y por qué importa?** → Detección errónea de un jugador legítimo; destruye confianza.
5. **¿Dónde está el límite ético del módulo?** → Todo lo que afecte a otros jugadores o a servidores ajenos.
6. **¿Qué gana el servidor validando?** → Que el cliente deje de ser autoridad.

## Checklist de dominio

- **Puedo explicar**: estado del juego, familias de AC y el límite legal.
- **Puedo hacer**: localizar y documentar un valor en un juego open source offline.
- **Puedo demostrar**: informe con cadena de punteros, evidencia y sección legal.

**Criterio de avance:** informe aprobado con la sección «por qué esto no se aplica a online».

## Tiempo estimado

| Tarea | Horas |
|---|---|
| Frontera legal y arquitectura | 4 |
| Familias de AC y coste | 4 |
| Laboratorio con AssaultCube | 6 |
| Informe | 2 |

## Fuentes

- [R04 dsasmblr/game-hacking](https://github.com/dsasmblr/game-hacking) (Unlicense) — solo secciones conceptuales; sin enlaces a cheats.
- [R05 UltimateAntiCheat](https://github.com/AlSch092/UltimateAntiCheat) (AGPL-3.0) — lectura y resumen; sin copiar código.
- AssaultCube (GPL) y su código fuente.
- Contenido original bajo CC BY-NC-SA 4.0.
