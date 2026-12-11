# Marco legal

> **Aviso:** esto es un resumen divulgativo, no asesoramiento jurídico. Las normas cambian y varían por país. **Verifica el texto vigente** antes de apoyarte en cualquier artículo.

## Por qué importa

El reversing toca tres cuerpos de normas a la vez: **propiedad intelectual**, **acceso no autorizado a sistemas** y **protección de datos**. Una misma acción puede ser legal por una vía e ilegal por otra.

## Unión Europea

- **Directiva 2009/24/CE**, sobre protección jurídica de programas de ordenador. Reconoce actos permitidos al usuario legítimo (copia de seguridad, observación, estudio, prueba de funcionamiento) y regula la **decompilación para interoperabilidad** con condiciones estrictas.
- **RGPD**: la telemetría de un anti-cheat o de un EDR trata datos personales. Recogerla exige base legal, minimización y transparencia. Un anti-cheat mal diseñado puede ser una infracción de protección de datos además de un problema técnico.

## España

- **TRLPI** (Real Decreto Legislativo 1/1996): los programas de ordenador tienen un régimen específico en los artículos 95–104, con límites a los derechos de reproducción y transformación. **Verificar redacción vigente en el BOE.**
- **Derecho de cita** (art. 32): permite incluir fragmentos con fines de análisis o crítica, con atribución y en la medida justificada por el fin. **No** cubre traducir capítulos completos.
- **Código Penal** (arts. 197 y 264 y siguientes): acceso a datos sin autorización y daños informáticos. "Solo miré" no es una defensa.

## Estados Unidos

- **DMCA §1201**: prohíbe eludir medidas tecnológicas de protección. Tiene **exenciones trienales** para investigación de seguridad, que se renuevan y cambian: **verificar la vigente**.
- **CFAA**: acceso no autorizado a sistemas; su interpretación ha variado mucho según el tribunal.

## Contratos: el EULA manda aunque la ley permita

La ley fija mínimos; el contrato puede añadir restricciones. Un EULA puede prohibir el análisis, la ingeniería inversa o la publicación de resultados incluso donde la ley lo toleraría. En la práctica, lo que se litiga es el contrato.

## Cómo se traduce esto al curso

| Actividad | Base legal | Condición |
|---|---|---|
| Analizar un binario propio | Ninguna necesaria | Es tuyo |
| Crackmes y CTF | Autorización del autor y del organizador | Respetar sus reglas |
| Juego open source en local | Licencia del proyecto (GPL, MIT…) | Cumplir la licencia |
| Patch diffing de parches públicos | Acceso legítimo a los binarios | No explotar sistemas ajenos |
| Muestra académica de malware | Licencia del curso que la publica | VM aislada, no redistribuir |
| Anti-cheat en producción | **Sin base legal** | No se hace |

## Buenas prácticas que te protegen

1. **Permiso por escrito** antes de tocar nada que no sea tuyo; guárdalo.
2. **Registro de actuaciones**: qué hiciste, cuándo, con qué autorización.
3. **Datos mínimos**: si encuentras datos personales, no los copias ni los publicas.
4. **Divulgación coordinada**: avisa al fabricante antes de publicar.
5. **Nada de producción**: el laboratorio es una VM, no el portátil de otra persona.

## Recursos para verificar

- Texto consolidado del TRLPI en el BOE.
- Directiva 2009/24/CE en EUR-Lex.
- Exenciones del DMCA §1201 en la web de la Copyright Office.
- `security.txt` del producto que vayas a analizar, para el canal de contacto.
