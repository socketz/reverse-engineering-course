# Pista P7 — Hardware, firmware y sistemas de bajo nivel (opt-in)

**Nivel:** avanzado · **Duración:** 94 h con práctica física, ~56 h en modo solo-teoría · **Prerrequisitos:** 02, 04, 12 (kernel) y, para H2, 01 (formatos).

## Principio de diseño: la teoría nunca depende del bolsillo

Cada bloque tiene **dos rutas**:

- **Ruta 0 €**: emulación y simulación. QEMU, OVMF, OP-TEE, KVM, SocketCAN virtual, dumps IQ públicos, Unicorn. Permite hacer el 80 % del bloque sin comprar nada.
- **Ruta física**: el mismo ejercicio sobre hardware real, con material barato o de segunda mano.

Ningún bloque es requisito para el núcleo ni para las demás pistas. Quien no pueda comprar nada aprende la teoría, ejecuta la ruta 0 € y sale con los mismos conceptos; quien tenga 20 € o un cajón de trastos, practica de verdad.

## Kit escalonado (precios orientativos, verificar antes de comprar)

> Los importes son órdenes de magnitud de 2026 para material nuevo barato o de segunda mano. Varían por país y por mercado; no son una recomendación de compra ni un compromiso de precio.

| Nivel | Material | Coste orientativo | Qué desbloquea |
|---|---|---|---|
| **K0** | Nada. Solo PC con virtualización | **0 €** | H2 (UEFI en QEMU), H3 (OP-TEE en QEMU), H4 completo, H5 en modo temporización, H6 con `vcan`, H7 teoría |
| **K1** | Raspberry Pi Pico / Pico 2, cables dupont, pinzas SOIC-8 | **10–20 €** | H1 (UART/SPI/I2C/SWD), picoprobe como depurador, primer glitch |
| **K2** | + CH341A, Bus Pirate clon o FT232H, analizador lógico 8 canales, multímetro básico | **40–70 €** | H2 real (lectura de flash SPI), H1 con señal medida |
| **K3** | + RTL-SDR, transceptor CAN (MCP2515), placa IoT de segunda mano, Raspberry Pi 4/5 usada | **120–180 €** | H6 real, H3 con TEE hardware, H2 sobre router propio |
| **K4** | + ChipWhisperer-Nano | **+50 €** | H5 con análisis de potencia y fallos reales |

**Avisos de seguridad física y de cadena de suministro**
- Clones baratos (CH341A, Bus Pirate) pueden traer firmware manipulado: comprar de vendedor con reputación y, si se puede, reflashear.
- Nunca conectar hardware dudoso a un equipo con datos personales. Usar una VM o un portátil viejo dedicado.
- Soldadura y alimentación: cuidado con cortocircuitos y estática. Un adaptador mal puesto puede quemar la placa y el programador.

## Bloques

### H1 — Fundamentos eléctricos y protocolos de depuración (14 h)
- Teoría: niveles lógicos, pull-ups, reloj, muestreo; UART (TX/RX/baudios), SPI (MOSI/MISO/CLK/CS), I2C (SDA/SCL, direcciones), SWD (SWDIO/SWCLK) y JTAG (TDI/TDO/TCK/TMS). Cómo se localizan los pads en una PCB y cómo se identifica un header sin serigrafía.
- Ruta 0 €: simulador lógico o análisis de capturas de un analizador ajeno; `sigrok`/PulseView sobre capturas públicas.
- Ruta física (K1): conectar el Pico como `picoprobe` y depurar un microcontrolador propio; leer una EEPROM I2C; capturar un UART con el analizador.
- Entregable: mapa de pines de una placa propia + captura decodificada de una transacción.

### H2 — Firmware y cadena de arranque (16 h)
- Teoría: particiones de flash, bootloader, verificación de imagen, UEFI (SEC → PEI → DXE → BDS), Secure Boot, medición TPM, `flashrom`/`binwalk`.
- Ruta 0 €: OVMF en QEMU; inspeccionar las variables de arranque, firmar una imagen propia con claves de test y comprobar el rechazo al alterarla.
- Ruta física (K2): leer la flash SPI de un router propio con CH341A + pinza, extraer el firmware con `binwalk`, localizar el binario principal y su arquitectura.
- Legal: **solo hardware propio**. Modificar el firmware de un dispositivo ajeno o saltarse su verificación es otra cosa.
- Entregable: informe con el mapa de la flash, la cadena de arranque y un análisis del binario extraído.

### H3 — TEE y TrustZone (14 h)
- Teoría: mundo seguro vs normal, SMC, Trusted Applications, atestación, por qué un TEE mal diseñado es peor que no tenerlo.
- Ruta 0 €: **OP-TEE en QEMU ARM**: compilar, ejecutar una Trusted Application propia y una client application; pasar datos por memoria compartida.
- Ruta física (K3): OP-TEE en Raspberry Pi 4/5 (documentación pública), con cuidado de no bloquear el arranque.
- Entregable: TA propia con una validación mal implementada a propósito, y su versión corregida.

### H4 — Virtualización e hypervisors (16 h)
- Teoría: VT-x/AMD-V, VMCS, VM exits, EPT/NPT, hypervisor tipo 1 vs 2, por qué un hypervisor es la frontera de visibilidad definitiva.
- Ruta 0 € (única): KVM en Linux; escribir un hypervisor mínimo que capture un `CPUID` y devuelva un valor distinto; analizar `IA32_VMX_*` con `rdmsr` desde un módulo propio.
- Requisito: CPU con virtualización y acceso a BIOS; **no funciona en máquinas virtuales anidadas** (ni en contenedores).
- Entregable: hypervisor mínimo funcional y traza de los VM exits capturados.

### H5 — Canales laterales y fault injection (14 h)
- Teoría: temporización, caché (Flush+Reload, Prime+Probe), consumo, glitching de voltaje/reloj; modelos de atacante y por qué el ruido lo complica.
- Ruta 0 €: ataque de temporización contra una comparación de cadenas propia; medir con `perf` y repetir 10 000 veces; intentar el ataque de caché en una VM.
- Ruta física (K1/K4): medir consumo con una resistencia y el ADC del Pico; glitch de voltaje sobre un microcontrolador propio con el firmware de ejemplo.
- Entregable: informe con la curva de tiempos, la tasa de acierto y la mitigación (comparación en tiempo constante).

### H6 — Radio y buses de campo (12 h)
- Teoría: modulación, espectro, tramas; CAN (arbitraje, IDs, DBC), UDS a alto nivel, bus LIN; por qué el automóvil es un sistema distribuido con décadas de legado.
- Ruta 0 €: `vcan` en Linux + `python-can` enviando y recibiendo tramas propias; dumps IQ públicos reproducidos con GNU Radio.
- Ruta física (K3): RTL-SDR para ver una señal propia (mando, sensor), y un transceptor CAN sobre una red de dos nodos propios.
- Legal: no se transmite en frecuencias reguladas sin licencia; no se toca un vehículo real salvo en entorno de laboratorio autorizado.
- Entregable: mapa de tramas de tu red CAN propia + decodificación de una señal.

### H7 — Consolas y protección de contenido: solo teoría (8 h)
- Arquitectura de consolas, cadena de arranque, verificación de medios, por qué el modelo de amenaza es físico y de cadena de suministro.
- **Sin circunvención**: ni bypass, ni modchips, ni firma. Solo casos públicos documentados y su impacto legal (DMCA §1201 y equivalentes europeos).
- Entregable: análisis de un caso público y discusión de la respuesta del fabricante.

## Legal y ético (aplicable a toda la pista)
- Solo dispositivos **propios** o con autorización escrita.
- Nada de circunvención de DRM, consolas o protecciones de contenido.
- Nada de fault injection ni side-channel sobre hardware de terceros.
- El material comprado de segunda mano puede traer datos del anterior propietario: borrar antes de usar y no analizarlos.

## Por qué compensa

Con **0 €** se cubren H2, H3, H4, H5 (parcial), H6 (parcial) y H7: suficiente para entender arranque seguro, TEE, virtualización y canales laterales, que es exactamente lo que separa a un analista de software de uno de sistemas. Con **20 €** se añade depuración física real. Con **60–150 €** la pista se vuelve completa, y casi todo es reutilizable para IoT, automoción y análisis de firmware, mercados donde el reversing escasea.
