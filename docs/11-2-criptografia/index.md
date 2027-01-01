# 11.2 — Criptografía aplicada al reversing

**Nivel:** avanzado · **Duración:** 8 h · **Prerrequisitos:** 06, 07 y 11.1

La criptografía en reversing casi nunca se rompe: se **reconoce**. El algoritmo está bien; el fallo está en cómo se usa —clave embebida, IV fijo, ECB, comparación ingenua— y ahí es donde entra el analista.

## Páginas del módulo

- [01 · Codificación, cifrado y hash](01-codificacion-cifrado-hash.md) — **disponible**: base64, XOR, AES y SHA-256.
- [02 · Constantes y firmas](02-constantes-y-firmas.md) — **disponible**: S-box, IV y cabeceras.
- [03 · Claves embebidas y modos](03-claves-embebidas-y-modos.md) — **disponible**: ECB, CBC, IV fijo y clave embebida.
- [04 · Cripto en malware y protección](04-cripto-en-malware-y-proteccion.md) — **disponible**: cadenas cifradas y clave derivada.
- [05 · Ejercicios](05-ejercicios.md) — **disponible**: cinco cuentas sobre criptografía.

## Objetivos

1. Identificar algoritmos por constantes y estructura.
2. Distinguir codificación, cifrado y hash.
3. Reconocer cifrado de cadenas y extraer claves.
4. Analizar el mal uso de cripto en protección de software y en malware.
5. Automatizar el descifrado con un script propio.

## 1. Tres cosas que se confunden

| | Reversible | Clave | Longitud | Ejemplo |
|---|---|---|---|---|
| Codificación | sí | no | fija o proporcional | base64, hex |
| Cifrado | sí, con clave | sí | depende del modo | AES, RC4, XOR |
| Hash | no | no | fija | SHA-256 (32 B), MD5 (16 B) |

Base64 no protege nada: `SG9sYQ==` se decodifica en un segundo. Y un hash no se «descifra»: se ataca por diccionario o por colisión.

## 2. Constantes que delatan

| Algoritmo | Constante / estructura | Dónde aparece |
|---|---|---|
| AES | S-box `63 7c 77 7b f2 6b 6f c5`, `Rcon` | `.rodata`, 256 bytes |
| RC4 | dos arrays de 256, KSA y PRGA | funciones cortas |
| CRC32 | tabla de 256 enteros de 4 bytes | `.rdata` |
| SHA-256 | `6a09e667`, `bb67ae85`, 64 rondas | bucle con rotaciones |
| SHA-1 | `67452301`, `efcdab89`, `98badcfe` | 80 rondas |
| MD5 | `67452301`, `efcdab89` | 64 operaciones |
| zlib | `78 9c`, `78 da` | cabecera de stream |

No hace falta memorizar: hay que **sospechar** y comprobar la estructura. Un array de 256 entradas es una tabla; el contexto dice de qué.

## 3. Modos y fallos reales

```
ECB:  P1 P2 P3  →  C1 C2 C3      (bloques independientes)
CBC:  Pi ⊕ C(i-1) →  Ci          (IV inicial)
CTR:  Pi ⊕ KS(i) →  Ci           (nonce + contador)
```

| Fallo | Consecuencia | Cómo se ve |
|---|---|---|
| ECB | filtra estructura | bloques repetidos |
| IV fijo | mismo keystream | primeros bloques iguales |
| Nonce repetido (GCM) | se rompe todo | dos mensajes con mismo contador |
| Clave embebida | no hay secreto | bytes constantes cerca del cifrado |
| Comparación byte a byte | timing | bucle con `return` temprano |

## 4. Cifrado de cadenas

Patrón: una función pequeña, llamada muchas veces, que recibe puntero y longitud. Dentro: XOR, suma, RC4 con clave derivada.

Estrategia:

1. Localiza la función por frecuencia de llamada.
2. Identifica la operación (bucle byte a byte, tabla, shifts).
3. Extrae la clave (constante, derivada o del entorno).
4. Escribe el script que descifra todas las cadenas.

```python
def xor_dec(data, key):
    return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))
```

## 5. Protección de software

- **Licencias firmadas**: RSA/ECDSA. El fallo no es la firma, es el `if` final.
- **Checksums de integridad**: se parchean en el punto de comparación.
- **Hashes de configuración**: si el hash es constante, se sustituye el dato y el hash.
- **Pinning TLS**: protege el canal, no la lógica; se ataca con un `TrustManager` propio o con Frida.

## 6. En malware

Ransomware (AES + RSA), configuraciones cifradas (XOR/RC4 con clave derivada), C2 sobre TLS o cripto casera. El objetivo es **entender** el esquema para detectarlo, no descifrar víctimas.

## 7. Del binario al script

```python
# extraer bytes de .rodata con la clave y descifrar
from pathlib import Path
blob = Path('strings.bin').read_bytes()
key = b'\x2a\x13\x37'
print(xor_dec(blob, key)[:200])
```

El script forma parte del entregable: reproducible, con la clave documentada y sin datos de terceros.

## Laboratorio guiado

1. Identifica RC4 en un binario propio y extrae la clave del KSA.
2. Localiza la S-box de AES y demuestra el modo con dos bloques idénticos en ECB.
3. Binario propio con 20 cadenas cifradas por XOR con clave derivada; escribe el descifrador.
4. Implementa un esquema con IV fijo, rómpelo y explica el fallo de diseño.
5. Config cifrada de malware simulado propio: algoritmo, clave y formato.
6. Compara una licencia con comparación directa y otra con firma; ataca solo la primera.
7. Tabla: primitiva → constante/huella → herramienta → tiempo de identificación.

## Ejercicios

1. ¿Cómo distingues base64 de cifrado en un dump?
2. ¿Por qué ECB filtra estructura?
3. ¿Dónde está el punto débil de una licencia firmada?
4. ¿Qué indica un IV constante?
5. Escribe un detector de cadenas cifradas por entropía local.
6. ¿Por qué comparar hashes con `==` en C filtra información?

### Soluciones

1. Alfabeto base64 y longitud múltiplo de 4; el cifrado no tiene ese patrón.
2. Cada bloque se cifra igual: los patrones del texto plano se repiten.
3. En la comparación del resultado, no en la verificación de la firma.
4. Reutilización de keystream o CBC predecible.
5. Ventanas de 16–32 bytes con entropía alta y sin imprimibles.
6. Porque `memcmp` corta en el primer byte distinto: ataque de temporización.

## Autoevaluación

1. **¿Qué hace el KSA de RC4?** → Inicializa y permuta el estado con la clave.
2. **¿Por qué el hash no es cifrado?** → Es unidireccional por diseño.
3. **¿Qué revela un bloque repetido?** → ECB o ausencia de IV.
4. **¿Cómo se ataca una comparación de licencia?** → En el punto de comparación.
5. **¿Qué automatizas primero?** → El descifrado de cadenas.
6. **¿Qué es un nonce repetido en GCM?** → Pérdida de confidencialidad e integridad.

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
| Laboratorio y script | 3 |
| Informe | 1 |

## Fuentes

- CyberChef, Ghidra, documentación de referencia de AES/RC4/SHA.
- [R16 covert channels](https://github.com/cdpxe/Network-Covert-Channels-A-University-level-Course) — **sin licencia**; solo enlace.
- Contenido original bajo CC BY-NC-SA 4.0.
