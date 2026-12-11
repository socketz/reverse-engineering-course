# T2 — Laboratorio: tres scripts

**Nivel:** intermedio · **Duración:** 5 h · **Prerrequisitos:** 06

Los tres scripts hacen una cosa cada uno y se ejecutan igual: dentro de Ghidra o con `analyzeHeadless`. El objetivo es que el resultado sea **reproducible**: mismo binario, misma salida.

## Paso 1 — Listar funciones

`scripts/listar.py`:

```python
# Lista funciones con dirección, tamaño y número de llamadas.
fm = currentProgram.getFunctionManager()
for f in fm.getFunctions(True):
    print("%s\t%d\t%d\t%s" % (f.getEntryPoint(), f.getBody().getNumAddresses(),
                              f.getCallingConventionName(), f.getName()))
```

Ejecuta desde la GUI con el binario abierto (*Script Manager → Run*) o en headless:

```bash
$GHIDRA_HOME/support/analyzeHeadless /tmp/ghidra_proj curso \
  -import labs/calc/calc -postScript listar.py -deleteProject
```

Debe imprimir una línea por función, empezando por `entry` y siguiendo con `main`, `suma`, `resta`.

## Paso 2 — Renombrar con criterio

`scripts/renombrar.py`:

```python
from ghidra.program.model.symbol import SourceType

fm = currentProgram.getFunctionManager()
for f in fm.getFunctions(True):
    if f.getName().startswith("FUN_") and f.getBody().getNumAddresses() <= 24:
        nueva = "candidata_%s" % f.getEntryPoint()
        f.setName(nueva, SourceType.USER_DEFINED)
        print("renombrada %s -> %s" % (f.getEntryPoint(), nueva))
```

El filtro por tamaño evita renombrar stubs de biblioteca. En `calc` sin símbolos, `suma` y `resta` son las dos funciones pequeñas; el script las marca para revisarlas a mano después.

## Paso 3 — Exportar a JSON

`scripts/exportar.py`:

```python
import json

fm = currentProgram.getFunctionManager()
datos = []
for f in fm.getFunctions(True):
    datos.append({
        "nombre": f.getName(),
        "entrada": str(f.getEntryPoint()),
        "tamano": f.getBody().getNumAddresses(),
        "parametros": f.getParameterCount(),
    })

with open("/tmp/calc_funciones.json", "w") as fh:
    json.dump(datos, fh, indent=2)
print("exportadas %d funciones" % len(datos))
```

```bash
python3 -c "import json;d=json.load(open('/tmp/calc_funciones.json'));print(len(d), d[0]['nombre'])"
```

El JSON se puede diffear entre dos versiones del binario, que es la base del *patch diffing* del módulo 13.

## Paso 4 — Comprobar la reproducibilidad

Ejecuta dos veces el mismo script sobre el mismo binario y compara:

```bash
sha256sum /tmp/calc_funciones.json
# repetir y volver a calcular
```

Si el hash cambia, algo depende del orden de iteración o de la hora: elimina timestamps y ordena por dirección antes de exportar.

## Paso 5 — Medir el ahorro

Anota cuánto tarda el script y cuánto tardarías a mano en renombrar las mismas funciones. Con cien funciones la diferencia es de horas; con tres, no compensa. Automatizar tiene sentido cuando el patrón se repite.

## Para profundizar

- `analyzeHeadless` y sus opciones: `support/analyzeHeadless -help`.
- API de funciones: https://ghidra.re/ghidra_docs/api/ghidra/program/model/listing/FunctionManager.html
- El taller T3 usa el JSON como evidencia del informe.
