# 08.2 — Motores y formatos de assets

**Nivel:** intermedio · **Duración:** 12 h · **Prerrequisitos:** 05, 06, 08.1

El código dice **cómo** funciona un juego; los assets dicen **qué** contiene: escenas, tablas, textos, configuración y, a veces, lógica. Además, los parsers de assets son C++ que come datos no confiables, y eso los convierte en superficie de ataque real.

## Páginas del módulo

- [01 · Arquitectura de un motor](01-arquitectura-de-motor.md) — **disponible**: código, datos y contenedores.
- [02 · Unity y AssetBundle](02-unity-assetbundle.md) — **disponible**: cabecera, bloques y extracción.
- [03 · Unreal `.pak`](03-unreal-pak.md) — **disponible**: pie, hash e índice.
- [04 · IL2CPP y `global-metadata.dat`](04-il2cpp-metadatos.md) — **disponible**: magia, cabecera y nombres.
- [05 · Assets como superficie de ataque](05-assets-como-superficie.md) — **disponible**: fuzzing y corrección.

## Objetivos

1. Explicar la arquitectura de un motor y dónde vive cada dato.
2. Abrir y describir los contenedores habituales: `.pak` (Unreal), `AssetBundle` y `resources.assets` (Unity).
3. Explicar IL2CPP y el papel de `global-metadata.dat`.
4. Escribir un parser propio de una cabecera de contenedor.
5. Tratar los assets como superficie de ataque y fuzzear tu parser.

## 1. Arquitectura: código y datos

```
bucle principal:
  input → update (tick fijo) → render
                 │
                 ├── escena: entidades, componentes
                 ├── recursos: mallas, texturas, audio, tablas
                 └── configuración: balance, rutas, URLs
```

- El **código** está en el ejecutable y en las DLLs/`.so`.
- Los **datos** están en contenedores con formato propio.
- La **configuración** suele ser lo más rentable: abre funciones, cambia valores y a veces revela endpoints.

## 2. Unity

### Contenedores

| Archivo | Qué contiene |
|---|---|
| `resources.assets` | recursos incluidos en el build |
| `*.assets` / `sharedassets*.assets` | escenas y niveles |
| `AssetBundle` (`UnityFS`) | paquete descargable con recursos y scripts |
| `globalgamemanagers` | índice de escenas y ajustes |

### Cabecera de un AssetBundle

```
"UnityFS\0" | versión (u32) | unityVersion (str) | unityRevision (str)
| size (i64) | compressedBlocksInfoSize (u32) | uncompressedBlocksInfoSize (u32)
| flags (u32)
```

Los `flags` indican compresión del bloque de información: sin comprimir, LZMA o LZ4/LZ4HC. Después vienen los bloques de datos, cada uno con su tamaño comprimido y sin comprimir.

Con eso ya se puede escribir un parser de 40 líneas que liste bloques y tamaños, sin extraer nada.

### IL2CPP

- C# → C++ → nativo. La lógica vive en `libil2cpp.so` (o `GameAssembly.dll`).
- Los **nombres** de métodos, clases y campos están en `global-metadata.dat`, cuya cabecera empieza por el magic `0xFAB11BAF` (bytes `AF 1B B1 FA` en little-endian).
- Herramientas como Il2CppDumper (**licencia PENDIENTE DE VERIFICAR**) reconstruyen la correspondencia entre dirección y método. Sin metadatos, el reversing es a ciegas; con ellos, vuelve a parecer C#.

### Recursos útiles

AssetRipper y UAssetGUI (**licencias PENDIENTE DE VERIFICAR**) abren estos formatos en modo lectura. Se usan sobre **tus builds** o sobre juegos open source; extraer y redistribuir assets con copyright no es parte del curso.

## 3. Unreal

### `.pak`

El archivo termina con una estructura `FPakInfo`:

```
... | magic 0x5A6F12E1 | version (i32) | indexOffset (i64)
    | indexSize (i64) | indexHash (20 bytes)
```

El **índice** está al final y contiene, por cada archivo: ruta, offset, tamaño comprimido y sin comprimir, método de compresión y hash. Con el índice se lee cualquier entrada sin recorrer el paquete entero.

### `.uasset`

Cabecera con el tag de paquete `0x9E2A83C1`, versión de legado, versión UE3/UE4/UE5, tabla de nombres y tabla de importaciones/exportaciones. Los **Blueprints** son assets: su lógica está serializada en bytecode propio, no en C++.

### Configuración

`.ini` en claro dentro del `.pak` es el mejor punto de partida: rutas, URLs, flags de depuración y a veces credenciales de servicios internos (que se documentan, no se usan).

## 4. Assets como superficie de ataque

Un parser de assets recibe datos que el atacante controla (mods, descargas, servidores comprometidos). Los fallos clásicos:

| Fallo | Consecuencia |
|---|---|
| Longitud no validada | desbordamiento de búfer en heap o pila |
| Desbordamiento de entero | reserva pequeña, copia grande |
| Offset fuera de rango | lectura arbitraria |
| Deserialización insegura | ejecución de código o de scripts |
| Recursión sin límite | agotamiento de pila |

Por eso los motores firman y validan assets, y por eso este módulo incluye fuzzing: es la forma barata de encontrar esos fallos en **tu** parser.

## 5. Ética

Se analizan juegos **open source** (SuperTuxKart, OpenRA) o **tus propios builds**. No se extraen ni se redistribuyen assets de juegos comerciales, ni se publican herramientas para modificarlos en línea.

## Laboratorio guiado

**1. AssetBundle propio**

Compila un build de Unity (o usa SuperTuxKart) y localiza los contenedores. Escribe `parse_bundle.py`:

```python
import struct, sys
d = open(sys.argv[1], 'rb').read()
assert d[:7] == b'UnityFS', 'no es UnityFS'
off = 8
ver = struct.unpack_from('>I', d, off)[0]; off += 4
def rdstr(o):
    n = 0; s = o
    while d[o] != 0: o += 1
    return d[s:o].decode('utf-8', 'replace'), o + 1
unity_ver, off = rdstr(off)
unity_rev, off = rdstr(off)
size, cbis, ubis, flags = struct.unpack_from('>qIII', d, off)
print(f"v{ver} unity={unity_ver} rev={unity_rev} size={size} "
      f"blocksInfo={cbis}/{ubis} flags=0x{flags:x}")
```

**2. `.pak` de Unreal**

```python
import struct, sys
d = open(sys.argv[1], 'rb').read()
magic, ver, idx_off, idx_size = struct.unpack_from('<Iiqq', d, len(d)-44)
assert magic == 0x5A6F12E1, hex(magic)
print("versión", ver, "índice en", idx_off, "tamaño", idx_size)
print("mount:", d[idx_off:idx_off+80])
```

**3. IL2CPP**

En un build propio con IL2CPP, localiza `global-metadata.dat`, comprueba el magic `AF 1B B1 FA` y explica qué se recupera con él. No dumpees metadatos de terceros.

**4. Fuzzing del parser**

```bash
mkdir -p corpus crashes
cp tu_bundle corpus/seed
for i in $(seq 1 500); do radamsa corpus/seed > /tmp/case; python3 parse_bundle.py /tmp/case >/dev/null 2>&1 || cp /tmp/case crashes/case_$i; done
ls crashes | wc -l
```

Encuentra al menos un caso que rompa el parser (excepción no controlada) y **corrígelo**: valida longitudes, comprueba offsets y limita la recursión.

**5. Informe**

Mapa de contenedores, parser propio, casos que rompían y cómo se corrigieron, y un apartado de riesgo: qué validaría un motor antes de cargar un asset descargado.

## Ejercicios

1. ¿Qué diferencia un `AssetBundle` comprimido de uno sin comprimir?
2. ¿Por qué `global-metadata.dat` cambia el juego del análisis?
3. Enumera tres campos de un `.pak` que un atacante puede manipular.
4. ¿Qué validarías primero en un parser de assets?
5. ¿Modding o cheating? Dos ejemplos y su frontera.

### Soluciones

1. Los `flags` y el bloque de información: cambia el algoritmo (LZMA, LZ4) y los tamaños declarados.
2. Sin él no hay nombres ni firmas: solo direcciones y código sin contexto.
3. `indexOffset`, `indexSize` y las longitudes por entrada.
4. Longitudes y offsets antes de cualquier reserva o copia; y el desbordamiento de entero al multiplicar.
5. Modding: cambiar un modelo en un juego single-player propio. Cheating: alterar el estado en una partida online.

## Autoevaluación

1. **¿Los assets contienen lógica?** → A veces: scripts, tablas y configuración; el código suele estar aparte.
2. **¿Qué es IL2CPP?** → C# → C++ → nativo, con metadatos en un archivo aparte.
3. **¿Por qué fuzzear el parser?** → Porque es la superficie de ataque real del cliente.
4. **¿Qué licencia tienen los assets de un juego comercial?** → Propietaria; no se redistribuyen.
5. **¿Qué gana un analista leyendo assets?** → Configuración, tablas de balance y, a veces, rutas o URLs.
6. **¿Dónde está el índice de un `.pak`?** → Al final del archivo, apuntado por `FPakInfo`.

## Checklist de dominio

- **Puedo explicar**: arquitectura de motor, contenedores, IL2CPP y riesgo de los parsers.
- **Puedo hacer**: parser propio de dos formatos y fuzzearlo.
- **Puedo demostrar**: informe con mapa de contenedores y un crash corregido.

**Criterio de avance:** parser reproducible que lea dos contenedores distintos y resista entradas truncadas.

## Tiempo estimado

| Tarea | Horas |
|---|---|
| Arquitectura y Unity | 3 |
| Unreal y configuración | 2 |
| Parsers propios | 3 |
| Fuzzing y corrección | 3 |
| Informe | 1 |

## Fuentes

- [R13 free-programming-books](https://github.com/EbookFoundation/free-programming-books) (CC BY 4.0) — mapa, no contenido.
- Documentación comunitaria de formatos Unity y Unreal (**sin licencia única; verificar cada fuente**).
- Juegos open source: [SuperTuxKart](https://github.com/supertuxkart/stk-code) (GPL) y [OpenRA](https://github.com/OpenRA/OpenRA) (GPL).
- AssetRipper, UAssetGUI, Il2CppDumper: **licencias PENDIENTE DE VERIFICAR**.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
