# Laboratorios

Convenciones para todos los laboratorios del curso:

- **Una carpeta por módulo**: `labs/02/`, `labs/06/`…
- **Snapshot antes de empezar**. Si algo se rompe, se revierte; no se «arregla».
- **Hash primero**: `sha256sum binario > binario.sha256` antes de tocarlo.
- **Red aislada** en todo lo que ejecute código desconocido.
- **Nada de binarios de terceros** salvo crackmes publicados, CTF, juegos open source o muestras académicas con licencia verificada.
- **Cada lab deja**: comandos exactos, capturas y una nota de qué falló.

## Qué hay aquí

- [El artefacto del curso: calc](calc.md) — el programa que se analiza en todos los módulos, con su código fuente descargable y el script `check.sh` que comprueba las salidas.
- [Laboratorios reales](reales/index.md) — versiones con CVE público (PwnKit, Vulnserver, vsftpd 2.3.4), con reglas de VM y de legalidad.

## Cómo se comprueba un laboratorio

Cada página de laboratorio indica los comandos y la salida esperada. Cuando existe un script de comprobación, se ejecuta desde la carpeta del laboratorio:

```bash
cd labs/calc
./check.sh
```

Si el resultado no coincide, el script muestra la diferencia; no hace falta comparar a ojo.

## Plantillas y práctica extra

Plantillas: [nota de estudio](../anexos/plantillas/nota-estudio.md) y [writeup](../anexos/plantillas/writeup.md).

Cuando un laboratorio se te quede corto: [plataformas de práctica](../anexos/plataformas-practica.md).
