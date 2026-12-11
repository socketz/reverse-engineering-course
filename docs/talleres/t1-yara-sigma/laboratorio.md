# T1 — Laboratorio: reglas que aguantan

**Nivel:** intermedio · **Duración:** 5 h · **Prerrequisitos:** 07, 13

El objetivo no es escribir una regla que detecte `calc`, sino una que detecte `calc` **y** no dispare contra media distribución. Cada paso añade una condición y se comprueba contra los dos binarios.

## Paso 1 — Preparar las muestras

```bash
cd labs/calc
make
strip -s calc -o calc.stripped
cp /usr/bin/ls ./ls.bin
sha256sum calc.stripped ls.bin
```

Anota los hashes: son la identidad de la muestra y van en el informe.

## Paso 2 — Primera regla, la más ingenua

Crea `reglas/calc.yar`:

```yara
rule calc_ingenua {
    meta:
        autor = "tu nombre"
        fecha = "2026-12-11"
    strings:
        $s1 = "uso: %s <n>"
    condition:
        $s1
}
```

```bash
yara reglas/calc.yar calc.stripped
yara reglas/calc.yar ls.bin
```

Debe coincidir con `calc_ingenua calc.stripped` y no imprimir nada para `ls.bin`. Una cadena de formato es un indicador débil: cualquier programa con el mismo mensaje dispararía.

## Paso 3 — Añadir contexto

```yara
rule calc_contexto {
    meta:
        autor = "tu nombre"
        descripcion = "binario de practicas del curso"
    strings:
        $s1 = "uso: %s <n>"
        $s2 = { 48 8d 04 37 }        // lea rax,[rdi+rsi]
    condition:
        $s1 and $s2 and filesize < 100KB
}
```

`$s2` es la firma de `suma_asm` compilada. La condición de tamaño descarta ejecutables grandes que casualmente contengan la cadena.

## Paso 4 — Falso positivo deliberado

Compila una variante que imprima el mismo mensaje pero no sume:

```bash
gcc -O0 -no-pie -fno-pie -x c - -o falso <<'EOF'
#include <stdio.h>
int main(void) { fprintf(stderr, "uso: %s <n>\n", "x"); return 1; }
EOF
yara reglas/calc.yar falso
```

Si `calc_contexto` no dispara, la condición de bytes está haciendo su trabajo. Si dispara, ajusta: el problema no es YARA, es que la regla describe una cadena y no un comportamiento.

## Paso 5 — De fichero a evento

Crea `reglas/proceso.yml`:

```yaml
title: Ejecucion de calc con argumento numerico
id: 5f1c2a10-0000-4000-8000-000000000001
status: experimental
logsource:
  category: process_creation
  product: linux
detection:
  selection:
    Image|endswith: '/calc'
    CommandLine|re: '^\./calc [0-9]+$'
  condition: selection
falsepositives:
  - Ejecuciones legitimas del binario del curso
level: low
```

```bash
sigma convert -t splunk reglas/proceso.yml
```

La conversión debe producir una búsqueda con `Image` y una expresion regular sobre la linea de comandos. Si falla, revisa la indentacion: YAML no perdona.

## Paso 6 — Evaluar

Ejecuta las dos reglas contra el resto de binarios de `labs/calc` y anota cuántos disparan. Una regla que detecta todo no detecta nada.

Entrega en el informe: hashes, reglas, resultados de las pruebas y una frase explicando qué **no** cubre la detección.

## Para profundizar

- Guía de escritura de reglas: https://yara.readthedocs.io/en/stable/writingrules.html
- Repositorio de reglas Sigma: https://github.com/SigmaHQ/sigma
- Módulo 10, donde estas reglas se conectan con la telemetría.
