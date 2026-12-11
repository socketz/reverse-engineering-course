# Capstone — Análisis completo de un binario

**Nivel:** avanzado · **Duración:** 40 h · **Prerrequisitos:** 13

Es la prueba final y la pieza central del portafolio: tomar un binario desconocido, caracterizarlo, reconstruir su lógica, verificarla y documentarla de forma que otra persona pueda reproducirla sin hablar contigo.

## Objetivo

Demostrar que puedes hacer el trabajo de un reverse engineer senior: método, evidencia y criterio.

## Alcance (elige una vía)

1. Un **crackme** de crackmes.one de dificultad 3 o superior.
2. Un reto de **picoctf** o **pwn.college** de categoría reversing.
3. Un **binario propio** compilado con ofuscación y empaquetado.
4. Un **informe de malware** sobre una muestra académica autorizada (PMA/OST2), con IOCs, YARA y ATT&CK.
5. Un **patch diffing** de un CVE público en un proyecto open source, con causa raíz y sin exploit.

## Restricciones

- Prohibido el software comercial, los anti-cheats en producción y cualquier sistema de terceros.
- El binario será **PE (Windows) o ELF (Linux)**; si es de terceros, se cita fuente, hash y licencia.
- Todo el análisis en VM con red aislada y snapshot previo.
- Nada de muestras reales sin licencia confirmada: se sustituyen por binarios simulados.

## Entregables (8–12 páginas + anexos)

1. **Ficha de triaje**: SHA-256, tamaño, arquitectura, compilador probable, entropía, secciones, imports.
2. **Mapa estático**: funciones, grafo de llamadas, cadenas, hipótesis.
3. **Análisis dinámico**: breakpoints, trazas, capturas y discrepancias con lo estático.
4. **Reconstrucción**: pseudocódigo C del núcleo y diagrama de flujo en texto.
5. **Resultado**, según la vía: clave + keygen validado / informe de malware con YARA validada / diff con causa raíz.
6. **Automatización**: un script (Ghidra headless, Unicorn o Python) que reproduzca parte del análisis.
7. **Limitaciones y trabajo futuro**.
8. **Declaración ética y de licencias**.
9. **Anexos**: logs, hashes, comandos exactos.

## Rúbrica (100 puntos)

| Criterio | Puntos |
|---|---|
| Triaje completo y correcto | 15 |
| Metodología y evidencia | 20 |
| Reconstrucción lógica / causa raíz | 25 |
| Artefacto funcional (keygen, YARA, diff) | 20 |
| Automatización reproducible | 10 |
| Documentación y claridad | 10 |

**Aprueba con 80**, y con una condición extra: un tercero debe poder reproducirlo siguiendo solo el informe.

## Plan de trabajo (40 h)

| Fase | Horas | Salida |
|---|---|---|
| Elección y triaje | 4 | Ficha de triaje |
| Estático | 12 | Mapa y primeras hipótesis |
| Dinámico | 8 | Confirmación o refutación |
| Reconstrucción | 8 | Pseudocódigo propio |
| Artefacto y automatización | 5 | Script + keygen/YARA/diff |
| Informe y defensa | 3 | Documento final |

## Defensa oral (15 min, grabada)

1. Qué hace el binario y cómo lo supiste (2 min).
2. Dónde estaba la decisión y cómo la encontraste (4 min).
3. Qué falló y qué harías distinto (3 min).
4. Limitaciones y trabajo futuro (3 min).
5. Preguntas (3 min).

Se evalúa la claridad, no la elocuencia: si no puedes explicar el hallazgo en cinco minutos, no lo has entendido.

## Errores que suspenden

- Solución correcta sin evidencia reproducible.
- Capturas sin direcciones ni hashes.
- «Lo saqué con una herramienta» sin explicar qué hizo la herramienta.
- Copiar un writeup ajeno sin citarlo (y sin licencia).
- Tocar sistemas de terceros o muestras no autorizadas.

## Después del capstone

El informe, el exploit del T0 y los tres writeups del módulo 07 forman el portafolio mínimo. Con las pistas se añaden evaluación de AC, desempaquetado, driver, malware y patch diffing: exactamente lo que se enseña en una entrevista senior.

## Fuentes

- Plantilla: [writeup](../anexos/plantillas/writeup.md).
- Rúbrica basada en los criterios del curso; contenido original bajo CC BY-NC-SA 4.0.
