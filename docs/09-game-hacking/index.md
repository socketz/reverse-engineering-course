# 09 — Game hacking y anti-cheat: fundamentos

**Nivel:** intermedio · **Duración:** 16 h · **Prerrequisitos:** 07

Aquí se cruza la técnica con el contrato. Entender cómo se manipula el estado de un juego es la mitad del trabajo; la otra mitad es saber qué está permitido y qué no. Sin esa frontera, este módulo sería un manual de trampas.

## Objetivos

1. Delimitar modding legítimo, cheating e investigación de seguridad.
2. Explicar la arquitectura de un motor y dónde vive el estado del juego.
3. Describir a alto nivel trainers, speedhacks y editores de memoria.
4. Enumerar las familias de anti-cheat y qué detecta cada una.
5. Documentar el análisis de un juego open source offline.

## 1. La frontera

| Actividad | Situación |
|---|---|
| Modificar tu partida single-player | Legítimo |
| Analizar un juego open source | Legítimo |
| Modificar el estado en una partida online | Fraude y, según jurisdicción, acceso no autorizado |
| Distribuir un cheat | Problema legal añadido |
| Investigar un anti-cheat para mejorar la detección | Legítimo |

El curso practica las tres primeras filas y la última. Las otras dos no se enseñan.

## 2. Dónde vive el estado

- El motor mantiene un **estado** en memoria: posición, vida, munición, inventario.
- Los valores suelen estar en el **heap**, alcanzables por una cadena de punteros desde un offset estático del módulo.
- El **tick** (bucle fijo) actualiza ese estado N veces por segundo; de ahí salen los speedhacks.
- En red, el cliente **predice** y el servidor **valida**. Todo lo que el cliente decide sin validación es manipulable.

## 3. Arquitecturas

| Patrón | Consecuencia para el analista |
|---|---|
| Entidades en array | posiciones contiguas, fácil de recorrer |
| ECS (componentes) | datos por tipo en arrays separados |
| Escena en árbol | punteros padre/hijo; recorrer es más lento |
| Netcode con predicción | estado local y reconciliación con servidor |

## 4. Familias de anti-cheat

| Familia | Qué mira | Debilidad |
|---|---|---|
| Integridad de código | hashes de secciones, `checksum` propio | ofuscación y recompresión |
| Detección de manipulación | debuggers, hooks, handles de escritura, hilos inyectados | falsos positivos con software legítimo |
| Validación en servidor | posiciones, daño, economía | depende del diseño del juego |
| Estadística | ratios imposibles, precisión sobrehumana | necesita datos y tolerancia |
| Kernel-mode | handles, páginas, drivers, hilos ocultos | riesgo, firma, privacidad |

**Regla de oro del diseño:** cuanto más decide el servidor, menos importa lo que haga el cliente.

## 5. Coste y privacidad

Cada capa añade latencia, CPU y falsos positivos. Un anti-cheat que expulsa jugadores legítimos es un fallo de ingeniería, no un éxito de seguridad. Y la telemetría de kernel es dato personal: se recoge lo mínimo, se declara y se protege.

## 6. Linux y Steam Deck

Gran parte del catálogo corre en Linux vía **Proton**, que traduce Win32 a syscalls. Allí el AC convive con Wine, `ptrace_scope` y otro modelo de permisos. Un AC que asume solo Windows deja un agujero en una plataforma con usuarios reales.

## Laboratorio guiado (offline y legal)

1. Instala **AssaultCube** (open source, GPL) en VM-B **sin internet** y configura una partida con bots.
2. Localiza la munición con **Cheat Engine** (o `scanmem` en Linux): búsqueda inicial, cambio, re-búsqueda, dirección estable.
3. Documenta la **cadena de punteros** hasta el módulo base, solo como lectura de memoria.
4. Abre el ejecutable en Ghidra y localiza la función que decrementa la munición; confirma con x64dbg.
5. Informe de 2 páginas: arquitectura, dónde vive el estado, qué se podría manipular y **por qué no se hace online**.
6. Analiza el diseño de un AC open source (R05) y haz la tabla «qué detecta / qué no / falsos positivos».
7. Debate escrito: tres razones por las que la validación en servidor supera a cualquier AC de cliente.

## Ejercicios

1. ¿Por qué una dirección encontrada cambia tras reiniciar?
2. Explica un speedhack basado en el tick y por qué el servidor puede detectarlo.
3. Enumera cuatro señales que un AC de user-mode ve sin kernel.
4. Diferencia modding y cheating con dos ejemplos.
5. ¿Qué política aplicarías a un servidor privado?

### Soluciones

1. ASLR y reasignación del heap: la base cambia.
2. Alterar el delta de tiempo del bucle; el servidor compara tiempos y posiciones.
3. Módulos cargados, integridad de archivos, debugger adjunto, handles abiertos con escritura.
4. Modding: textura propia en single-player. Cheating: vida infinita en online.
5. Reglas claras, sanciones proporcionales, transparencia y apelación.

## Autoevaluación

1. **¿Qué es un multilevel pointer?** → Cadena de offsets desde la base de un módulo hasta el dato.
2. **¿Qué detecta la integridad de código?** → Modificaciones de bytes en secciones ejecutables.
3. **¿Por qué el AC de kernel ve más?** → Ring 0 inspecciona handles, hilos, páginas y drivers.
4. **¿Qué es un falso positivo y por qué importa?** → Detección errónea de un jugador legítimo; destruye confianza.
5. **¿Dónde está el límite ético del módulo?** → Todo lo que afecte a otros jugadores o a servidores ajenos.
6. **¿Qué gana el servidor validando?** → Que el cliente deje de ser autoridad.

## Checklist de dominio

- **Puedo explicar**: estado del juego, familias de AC y el límite legal.
- **Puedo hacer**: localizar y documentar un valor en un juego open source offline.
- **Puedo demostrar**: informe con cadena de punteros y análisis de un AC real.

**Criterio de avance:** informe aprobado con la sección «por qué esto no se aplica a online».

## Tiempo estimado

| Tarea | Horas |
|---|---|
| Frontera legal y arquitectura | 4 |
| Familias de AC | 4 |
| Laboratorio con AssaultCube | 6 |
| Informe | 2 |

## Fuentes

- [R04 dsasmblr/game-hacking](https://github.com/dsasmblr/game-hacking) (Unlicense) — solo secciones conceptuales; sin enlaces a cheats.
- [R05 UltimateAntiCheat](https://github.com/AlSch092/UltimateAntiCheat) (AGPL-3.0) — lectura y resumen; sin copiar código.
- AssaultCube (GPL) y su código fuente.
- Contenido original bajo CC BY-NC-SA 4.0.
