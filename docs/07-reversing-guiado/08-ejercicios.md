# Ejercicios del módulo 07: cinco cálculos de retos

**Nivel:** intermedio · **Duración:** 2 h · **Prerrequisitos:** 07/01 a 07/07

```text
$ sha256sum rop/ret2win
6071cd183f1255daea051127dd272e325306028846d1da9b95ea2d69e9850223  rop/ret2win
$ objdump -d -M intel rop/ret2win | grep "sub.*rsp,0x20"
  40115b:	48 83 ec 20          	sub    rsp,0x20
$ python3 -c "print(0x20 + 8)"
40
```

Un offset, una dirección, una clave, un XOR y un hash: cinco cuentas que aparecen en todo reto de reversing. Cada una se hace con una herramienta distinta y cada una se comprueba ejecutando. Esta página las resuelve sobre los artefactos del módulo.

## Qué vas a saber hacer

- Calcular a mano el offset de un desbordamiento desde el listado.
- Sacar la dirección de una función por `nm` o por `objdump`.
- Resolver una clave a partir de una tabla y una fórmula.
- Invertir un XOR con tabla.
- Identificar un adjunto con `sha256sum`.

## Paso 1 — El offset del desbordamiento

```bash
objdump -d -M intel rop/ret2win | grep -E "sub +rsp,0x20|lea +rax,\[rbp-0x20\]|call.*fgets"
python3 -c "print(0x20 + 8)"
```

**Antes de ejecutarlo.** `buf` está en `[rbp-0x20]` y `fgets` escribe hasta 255 bytes. ¿Cuántos bytes hacen falta para llegar al retorno?

**Qué deberías ver.**

```text
  40115b:	48 83 ec 20          	sub    rsp,0x20
  401170:	48 8d 45 e0          	lea    rax,[rbp-0x20]
  40117c:	e8 cf fe ff ff       	call   401050 <fgets@plt>
40
```

32 bytes de búfer (`0x20`) más 8 del `rbp` guardado dan 40. El `sub rsp,0x20` reserva el búfer y `lea rax,[rbp-0x20]` es la dirección que se le pasa a `fgets`. Es la cuenta que la página 07/04 confirmó en `gdb` con un patrón de `A` y `B`.

Esa misma cuenta, en un reto, es la primera cifra que se anota en la ficha: el relleno del payload.

Ese paso, en un reto real, se hace con una calculadora a mano o con un script; lo que nunca se hace es probar payloads «a ciegas» cambiando el número de `A`. Con el listado y la cuenta, el primer intento tiene que funcionar.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué se suman 8 bytes al tamaño reservado con `sub rsp,0x20`?</summary>

Porque el &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;rbp&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; guardado está entre el búfer y la dirección de retorno, y ocupa 8 bytes.

</details>

## Paso 2 — La dirección de la función objetivo

```bash
nm rop/ret2win | grep -E " T (win|vulnerable)"
objdump -d -M intel rop/ret2win | sed -n '/<win>:/,/ret/p' | head -4
```

**Antes de ejecutarlo.** `win` no se llama en ningún sitio. ¿Cómo se localiza?

**Qué deberías ver.**

```text
0000000000401157 T vulnerable
0000000000401146 T win
```

```text
0000000000401146 <win>:
  401146:	55                  	push   rbp
  401147:	48 89 e5            	mov    rbp,rsp
  40114a:	bf 04 20 40 00      	mov    edi,0x402004
```

La dirección es `0x401146`. En un binario sin símbolos no habría `nm`; se buscaría por la cadena que imprime (`0x402004`) con `axt` o con `objdump -s`, como en 06/06.

Que la dirección valga lo mismo en cada ejecución depende de que el binario no sea PIE; si lo fuera, habría que filtrarla primero (07/04, protección PIE).

Y si el reto estuviera `stripped` sin DWARF, esa dirección se encontraría mirando qué función carga la dirección de la cadena de la flag y qué funciones llaman a `puts`; es el mismo trabajo que en 06/06, con una dirección menos a mano.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dirección tiene `win` y por qué es fija?</summary>

<code>0x401146</code>; es fija porque el binario es <code>EXEC</code> y no PIE.

</details>

## Paso 3 — La clave de `crackme3`

```bash
python3 - <<'EOF'
o = [0x61, 0x13, 0xec, 0xe3, 0xa7, 0xfa, 0x4a, 0x73, 0x94]
acc = 0
r = []
for t in o:
    r.append((t - 7 * acc) & 0xff)
    acc = t
print(bytes(r).decode())
EOF
./labs/crackme/crackme3 algoritmo
```

**Antes de ejecutarlo.** La fórmula es `objetivo[i] = (acc * 7 + s[i]) & 0xff`, con `acc` igual al objetivo anterior. ¿Qué da la inversión?

**Qué deberías ver.**

```text
algoritmo
Correcto: bienvenido
```

`algoritmo`. El detalle que hace que salga: `acc` se actualiza con `objetivo[i]` y no con el carácter calculado. Si se actualizara con el carácter, el segundo carácter saldría mal y el resto también.

Esa inversión supone que la fórmula es reversible. Si en lugar de sumar y multiplicar hubiera un `&` con una máscara que borra bits, la inversión no sería única y habría que probar candidatos carácter a carácter; es lo que se llama fuerza bruta y solo es viable en retos cortos.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el primer carácter es `0x61`?</summary>

Porque el primer byte del objetivo (&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0x61&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;) es &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;0*7 + 0x61&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; y se despeja directamente.

</details>

## Paso 4 — El XOR de `crackme2`

```bash
python3 - <<'EOF'
c = bytes([0x29, 0x69, 0x39, 0x28, 0x69, 0x2e, 0x7b])
print(bytes(b ^ 0x5a for b in c).decode())
EOF
./labs/crackme/crackme2 s3cr3t!
```

**Antes de ejecutarlo.** El listado de `crackme2` hacía `movzx`, `xor eax,0x5a` y comparaba con la tabla. ¿Qué clave sale?

**Qué deberías ver.**

```text
s3cr3t!
Correcto: bienvenido
```

Siete bytes, siete caracteres. La comprobación de longitud (`cmp rax,0x7`) dice cuántos aplicar antes de tiempo. Si la tabla tuviera un byte de más, el XOR daría un carácter de relleno que no forma parte de la clave.

Ese caso —XOR con constante y tabla corta— es el ejemplo más simple de cifrado reversible y se ve igual en retos, en malware y en licencias comprobadas con una simple operación. La forma de resolverlo siempre es la misma: localizar la tabla y la constante, y aplicar la operación.

<details class="checkpoint">
<summary>Checkpoint: ¿Cuántos caracteres tiene la clave y de dónde sale el número?</summary>

Siete; longitud de la tabla y &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;cmp rax,0x7&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;.

</details>

## Paso 5 — El hash del adjunto

```bash
sha256sum rop/ret2win crackme/crackme3
ls -l labs/crackme/crackme2 | awk '{print $5}'
```

**Antes de ejecutarlo.** Antes de analizar un adjunto de un CTF se anota su hash. ¿Por qué el SHA-256 y no un tamaño o un nombre?

**Qué deberías ver.**

```text
6071cd183f1255daea051127dd272e325306028846d1da9b95ea2d69e9850223  rop/ret2win
8a67ac10ebf9f98cf99af10069829f3445320aab2fe92dddbbe8e117ec897a73  crackme/crackme3
```

Son hashes completos, no prefijos. El nombre del fichero se cambia con `mv`; el tamaño se repite entre builds; el hash identifica el contenido. Un writeup con el hash completo permite a otro comprobar que está resolviendo el mismo binario.

En la ficha de 07/06 se anota el hash, y en el writeup también. Si el adjunto cambia (un reto actualizado), el hash lo delata.

Y no solo sirve para adjuntos: el hash de un binario o de una biblioteca se usa en informes de malware, en listas de indicadores y en el inventario de un laboratorio. Tener la costumbre de calcularlo antes de tocar el fichero es la forma de saber después sobre qué se ha trabajado.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué propiedad del hash lo hace útil para identificar un fichero?</summary>

Porque cambia con cada byte del contenido y no depende del nombre.

</details>

## Cómo se corrige

Ninguna de estas cinco cuentas se corrige «de memoria». El offset se confirma con un patrón en `gdb`: se escriben 40 `A` y 8 `B` en el programa y, si al llegar al `ret` la cima de la pila vale `0x4242424242424242`, la cuenta es correcta. Si vale `0x42424242` o `0x00424242`, el relleno está mal. La dirección de la función se corrige con `nm` y, si no hay símbolos, con la búsqueda de la cadena que imprime.

La clave de `crackme3` se corrige ejecutando el binario con la clave calculada: si imprime «Correcto», la inversión está bien. Si no, el error más común es haber actualizado el acumulador con el carácter en lugar de con el valor de la tabla. La de `crackme2` se corrige igual, y además con la comprobación de longitud: si la clave tiene más o menos caracteres que la tabla, algo se ha saltado.

El hash se corrige con `sha256sum` dos veces: una sobre el fichero y otra sobre la copia que se usa en el análisis. Si no coinciden, el fichero ha cambiado o la descarga está corrupta. En un CTF esto se hace antes de empezar y se anota en la ficha.

Lo que se está entrenando no es la aritmética: es el hábito de comprobar cada número con la herramienta que lo produce. Un offset que parece bien en el papel y que no se comprueba en `gdb` es el origen de la mitad de los exploits que fallan sin explicación.

## Ejercicios propuestos

1. Cambia el búfer de `ret2win.c` a 48 bytes, recompila y calcula el nuevo offset.
2. Añade a `crackme3.c` una clave de 9 caracteres distinta, recalcula la tabla y resuelve.
3. Encuentra la dirección de `win` en un `ret2win` compilado con `-fPIE -pie` y explica por qué no sirve como en 07/04.
4. Calcula la tabla de `crackme2` para una clave de 8 caracteres con XOR `0x33`.
5. Verifica con `sha256sum -c` que un fichero descargado coincide con el hash de la ficha.

## Soluciones

1. 48 + 8 = 56 bytes: el `sub rsp` pasaría a `0x30` y el `lea` a `[rbp-0x30]`.
2. Se elige una clave, se calcula la tabla con la misma fórmula y se sustituye en el fuente; el script de inversión la devuelve.
3. La dirección depende de la carga; sin fuga no se puede escribir el payload correcto.
4. Ocho bytes de `clave ^ 0x33`, y la comprobación de longitud sería `cmp rax,0x8`.
5. `sha256sum -c ficha.sha256` imprime `OK` si coincide.

## Lo que acabas de aprender

Las cinco cuentas del módulo son las mismas que aparecen en cualquier reto y en cualquier análisis: un offset, una dirección, dos claves y un hash. Ninguna requiere una técnica nueva; todas requieren saber dónde mirar y comprobar el resultado. El offset sale del prólogo, la dirección de los símbolos o de una cadena, las claves de invertir la fórmula o el XOR, y el hash de `sha256sum`.

Con eso, el módulo 07 queda cerrado en lo que se puede hacer con los binarios del curso. Los retos públicos de las plataformas del anexo repiten estas cuentas con más capas, y el método de 07/07 es el que hay que llevarse a cada uno.

## Tabla de cuentas y comprobaciones

| Cuenta | Valor | Herramienta | Comprobación |
|---|---|---|---|
| Offset de `ret2win` | 40 | `objdump` | `gdb` con patrón |
| Dirección de `win` | `0x401146` | `nm` | `gdb` con breakpoint |
| Clave de `crackme3` | `algoritmo` | script de inversión | ejecución |
| Clave de `crackme2` | `s3cr3t!` | XOR de la tabla | ejecución |
| Hash de `ret2win` | `6071cd18…` | `sha256sum` | doble cálculo |

La tabla es la de la ficha de 07/06, pero con las comprobaciones añadidas. Anotar el valor sin la comprobación es lo que produce informes que no se pueden reproducir; anotar ambas convierte el trabajo en algo que otro puede verificar sin repetir el análisis entero.

## Para profundizar

- [Crackme propio](01-crackme-propio.md), [Leyendo el bucle](02-leyendo-codigo.md) y [ret2win](04-rop-emporium.md).
- [El writeup](07-writeup.md) para documentar estas cuentas.
- [CTF](06-ctf.md) para las reglas y la ficha.

## Fuentes

- Salidas capturadas con binutils, GDB 16.3 y Python 3.13 sobre `labs/rop/ret2win` y `labs/crackme`.
