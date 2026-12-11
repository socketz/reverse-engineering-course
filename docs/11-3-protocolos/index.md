# 11.3 — Protocolos, netcode y canales encubiertos

**Nivel:** avanzado · **Duración:** 7 h (+4 h de laboratorio opcional) · **Prerrequisitos:** 04 y 11.2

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

### 6.1 Qué es un canal encubierto

Un **canal encubierto** es una vía de comunicación que usa mecanismos del sistema no previstos para transmitir datos, de forma que los controles de acceso y la monitorización normal no lo ven. La formulación clásica es de Lampson (1973) y la recoge la literatura de seguridad desde entonces: el canal existe porque un recurso compartido (un campo, un contador, un tiempo) puede modificarse y observarse.

Conviene separar cuatro cosas que se confunden a menudo:

| Concepto | Qué oculta | Ejemplo |
|---|---|---|
| **Canal encubierto** | que existe comunicación | bits en el TTL o en los tiempos entre paquetes |
| **Esteganografía** | el mensaje dentro de un objeto | LSB en una imagen |
| **Canal lateral** | nada: es una fuga involuntaria | tiempo de respuesta según la clave |
| **Canal subliminal** | el mensaje dentro de un objeto firmado | bits escondidos en una firma digital |

La diferencia importa para el analista: un canal encubierto se **detecta por estadística del tráfico**; un canal lateral, por **variación de una medida física o temporal**; una esteganografía, por **análisis del contenedor**. Los tres aparecen en malware, y los tres se estudian aquí.

> Referencias de contexto: [Covert channel](https://en.wikipedia.org/wiki/Covert_channel), [Subliminal channel](https://en.wikipedia.org/wiki/Subliminal_channel) y [Side-channel attack](https://en.wikipedia.org/wiki/Side-channel_attack) (Wikipedia, CC BY-SA 4.0). Se citan como fuente de los conceptos; el texto de esta página es redacción propia.

### 6.2 Taxonomía operativa

Dos ejes bastan para clasificar casi todo:

**Por recurso**

- **Almacenamiento**: se modifica un campo, un fichero, un registro o un contador.
- **Temporización**: se modula *cuándo* ocurre algo (retardo, orden, ráfaga).

**Por alcance**

- **Local**: entre procesos, dentro de una máquina (ficheros temporales, memoria compartida, `ptrace`).
- **En red**: entre hosts (cabeceras, longitudes, tiempos).

El catálogo de **patrones de ocultación** de la literatura de *network steganography* (Wendzel y otros) es la referencia práctica: inter-arrival time, modulación de tamaño, campos de cabecera, relleno, secuencia, retransmisiones. CCEAP implementa varios y los documenta con ejemplos ejecutables (ver 6.6).

### 6.3 Capacidad: el número que hay que dar

Un canal encubierto no se describe con «existe», sino con **cuánto transmite y con qué fiabilidad**.

```
capacidad ≈ (bits por paquete) × (paquetes por segundo)
```

Con 1 bit por paquete y 50 paquetes/s salen ~6 B/s: suficiente para una clave, insuficiente para exfiltrar una base de datos. Añade ruido y la cifra baja: la literatura suele hablar de unos pocos bits por segundo en canales robustos.

En el informe hay que dar tres números:

1. **Capacidad bruta** (bits/s).
2. **Tasa de error** con el receptor real.
3. **Detectabilidad** (qué test lo separa del tráfico normal).

### 6.4 Canales de almacenamiento en red

Los favoritos, por orden de facilidad:

| Campo | Por qué | Fragilidad |
|---|---|---|
| IP ID | 16 bits por paquete | algunos middleboxes lo reescriben |
| TTL | valor «imposible» pasa desapercibido | normalización en routers |
| Opciones TCP | espacio reservado | firewalls que las eliminan |
| Cabeceras HTTP | orden, mayúsculas, `X-` inventadas | proxies que normalizan |
| DNS | subdominios y tipo de consulta | resolutores con caché |
| TLS | padding, longitudes, extensiones | TLS 1.3 cifra más handshake |

La lección: **un canal que se rompe con un proxy no es un canal, es una anécdota**. Antes de describirlo, hay que probarlo a través de un intermediario.

### 6.5 Canales de temporización

El más estudiado en red es el **IAT** (*inter-arrival time*): el emisor espacia los paquetes según los bits.

```
bit 0 → esperar 500 ms
bit 1 → esperar 1000 ms
```

Problemas reales:

- **Jitter**: la red añade variación; hay que usar umbrales con histéresis.
- **Pérdidas**: un paquete perdido desalinea la secuencia; se necesitan marcadores o codificación resistente.
- **Sincronización**: el receptor debe saber dónde empieza cada símbolo.
- **Capacidad baja**: con dos símbolos y 1 s de media, ~1 bit/s.

**Detección**: histograma de intervalos. Un tráfico normal tiene una distribución continua; un canal por umbrales produce **picos cuantizados** en dos valores. Tests útiles: chi-cuadrado sobre la distribución, Kolmogorov–Smirnov contra una línea base, autocorrelación y entropía de la serie de intervalos. Si los picos caen exactamente en 500 y 1000 ms, no hace falta un doctorado.

### 6.6 TLS como canal

TLS protege el **contenido**, no los metadatos. Siguen visibles: longitudes de registro, patrón de handshake, tiempos y, en TLS 1.2, buena parte de las extensiones.

- **Longitudes**: el tamaño del registro se puede modular (padding legítimo o inventado).
- **Padding**: TLS permite relleno; su cantidad es un canal evidente si no es constante.
- **Handshake**: orden de extensiones, `ALPN`, session tickets, `GREASE`.
- **Tiempos**: igual que en 6.5, pero dentro de una conexión cifrada.

La herramienta **TLSCC** (tesis de máster, 2020, licencia **CC0-1.0**) implementa un canal sobre TLS y su extractor: sirve para ver en la práctica qué se puede meter y qué se detecta mirando solo longitudes y tiempos. Es material de laboratorio, no un producto.

### 6.7 SC-31: el marco que pide el análisis

NIST SP 800-53, control **SC-31 (Covert Channel Analysis)**, pide exactamente lo que este apartado propone:

1. **Identificar** canales de almacenamiento y de temporización en el sistema.
2. **Estimar la capacidad** máxima de cada uno.
3. **Documentar** el análisis y las medidas.
4. **Mitigar** o aceptar el riesgo con justificación.

Traducido al trabajo diario: no basta con decir «hay un canal por TTL»; hay que decir cuántos bits por segundo, con qué supuestos, y qué lo detecta. Ese es el estándar de un informe serio.

> Referencia: resumen del control SC-31 en [UpGuard](https://www.upguard.com/compliance/nist-sp-800-53/sc/sc-31) (contenido propietario; se cita el enlace, no se reproduce). El texto normativo es público: NIST SP 800-53 Rev. 5.

### 6.8 Detección y mitigación

| Familia | Qué mira | Ejemplo |
|---|---|---|
| Estadística | distribución de una magnitud | IAT, longitudes, entropía |
| Estructural | valores imposibles | TTL fuera de rango, IP ID repetido |
| Comparativa | desviación frente a línea base | mismo servicio, otra red |
| Semántica | coherencia del protocolo | extensión TLS que no debería estar |

Mitigaciones habituales: **normalización** (reescribir campos), **padding constante**, **jitter** añadido, **rate limiting**, **batching** de mensajes y monitorización con línea base. Ninguna elimina el canal; todas suben su coste o su tasa de error hasta hacerlo inútil.

### 6.9 Ética

Todo el laboratorio es local: dos procesos o dos VMs propias, tráfico generado por ti, sin salida a internet. No se implementa un canal para exfiltrar datos de terceros ni se publican herramientas operativas contra servicios ajenos. Se estudia para **detectar**, que es el trabajo del defensor.

## Laboratorio guiado

1. Cliente/servidor propio en localhost con framing binario; captura y reconstruye el formato.
2. Define el mismo mensaje en protobuf y FlatBuffers; compara `--decode_raw`, tamaño y legibilidad.
3. Añade compresión y cifrado propios; identifica cada capa en la captura.
4. Implementa un canal por temporización entre dos procesos propios y detecta la anomalía.
5. Esteganografía LSB en un PNG propio; mide el histograma antes y después.
6. Añade un checksum al framing y comprueba qué mensajes se descartan.
7. Informe: gramática del protocolo en texto, capas y método de detección.

## Laboratorio 2 — CCEAP: construir, medir y detectar (4 h)

**Preparación (VM-A, red local):**

```bash
git clone https://github.com/cdpxe/CCEAP
cd CCEAP && make          # requiere gcc y make
```

**1. Tráfico normal**

```bash
./server -P 9999 &
./client -D 127.0.0.1 -P 9999
```

Captura con `tcpdump -i lo -w normal.pcap 'tcp port 9999'` y anota: paquetes/s, tamaños e intervalos.

**2. Canal por temporización**

```bash
./client -D 127.0.0.1 -P 9999 -t './iat_encode /etc/hosts 500 1000'
```

El cliente espacia los paquetes 500 ms para un bit y 1000 ms para el otro. Captura en `canal.pcap`.

**3. Medir la capacidad**

```python
import statistics
# extrae los timestamps del pcap (tshark -r canal.pcap -T fields -e frame.time_epoch)
t = [float(x) for x in open('ts.txt')]
d = [t[i+1]-t[i] for i in range(len(t)-1)]
print("intervalos:", len(d), "media:", statistics.mean(d))
print("capacidad aprox (bits/s):", 1/statistics.mean(d))
```

Compara con el tráfico normal. La diferencia de capacidad entre ambos **es** el resultado del laboratorio.

**4. Detectar**

```python
import collections
h = collections.Counter(round(x, 1) for x in d)
print(sorted(h.items())[:10])   # dos picos => canal por umbrales
```

Un canal por dos umbrales produce dos picos; el tráfico normal, una distribución continua. Añade chi-cuadrado o KS si quieres nota alta.

**5. Romperlo (mitigación)**

Añade jitter artificial (`tc qdisc` o un proxy con retardo aleatorio) y repite la detección: el canal sigue existiendo, pero la tasa de error sube. Documenta el punto en que deja de ser utilizable.

**6. TLS (opcional, con TLSCC)**

```bash
git clone https://github.com/CoriHe/TLSCC && cd TLSCC && make
```

Ejecuta cliente y servidor en local, captura con `tshark` y compara las **longitudes de registro TLS** entre una conexión normal y una con canal:

```bash
tshark -r tls.pcap -Y "tls.record" -T fields -e tls.record.length
```

**Entregable:** dos capturas, tabla de capacidad y detección (normal vs canal), y un párrafo sobre qué mitigación lo haría inútil y a qué coste.

## Ejercicios

1. ¿Cómo reconoces un mensaje protobuf sin `.proto`?
2. ¿Por qué comprimir antes de cifrar y no al revés?
3. ¿Qué validaría un servidor de un shooter?
4. ¿Qué hace detectable un canal por TTL?
5. ¿Qué límite ético tiene este laboratorio?
6. ¿Por qué un checksum no es autenticación?
7. Un canal usa 3 bits por paquete a 40 paquetes/s con 10 % de pérdida. Estima la capacidad útil.
8. ¿Por qué el padding de TLS es un canal aunque el contenido esté cifrado?
9. ¿Qué test estadístico usarías para distinguir un canal por IAT del tráfico normal?
10. ¿Por qué SC-31 pide estimar capacidad y no solo enumerar canales?

### Soluciones

1. Tags pequeños, longitudes coherentes, `--decode_raw` que no falla.
2. El cifrado destruye la redundancia; comprimir después no gana nada.
3. Posición, cadencia, daño, economía y tiempos.
4. Valores que no corresponden a la topología ni al SO.
5. Todo el tráfico es propio y en red aislada.
6. Un checksum detecta errores, no falsificación: se recalcula.
7. 3 × 40 = 120 bits/s brutos; con 10 % de pérdida y reedición, ~100 bits/s útiles como orden de magnitud.
8. Porque la longitud del registro y la cantidad de relleno viajan en claro y son observables.
9. Chi-cuadrado o Kolmogorov–Smirnov sobre la distribución de intervalos, frente a una línea base.
10. Porque «existe» no permite priorizar: la capacidad y la fiabilidad dicen si merece la pena mitigarlo.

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
| Laboratorio de protocolo | 2 |
| Informe | 1 |
| Laboratorio CCEAP (opcional) | 4 |

## Fuentes

| Fuente | Licencia | Uso en esta página |
|---|---|---|
| [NIST SP 800-53 Rev. 5, SC-31](https://www.upguard.com/compliance/nist-sp-800-53/sc/sc-31) (resumen de UpGuard) | Norma pública; la página de UpGuard es propietaria | Concepto y requisitos del control; enlace, sin reproducción |
| [Covert channel](https://en.wikipedia.org/wiki/Covert_channel) y [Timing channels](https://en.wikipedia.org/wiki/Covert_channel#Timing_channels) (Wikipedia) | CC BY-SA 4.0 | Contexto histórico y definiciones; **paráfrasis, no copia** (SA incompatible con este repo) |
| [Subliminal channel](https://en.wikipedia.org/wiki/Subliminal_channel) y [Side-channel attack](https://en.wikipedia.org/wiki/Side-channel_attack) | CC BY-SA 4.0 | Distinción de conceptos; paráfrasis |
| [CCEAP](https://github.com/cdpxe/CCEAP) — Wendzel & Mazurczyk, CCS 2016 | **GPL-3.0** | Herramienta de laboratorio; no se copia código al repo |
| [TLSCC](https://github.com/CoriHe/TLSCC) — tesis de máster, 2020 | **CC0-1.0** | Ejercicio opcional sobre TLS |
| [Artículo PMC9965571](https://pmc.ncbi.nlm.nih.gov/articles/PMC9965571/) | **CC BY** (verificar versión en la ficha) | Contexto de canales laterales; cita |
| [Fig.ex.1.png](https://commons.wikimedia.org/wiki/File:Fig.ex.1.png) y [Sysmod3.png](https://commons.wikimedia.org/wiki/File:Sysmod3.png) | CC BY-SA 4.0 | Referencia visual externa; **no se incrustan** (SA incompatible con BY-NC-SA) |
| protobuf (BSD-3), FlatBuffers (Apache-2.0), Wireshark (GPL-2.0) | — | Herramientas |

> Las fuentes con **SA** (Wikipedia, Commons) se citan y se parafrasean, no se adaptan: su ShareAlike exige la misma licencia y este repositorio es BY-NC-SA. Las de **CC BY** sí permiten adaptación con atribución.
