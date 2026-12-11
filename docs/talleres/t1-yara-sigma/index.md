# T1 — Detección con YARA y Sigma

**Nivel:** intermedio · **Duración:** 8 h · **Prerrequisitos:** 07, 13

Un detector sirve para dos cosas: encontrar lo que ya conoces y describir lo que aún no sabes explicar. YARA trabaja sobre ficheros y memoria; Sigma, sobre eventos. Este taller construye reglas para el artefacto del curso y las prueba contra un falso positivo, que es donde casi todas las reglas mueren.

## Qué vas a saber hacer

- Escribir una regla YARA con cadenas, condición y metadatos.
- Reducir falsos positivos con condiciones de contexto (tamaño, sección, imports).
- Convertir una regla YARA en una regla Sigma para eventos de proceso.
- Documentar una detección con su alcance y sus límites.

## Por qué dos lenguajes

YARA describe **contenido**: bytes, cadenas, estructuras dentro de un fichero. Sigma describe **comportamiento** observado en un log: qué proceso se creó, con qué línea de comandos, desde qué padre. Una regla YARA detecta el binario; una Sigma detecta su ejecución. Una detección madura suele tener las dos.

## Material del taller

- `labs/calc/calc`, recompilado sin símbolos: `strip -s calc -o calc.stripped`.
- Un binario benigno del sistema para probar falsos positivos (`/usr/bin/ls`).
- YARA 4.x y `sigma-cli`, instalados en la VM del lector.

## Estructura del taller

1. [Laboratorio](laboratorio.md): reglas, pruebas y validación.
2. Entrega: `reglas/calc.yar`, `reglas/proceso.yml` y un informe de 300 palabras con alcance y falsos positivos.

## Criterio de avance

La regla YARA detecta `calc.stripped` y no dispara sobre `ls`; la regla Sigma detecta la ejecución de `calc` con argumento numérico y no la de `ls`.

## Para profundizar

- Documentación de YARA: https://yara.readthedocs.io/
- Especificación de Sigma: https://sigmahq.io/docs/
- El módulo 10 usa estas reglas como parte de la telemetría.
