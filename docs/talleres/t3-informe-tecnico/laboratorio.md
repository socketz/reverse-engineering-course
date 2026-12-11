# T3 — Laboratorio: documentar un parche

**Nivel:** intermedio · **Duración:** 4 h · **Prerrequisitos:** 07

El ejercicio es pequeño a propósito: parchear un binario, comprobar el efecto y escribir el informe que permita a otro repetirlo. El valor no está en el parche, está en la evidencia.

## Paso 1 — Localizar la constante

```bash
cd labs/calc
objdump -d -M intel ./calc | grep -A2 "call.*<suma>"
```

**Qué deberías ver.**

```text
  4011db: be 03 00 00 00   mov    esi,0x3
  4011e0: 89 c7            mov    edi,eax
  4011e2: e8 5f ff ff ff   call   401146 <suma>
```

`0x3` es el segundo argumento de `suma`. Cambiarlo por `0x64` (100) debe hacer que `calc 5` imprima 105.

## Paso 2 — Parchear una copia

```bash
cp calc calc_parche
r2 -q -w -c "s 0x4011db; wx be64000000; q" ./calc_parche
./calc_parche 5
```

**Qué deberías ver.**

```text
105 -2
```

La instrucción `mov esi, imm32` mide 5 bytes (`be` + 4); el parche reescribe los cuatro bytes del inmediato y conserva el opcode. Si se cambiara solo uno, la instrucción seguiría siendo válida pero con otro número.

## Paso 3 — Verificar el cambio

```bash
cmp -l calc calc_parche
```

Debe aparecer una sola diferencia: el byte del inmediato en el desplazamiento de la instrucción. Anota el offset en hexadecimal y compruébalo con:

```bash
objdump -d -M intel ./calc_parche | sed -n '/4011db/p'
```

## Paso 4 — Revertir

```bash
cp calc calc_parche.bak
r2 -q -w -c "s 0x4011db; wx be03000000; q" ./calc_parche
./calc_parche 5
```

Vuelve a `8 -2`. Un informe que no documenta la reversión deja el binario en un estado que nadie puede reproducir.

## Paso 5 — Escribir el informe

Cuatro páginas como máximo, con esta estructura:

1. Identificación: `calc`, SHA-256 de la copia original y de la parcheada.
2. Objetivo: qué se quería cambiar y por qué.
3. Procedimiento: comandos exactos, dirección, bytes antes y después.
4. Resultado: salida de `./calc_parche 5`, salida de `cmp -l`.
5. Límites: el parche no generaliza a otros binarios; solo demuestra el método.
6. Anexo: `objdump` de la zona parcheada antes y después.

## Paso 6 — Revisión cruzada

Intercambia el informe con otra persona y pídele que repita el procedimiento **sin mirar tus comandos**, solo con el anexo. Cada duda que tenga es un fallo del informe.

## Para profundizar

- Plantilla de writeup: `docs/anexos/plantillas/writeup.md`
- Módulo 07 para el flujo de parcheo con depurador.
- Módulo 10, donde el parche se convierte en el ataque que la integridad debe detectar.
