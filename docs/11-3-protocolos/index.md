# 11.3 — Protocolos, netcode y canales encubiertos

**Nivel:** avanzado · **Duración:** 7 h · **Prerrequisitos:** 04 y 11.2

Un protocolo binario no se adivina: se delimita. Primero el framing, después las capas, y al final el significado. Y cuando el canal no está en el payload sino en el tiempo o en un campo que nadie mira, aparece el canal encubierto.

## Objetivos

1. Reconstruir el framing de un protocolo binario propio.
2. Leer protobuf y FlatBuffers sin esquema, y con él.
3. Separar compresión, cifrado y codificación en una captura.
4. Explicar la validación en servidor y por qué el cliente no es de fiar.
5. Detectar un canal encubierto simple por análisis de series temporales.

## 1. Framing

Todo protocolo empieza igual:

```
[magic][versión][tipo][longitud][payload][checksum]
```

Sin framing no hay parser. Preguntas que hay que responder antes de tocar el payload:

- ¿La longitud incluye la cabecera o solo el payload?
- ¿Es little-endian o big-endian?
- ¿Hay mensajes sin longitud (delimitados por `\0`)?
- ¿Se agrupan varios mensajes en un mismo paquete TCP?

## 2. protobuf

Los campos se codifican como `(field_number << 3) | wire_type`:

| wire_type | Tipo |
|---|---|
| 0 | varint |
| 1 | 64 bits |
| 2 | length-delimited (string, bytes, mensaje) |
| 5 | 32 bits |

`protoc --decode_raw` muestra la estructura sin `.proto`. Con el esquema, `--decode` da nombres.

## 3. FlatBuffers

Acceso por offset, sin parseo previo: el mensaje es un buffer con vtables y offsets. Ventaja: cero copias, ideal para juegos. Desventaja para el analista: menos legible a ojo y muy dependiente del esquema.

## 4. Capas

Orden habitual: **datos → compresión → cifrado → transporte**. Reconocer cada capa:

| Capa | Huella |
|---|---|
| zlib | `78 9c`, `78 da` |
| LZ4 | `04 22 4d 18` |
| TLS | `16 03 03` (handshake) |
| Protobuf | tags pequeños y longitudes coherentes |

Si intentas parsear protobuf sobre zlib, obtienes basura. Separa antes de interpretar.

## 5. Netcode y validación

- **Tick** y snapshot: el servidor manda estado a intervalos.
- **Predicción** en cliente: se corrige con reconciliación.
- **Autoridad**: posición, daño y economía deben validarse en servidor.
- Todo lo que el cliente decide sin comprobación es manipulable; ese es el puente con el módulo 09.

## 6. Canales encubiertos

El dato no va en el payload, sino en:

- campos no usados (IP ID, TTL, flags),
- **temporización** (intervalos entre paquetes),
- esteganografía LSB en imágenes o audio.

Detección: distribución anómala, no firma. Un canal por TTL se ve como una serie temporal con valores imposibles.

## Laboratorio guiado

1. Cliente/servidor propio en localhost con framing binario; captura con Wireshark y reconstruye el formato.
2. Define el mismo mensaje en protobuf y FlatBuffers; compara `--decode_raw`, tamaño y legibilidad.
3. Añade compresión y cifrado propios; identifica cada capa en la captura.
4. Implementa un canal por temporización entre dos procesos propios y detecta la anomalía con un script.
5. Esteganografía LSB en un PNG propio; mide el histograma antes y después.
6. Informe: gramática del protocolo en texto, capas y método de detección.

## Ejercicios

1. ¿Cómo reconoces un mensaje protobuf sin `.proto`?
2. ¿Por qué comprimir antes de cifrar y no al revés?
3. ¿Qué validaría un servidor de un shooter?
4. ¿Qué hace detectable un canal por TTL?
5. ¿Qué límite ético tiene este laboratorio?

### Soluciones

1. Tags pequeños, longitudes coherentes y `--decode_raw` que no falla.
2. El cifrado destruye la redundancia: comprimir después no gana nada.
3. Posición, cadencia de disparo, daño, economía y tiempos.
4. Valores de TTL que no corresponden a la topología ni al SO.
5. Todo el tráfico es propio y en red aislada; nada de exfiltración real.

## Autoevaluación

1. **¿Qué es el wire type?** → El tipo de codificación del campo en protobuf.
2. **¿FlatBuffers necesita parseo?** → No; acceso directo por offset.
3. **¿Qué capa revela `78 9c`?** → zlib.
4. **¿Por qué el cliente no es de fiar?** → Está en manos del atacante.
5. **¿Cómo se detecta un canal encubierto?** → Por desviación estadística.
6. **¿Qué pasa si el framing está mal?** → Todo el parseo posterior es basura.

## Checklist de dominio

- **Puedo explicar**: framing, protobuf/FlatBuffers, capas y validación.
- **Puedo hacer**: reconstruir un protocolo propio desde una captura.
- **Puedo demostrar**: parser propio y detección de un canal encubierto.

**Criterio de avance:** protocolo propio documentado y parser que lo decodifica desde un pcap.

## Tiempo estimado

| Tarea | Horas |
|---|---|
| Framing y protobuf | 2 |
| Capas y netcode | 2 |
| Laboratorio | 2 |
| Informe | 1 |

## Fuentes

- protobuf (BSD-3), FlatBuffers (Apache-2.0), Wireshark (GPL-2.0).
- [R16 covert channels](https://github.com/cdpxe/Network-Covert-Channels-A-University-level-Course) — **sin licencia**; solo enlace y resumen.
- Contenido original bajo CC BY-NC-SA 4.0.
