# T3 — El informe técnico

**Nivel:** intermedio · **Duración:** 6 h · **Prerrequisitos:** 07

Un análisis que no se puede reproducir no vale nada. El informe es la prueba de que el trabajo existió: qué binario, con qué herramientas, en qué orden, con qué resultado y con qué límites. Este taller convierte un análisis en un documento que otra persona puede repetir sin preguntarte nada.

## Qué vas a saber hacer

- Estructurar un informe técnico para dos audiencias: ingeniería y dirección.
- Citar evidencia con hashes, comandos y capturas reproducibles.
- Separar hechos de hipótesis.
- Escribir un resumen ejecutivo de diez líneas que no exagere.

## La regla de la reproducibilidad

Cada afirmación del informe debe poder comprobarse con un comando. Si dice «la función compara la entrada con una cadena», el informe incluye el listado y la dirección; si dice «el binario está empaquetado», incluye la entropía por sección y la herramienta usada.

## Estructura mínima

1. **Identificación**: nombre, hash SHA-256, tamaño, formato, arquitectura.
2. **Resumen ejecutivo**: qué hace, qué riesgo tiene, qué se recomienda. Sin jerga.
3. **Metodología**: herramientas, versiones, VM, orden de los pasos.
4. **Análisis**: estático, dinámico, hallazgos con evidencia.
5. **Conclusiones y límites**: qué no se ha podido determinar.
6. **Anexos**: comandos, listados, hashes.

## Estructura del taller

1. [Laboratorio](laboratorio.md): informe de cuatro páginas sobre un parche en `calc`.
2. Entrega: `informe.md` y los anexos.

## Criterio de avance

Otra persona coge el informe, ejecuta los comandos del anexo y llega al mismo resultado sin hablar contigo.

## Para profundizar

- Plantilla de writeup del curso: `docs/anexos/plantillas/writeup.md`.
- Módulo 13, donde el informe es la entrega principal del capstone.
