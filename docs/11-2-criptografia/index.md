# 11.2 — Criptografía aplicada al reversing

**Nivel:** avanzado · **Duración:** 8 h · **Prerrequisitos:** 06, 07 y 11.1

La criptografía en reversing casi nunca se rompe: se **reconoce**. El algoritmo está bien; el fallo está en cómo se usa —clave embebida, IV fijo, ECB, comparación ingenua— y ahí es donde entra el analista.

## Objetivos

1. Identificar algoritmos por constantes y estructura, no por adivinación.
2. Distinguir codificación, cifrado y hash.
3. Reconocer cifrado de cadenas y extraer claves.
4. Analizar el mal uso de cripto en protección de software y en malware.
5. Automatizar el descifrado con un script propio.

## 1. Tres cosas que se confunden

| | Reversible | Clave | Ejemplo |
|---|---|---|---|
| Codificación | sí | no | base64, hex |
| Cifrado | sí, con clave | sí | AES, RC4, XOR |
| Hash | no | no | SHA-256, MD5 |

Base64 no protege nada: si ves `SG9sYQ==`, ya está resuelto.

## 2. Constantes que delatan

| Algoritmo | Constante / estructura |
|---|---|
| AES | S-box `63 7c 77 7b f2 6b 6f c5`, `Rcon` |
| RC4 | dos arrays de 256 + KSA (`swap`) + PRGA |
| CRC32 | tabla de 256 enteros de 4 bytes |
| SHA-256 | `6a09e667`, `bb67ae85`, 64 rondas |
| MD5 | `67452301`, `efcdab89` |
| SHA-1 | `67452301`, `efcdab89`, `98badcfe` |
| zlib | `78 9c`, `78 da` |

No hay que memorizar: hay que **sospechar** y comprobar con la estructura. Un array de 256 entradas en `.rodata` es una tabla; el contexto dice de qué.

## 3. Modos y fallos reales

- **ECB**: bloques iguales producen salida igual; filtra estructura. El pingüino de ECB es el ejemplo clásico.
- **CBC**: IV fijo o predecible rompe la primera difusión.
- **CTR/GCM**: un nonce repetido es catastrófico.
- **Clave embebida**: el ataque no es criptográfico, es localizarla.
- **Comparación byte a byte**: se ataca en el `cmp`, no en el algoritmo.

## 4. Cifrado de cadenas

Patrón: una función pequeña, llamada muchas veces, que recibe un puntero y una longitud. Dentro: XOR, suma, o RC4 con clave derivada del binario.

Estrategia:

1. Localiza la función por su frecuencia de llamada.
2. Identifica la operación (bucle byte a byte, tabla, shifts).
3. Extrae la clave (constante, derivada o del entorno).
4. Escribe el script que descifra todas las cadenas de una vez.

## 5. En protección de software

Licencias firmadas, checksums de integridad, hashes de configuración. El fallo típico no es la firma: es que la decisión final es un `if`. Se analiza el punto de comparación, no el algoritmo.

## 6. En malware

Ransomware (AES + RSA), configuraciones cifradas, C2 sobre TLS o con cripto casera. Aquí el objetivo es **entender** el esquema para detectarlo, no descifrar víctimas.

## Laboratorio guiado

1. Identifica RC4 en un binario propio y extrae la clave del KSA.
2. Localiza la S-box de AES y demuestra el modo con dos bloques idénticos en ECB.
3. Binario propio con 20 cadenas cifradas por XOR con clave derivada; escribe el descifrador automático.
4. Implementa un esquema con IV fijo, rómpelo y explica el fallo de diseño.
5. Config cifrada de malware simulado propio: algoritmo, clave y formato.
6. Tabla: primitiva → constante/huella → herramienta → tiempo de identificación.

## Ejercicios

1. ¿Cómo distingues base64 de cifrado en un dump?
2. ¿Por qué ECB filtra estructura?
3. ¿Dónde está el punto débil de una licencia firmada?
4. ¿Qué indica un IV constante?
5. Escribe un detector de cadenas cifradas por entropía local.

### Soluciones

1. Alfabeto base64 y longitud múltiplo de 4; el cifrado no tiene ese patrón.
2. Cada bloque se cifra igual: patrones repetidos en el texto plano se repiten en el cifrado.
3. En la comparación del resultado, no en la verificación de la firma.
4. Reutilización de keystream o CBC predecible.
5. Ventanas de 16–32 bytes con entropía alta y sin caracteres imprimibles.

## Autoevaluación

1. **¿Qué hace el KSA de RC4?** → Inicializa y permuta el estado con la clave.
2. **¿Por qué el hash no es cifrado?** → Es unidireccional por diseño.
3. **¿Qué revela un bloque repetido?** → ECB o ausencia de IV.
4. **¿Cómo se ataca una comparación de licencia?** → En el punto de comparación.
5. **¿Qué automatizas primero?** → El descifrado de cadenas.
6. **¿Qué es un nonce repetido en GCM?** → Pérdida total de confidencialidad e integridad.

## Checklist de dominio

- **Puedo explicar**: codificación/cifrado/hash, modos y fallos típicos.
- **Puedo hacer**: identificar RC4/AES/XOR por estructura y extraer claves.
- **Puedo demostrar**: script que descifra un binario propio completo.

**Criterio de avance:** identificar y descifrar tres esquemas distintos sin ayuda.

## Tiempo estimado

| Tarea | Horas |
|---|---|
| Teoría y constantes | 2 |
| Modos y fallos | 2 |
| Laboratorio | 3 |
| Script e informe | 1 |

## Fuentes

- CyberChef, Ghidra, documentación de referencia de AES/RC4/SHA.
- [R16 covert channels](https://github.com/cdpxe/Network-Covert-Channels-A-University-level-Course) — **sin licencia**; solo enlace.
- Contenido original bajo CC BY-NC-SA 4.0.
