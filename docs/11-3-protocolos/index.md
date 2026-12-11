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

Preguntas antes de tocar el payload:

- ¿La longitud incluye la cabecera o solo el payload?
- ¿Little-endian o big-endian?
- ¿Hay mensajes delimitados por `\0`?
- ¿Se agrupan varios mensajes en un mismo TCP segment?
- ¿Hay compresión o cifrado por mensaje?

Variantes frecuentes:

| Estilo | Cómo se reconoce |
|---|---|
| Longitud fija | primer campo de 2/4 bytes que cuadra con el tamaño |
| Delimitado | terminador `\0` o `\r\n` |
| TLV | tipo + longitud + valor, repetido |
| Prefijo de longitud | `varint` al inicio (protobuf) |

## 2. protobuf

Cada campo: `(field_number << 3) | wire_type`.

| wire_type | Tipo | Ejemplo |
|---|---|---|
| 0 | varint | `08 96 01` → campo 1 = 150 |
| 1 | 64 bits | `09` + 8 bytes |
| 2 | length-delimited | `12 03 61 62 63` → campo 2 = "abc" |
| 5 | 32 bits | `0d` + 4 bytes |

```bash
protoc --decode_raw < mensaje.bin
```

Sin `.proto` se ven números y tipos; con él, nombres y enums. Un mensaje protobuf no tiene magic: se reconoce por la coherencia de los tags.

## 3. FlatBuffers

Buffer con vtables y offsets; no hay parseo, se accede por offset. Ventaja: cero copias, ideal para juegos. Desventaja: menos legible a ojo.

Reconocimiento: primer `u32` es el offset a la raíz; ahí hay un `soffset` a la vtable, que contiene tamaños y offsets de campos.

## 4. Capas

Orden habitual: **datos → compresión → cifrado → transporte**.

| Capa | Huella |
|---|---|
| zlib | `78 9c`, `78 da` |
| gzip | `1f 8b` |
| LZ4 | `04 22 4d 18` |
| TLS | `16 03 03` (handshake), `17 03 03` (datos) |
| Protobuf | tags pequeños y longitudes coherentes |

Si parseas protobuf sobre zlib, obtienes basura. **Separa antes de interpretar.**

## 5. Netcode

- **Tick** y **snapshot**: el servidor manda estado a intervalos.
- **Delta**: solo cambios respecto al snapshot anterior.
- **Predicción**: el cliente simula y corrige con reconciliación.
- **Autoridad**: posición, daño y economía se validan en servidor.

Todo lo que el cliente decide sin comprobación es manipulable; ese es el puente con el módulo 09.

Señales de abuso en el protocolo: posiciones que saltan, cadencias imposibles, mensajes fuera de orden, tamaño anómalo.

## 6. Canales encubiertos

El dato no va en el payload, sino en:

- campos no usados (IP ID, TTL, flags TCP),
- **temporización** (intervalos entre paquetes),
- esteganografía LSB en imágenes o audio.

Ejemplo de canal temporal: 0 = 100 ms, 1 = 300 ms. Capacidad ≈ 1 bit por paquete; con 50 paquetes/s, ~6 B/s. Poco, pero suficiente para una clave.

Detección: distribución anómala, no firma. Un TTL que no corresponde a la topología, o intervalos cuantizados, delatan el canal.

```python
# detectar cuantización en intervalos
deltas = [t[i+1]-t[i] for i in range(len(t)-1)]
clusters = {}
for d in deltas: clusters[round(d, -1)] = clusters.get(round(d, -1), 0) + 1
print(clusters)  # dos picos claros => posible canal binario
```

## Laboratorio guiado

1. Cliente/servidor propio en localhost con framing binario; captura y reconstruye el formato.
2. Define el mismo mensaje en protobuf y FlatBuffers; compara `--decode_raw`, tamaño y legibilidad.
3. Añade compresión y cifrado propios; identifica cada capa en la captura.
4. Implementa un canal por temporización entre dos procesos propios y detecta la anomalía.
5. Esteganografía LSB en un PNG propio; mide el histograma antes y después.
6. Añade un checksum al framing y comprueba qué mensajes se descartan.
7. Informe: gramática del protocolo en texto, capas y método de detección.

## Ejercicios

1. ¿Cómo reconoces un mensaje protobuf sin `.proto`?
2. ¿Por qué comprimir antes de cifrar y no al revés?
3. ¿Qué validaría un servidor de un shooter?
4. ¿Qué hace detectable un canal por TTL?
5. ¿Qué límite ético tiene este laboratorio?
6. ¿Por qué un checksum no es autenticación?

### Soluciones

1. Tags pequeños, longitudes coherentes, `--decode_raw` que no falla.
2. El cifrado destruye la redundancia; comprimir después no gana nada.
3. Posición, cadencia, daño, economía y tiempos.
4. Valores que no corresponden a la topología ni al SO.
5. Todo el tráfico es propio y en red aislada.
6. Un checksum detecta errores, no falsificación: se recalcula.

## Autoevaluación

1. **¿Qué es el wire type?** → Tipo de codificación del campo en protobuf.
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
