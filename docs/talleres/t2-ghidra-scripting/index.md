# T2 — Automatizar Ghidra con scripts

**Nivel:** intermedio · **Duración:** 8 h · **Prerrequisitos:** 06

Ghidra no se defiende de un binario grande, pero sí de la repetición: renombrar cien funciones, extraer imports, comparar dos versiones. Un script de veinte líneas ahorra una tarde y, sobre todo, deja el criterio escrito en código revisable.

## Qué vas a saber hacer

- Ejecutar un script de Ghidra en modo headless sobre un binario.
- Recorrer funciones y símbolos con la API de Python (Jython).
- Renombrar y retipar desde script, con resultados reproducibles.
- Exportar un informe de funciones a JSON para analizarlo fuera.

## Dos formas de ejecutar

- **Dentro de la GUI**: *Window → Script Manager*, crear un script `.py`, ejecutarlo con el binario abierto.
- **Headless**, sin interfaz:

```bash
$GHIDRA_HOME/support/analyzeHeadless /tmp/ghidra_proj curso \
  -import labs/calc/calc -postScript listar.py -deleteProject
```

Headless es lo que se usa en un pipeline: mismo resultado, sin depender de clics.

## Qué se puede tocar

La API expone el programa como grafo: `currentProgram.getFunctionManager()`, `getListing()`, `getSymbolTable()`, `getDataTypeManager()`. Casi todo lo que hace la GUI tiene un método equivalente; lo que no lo tiene se puede hacer con `pcode` o con parcheo de bytes.

## Estructura del taller

1. [Laboratorio](laboratorio.md): tres scripts y su ejecución.
2. Entrega: `scripts/listar.py`, `scripts/renombrar.py`, `scripts/exportar.py` y el JSON resultante.

## Criterio de avance

El script lista las funciones de `calc` sin abrir la GUI, renombra `FUN_00401146` a `suma` y exporta un JSON que otro programa puede leer sin tocar Ghidra.

## Para profundizar

- Ghidra API (Javadoc): https://ghidra.re/ghidra_docs/api/
- Ejemplos oficiales de scripts en el directorio `Ghidra/Features/Base/ghidra_scripts`.
- El módulo 13 usa estos scripts para el análisis de malware a escala.
