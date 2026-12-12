# Estructura de las lecciones

El curso adopta la organización de Low Level Academy (https://lowlevel.academy/) en lo que aporta: objetivos explícitos, requisitos previos declarados, lecciones cortas con comandos y salida real, y laboratorios que se pueden comprobar. Lo que no se copia es su terminal en el navegador; aquí el lector ejecuta en su máquina y valida con un script.

## Tres tipos de lección

| Tipo | Qué es | Cómo se comprueba |
|---|---|---|
| Lección de texto | Explicación con comandos y su salida real, paso a paso | El lector compara su salida con la publicada |
| Laboratorio | Una tarea concreta sobre el artefacto del curso | `./check.sh` y comparación con la salida esperada |
| Proyecto | Varias lecciones combinadas, con entrega escrita | Rúbrica del módulo o del capstone |

## Reglas de progresión

Cada módulo declara sus requisitos al principio y no los salta. Un módulo no usa una herramienta que no se haya presentado antes, ni una convención que no se haya explicado. Si algo depende de un módulo anterior, se enlaza en «Para profundizar», no se da por sabido.

Cada lección termina en algo que el lector sabe hacer y puede demostrar con un comando. Si no se puede demostrar, no es una lección: es una introducción.

## El laboratorio comprobable

`labs/calc/check.sh` ejecuta los binarios del curso y compara con la salida esperada:

```bash
cd labs/calc
./check.sh
```

**Qué deberías ver.**

```text
OK calc 5
OK insn
OK control
OK args
OK frame
OK patterns
OK ejercicios
OK probe (cero extendido)
OK conv32 (cdecl)
9 comprobaciones, 0 fallos
```

El script está en [assets/codigo/check.sh](../assets/codigo/check.sh) y se puede adaptar: cada módulo añade sus propias comprobaciones cuando incorpora un binario nuevo. No sustituye a entender la salida; sirve para detectar que el entorno está bien antes de empezar a analizar.

## Qué se toma de Low Level Academy y qué no

Se toma la claridad de los objetivos («qué sabrás hacer»), la secuencia estricta de dependencias, el uso de salidas reales y la idea de que cada laboratorio tenga una comprobación. También la costumbre de decir los requisitos previos sin rodeos, aunque eso implique remitir a otro curso.

No se copia el contenido —tiene su propia licencia y su propio enfoque— ni se promete un terminal en el navegador, que aquí no existe. Tampoco se copian sus ejercicios: los de este curso salen del artefacto `calc` y de binarios propios.

## Cómo se aplica a los módulos pendientes

Cada módulo que se escriba a partir de ahora debe incluir, en su portada: objetivos, requisitos, mapa de lecciones con duración y una comprobación final. Y cada lección de concepto debe terminar con un laboratorio verificable, no con un resumen.

## Para profundizar

- Low Level Academy: https://lowlevel.academy/
- [Plan de implementación](plan-de-implementacion.md) para ver qué módulos están hechos.
