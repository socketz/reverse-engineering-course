# El writeup: documentar el reto y la mitigación

**Nivel:** principiante · **Duración:** 3 h · **Prerrequisitos:** 07/02, 07/04

```text
$ grep -n "^#" ejemplo-writeup.txt
1:# Writeup: crackme3 (acumulador de 8 bits)
3:## Objetivo
8:## Entorno
14:## Resumen
26:## Evidencia
37:## Pasos
54:## Mitigación
62:## Conclusión
```

Un reto resuelto sin documentar se olvida pronto y no se puede revisar por nadie más. Un writeup no es un diario personal: es el informe mínimo que permite a otra persona reproducir la solución y entender por qué es exactamente la solución. Esta página enseña la estructura con un ejemplo real, `crackme3`, resuelto en 07/02, y añade la parte que casi nunca se escribe: la mitigación.

## Qué vas a saber hacer

- Escribir un writeup con objetivo, entorno, resumen, evidencia, pasos, mitigación y conclusión.
- Anotar la evidencia con direcciones y comandos reproducibles.
- Distinguir la solución de la mitigación.
- Evaluar un writeup con una rúbrica sencilla.
- Evitar los errores que hacen inútil un informe.

## El artefacto

`docs/assets/codigo/ejemplo-writeup.txt` es el informe completo de `crackme3`.

```bash
grep -n "^#" docs/assets/codigo/ejemplo-writeup.txt
wc -w docs/assets/codigo/ejemplo-writeup.txt
```

Salida:

```text
1:# Writeup: crackme3 (acumulador de 8 bits)
3:## Objetivo
...
408 docs/assets/codigo/ejemplo-writeup.txt
```

## Paso 1 — Identidad y entorno

```bash
sha256sum labs/crackme/crackme3
file labs/crackme/crackme3 | cut -c1-90
labs/calc/protections.sh labs/crackme/crackme3
```

**Antes de ejecutarlo.** El informe debe permitir saber exactamente qué binario se analizó y en qué condiciones. ¿Qué tres datos bastan?

**Qué deberías ver.**

```text
8a67ac10...  labs/crackme/crackme3
crackme3: ELF 64-bit LSB executable, x86-64, version 1 (SYSV), dynamically linked, ...
crackme3 tipo=EXEC  pila=RW   canario=0 fortify=0 bind_now=0
```

Hash (identidad), tipo (ELF x86-64, `EXEC`), y protecciones (`EXEC`, `RW`, sin canario, sin `bind_now`). Con esas tres líneas otra persona sabe si está mirando el mismo fichero y qué esperar del análisis. Sin ellas, un «me salió la flag» no es reproducible.

El hash importa también cuando se publican retos: dos versiones de un crackme con el mismo nombre y distinto hash son retos distintos.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué el hash es parte del entorno y no un detalle?</summary>

Porque identifica el fichero exacto; un análisis sobre otro build no es reproducible.

</details>

## Paso 2 — El esqueleto

```bash
grep -n "^##" docs/assets/codigo/ejemplo-writeup.txt
```

**Antes de ejecutarlo.** Un writeup tiene secciones fijas. ¿Cuáles son las siete del ejemplo?

**Qué deberías ver.**

```text
3:## Objetivo
8:## Entorno
14:## Resumen
26:## Evidencia
37:## Pasos
54:## Mitigación
62:## Conclusión
```

El **objetivo** dice qué se pedía, en una o dos frases. El **entorno** da herramientas, versión del binario y protecciones. El **resumen** es la respuesta: la clave y la fórmula, para quien solo quiere el resultado. La **evidencia** es la tabla de hallazgos con direcciones. Los **pasos** son los comandos que reproducean la solución. La **mitigación** dice cómo se arreglaría. La **conclusión** cierra con una frase y lo que se ha aprendido.

Ese orden no es rígido, pero tenerlo fijo hace que todos los informes se lean igual de rápido y que el evaluador encuentre siempre lo que busca. El resumen ejecutivo antes de la evidencia es la parte que más se agradece: un lector técnico puede leer el resumen y saltarse los pasos si confía.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué sección permite a quien no va a leer los pasos entender el resultado?</summary>

El resumen.

</details>

## Paso 3 — La evidencia, con direcciones

```bash
objdump -d -M intel labs/crackme/crackme3 | grep -E "shl|sub +eax,edx|mov +BYTE PTR \[rbp-0x1\]|0x402008" | head -6
```

**Antes de ejecutarlo.** La evidencia son las instrucciones que sostienen la conclusión. ¿Cuáles son?

**Qué deberías ver.**

```text
  401170:	c6 45 ff 00         	mov    BYTE PTR [rbp-0x1],0x0
  401184:	c1 e0 03            	shl    eax,0x3
  401187:	29 d0               	sub    eax,edx
  40119b:	88 45 ff            	mov    BYTE PTR [rbp-0x1],al
  4011a2:	48 05 08 20 40 00   	add    rax,0x402008
```

Cinco líneas que sostienen toda la solución (la primera es la inicialización del acumulador a cero): la multiplicación por 7, el almacén del acumulador y la tabla. En la tabla del informe se anotan con su dirección, lo que permite a otro lector comprobarlas sin repetir todo el análisis.

Una evidencia sin dirección es una opinión («hay un bucle que suma»); con dirección es un hecho comprobable («en `0x401184` el bucle multiplica por 7»). En informes de vulnerabilidad reales, la dirección y el byte del parche son lo que se pide.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué dirección se cita para la multiplicación por 7 y qué instrucciones la forman?</summary>

<code>0x401184</code>; <code>shl eax,0x3</code> y <code>sub eax,edx</code>.

</details>

## Paso 4 — Reproducir la solución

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

**Antes de ejecutarlo.** Los pasos deben poder copiarse y pegarse. ¿Qué produce el script?

**Qué deberías ver.**

```text
algoritmo
Correcto: bienvenido
```

El script y la comprobación son los pasos reproducibles: alguien con el binario y el informe llega a la misma salida. En el writeup del ejemplo, el script está en el bloque del paso 4, no en una captura de pantalla.

Esa es la diferencia entre un writeup y un relato: el relato cuenta «leí el bucle y saqué la clave»; el writeup da la tabla, el script y la línea que lo confirma. La captura de pantalla se puede añadir, pero nunca sustituye al comando.

Ese orden —primero el script, después la comprobación— también ayuda al que revisa: ve la respuesta y puede parar ahí si solo le interesaba el resultado, o seguir para comprobar los pasos si va a reproducirlo.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué se incluye el comando de verificación además del script?</summary>

Porque confirma que la clave deducida es la que el binario acepta.

</details>

## Paso 5 — La mitigación

```bash
gcc -O2 -fstack-protector-strong -fPIE -pie -Wl,-z,now -Wl,-z,relro -D_FORTIFY_SOURCE=2 labs/crackme/crackme3.c -o /tmp/c3p
./labs/calc/protections.sh /tmp/c3p
```

**Antes de ejecutarlo.** La mitigación responde a «¿cómo se habría evitado?». ¿Qué cambia al compilar con protecciones?

**Qué deberías ver.**

```text
/tmp/c3p tipo=DYN   pila=RW   canario=0 fortify=1 bind_now=1
```

El binario pasa a ser PIE (`DYN`), con Fortify (`fortify=1`) y RELRO total (`bind_now=1`). Eso encarece un parche trivial como el de 07/02 y hace que `main` no tenga una dirección fija. Pero no impide invertir la fórmula: mientras la tabla y el algoritmo estén en el binario, el secreto es recuperable. La mitigación de verdad no es de compilación: es no poner el secreto en el cliente.

Esa honestidad es parte del informe técnico escrito. Una mitigación que solo «complica» se escribe como lo que es, no como una solución.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué mitigación impide de verdad recuperar la clave en un crackme?</summary>

Ninguna de compilación; solo sacar el secreto del cliente o usar un protocolo con servidor.

</details>

## Paso 6 — La rúbrica

```bash
wc -w docs/assets/codigo/ejemplo-writeup.txt
grep -c "^##" docs/assets/codigo/ejemplo-writeup.txt
```

**Antes de ejecutarlo.** ¿Cómo se autoevalúa un writeup? ¿Por qué se mide en palabras y secciones?

**Qué deberías ver.**

```text
408 docs/assets/codigo/ejemplo-writeup.txt
7
```

Cuatrocientas palabras y siete secciones para un binario de veinte líneas. La rúbrica que se puede aplicar es:

| Criterio | Qué se busca | Puntos |
|---|---|---|
| Identidad | hash, arquitectura y protecciones | 1 |
| Resumen | clave y fórmula en dos frases | 2 |
| Evidencia | direcciones concretas, no adjetivos | 3 |
| Reproducible | comandos que se copian y dan el mismo resultado | 3 |
| Mitigación | cómo se arregla y su límite | 1 |
| Total | | 10 |

El criterio que más pesa es «reproducible»: si los comandos se copian y la salida coincide, el informe sirve. Los adjetivos como «rápido», «fácil» u «obvio» no suman absolutamente nada de puntos en la rúbrica final de evaluación del informe técnico escrito.

La rúbrica sirve para dos cosas. Para autoevaluarse antes de dar un reto por terminado, y para comparar informes cuando se revisan en grupo. No es una nota: es una lista de lo que falta. Si un writeup no tiene la columna de entorno, ya se sabe qué preguntar sin leer el resto.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué criterio exige que otra persona pueda repetir el análisis?</summary>

«Reproducible».

</details>

## Errores que hacen inútil un informe

Hay cinco formas de estropear un writeup sin escribir nada falso. La primera es no poner la dirección de lo que se afirma: «la función compara con una tabla» no se puede comprobar; «en `0x4011a2` carga la tabla de `0x402008`» sí. La segunda es mezclar la solución con el proceso: un informe que cuenta doce intentos fallidos antes de la clave obliga a leerlo entero para encontrar la respuesta.

La tercera es la captura de pantalla sin texto: si la imagen no se puede copiar, no se puede reproducir. La cuarta es no decir cómo se compiló el binario: las mismas instrucciones no aparecen con `-O0` y con `-O2`, y un lector que compile distinto no verá las direcciones que se citan. La quinta es omitir la mitigación: un writeup que solo dice cómo se rompe algo es la mitad del trabajo que se espera de un analista.

Cada uno de esos errores tiene la misma corrección: escribir pensando en que el lector tiene el binario y el informe, y nada más. Si con eso no llega a la solución, el informe está incompleto.

## Lo que acabas de aprender

Un writeup es el informe del reto: objetivo, entorno con hash y protecciones, resumen, evidencia con direcciones, pasos reproducibles, mitigación y conclusión. Scripts y comandos van en el texto, no solo en capturas. La mitigación se escribe con su límite: hay ataques que las protecciones de compilación no paran.

Documentar así hace que el trabajo se pueda revisar por otra persona, que el siguiente reto se aborde con el método ya ordenado y que la mitigación se entienda como una decisión de diseño tomada a conciencia y no como una lista de banderas de compilador.

## Ejercicios

1. Reescribe el writeup de `crackme` (07/01) con esta estructura y no más de 400 palabras.
2. Añade al de `crackme3` una sección de ajuste: qué harías distinto con `-O2`.
3. Escribe la mitigación de `ret2win` (07/04) y comprueba con `protections.sh` que el binario recompilado la tiene.

## Para profundizar

- [Crackme propio](01-crackme-propio.md), [Leyendo el bucle](02-leyendo-codigo.md) y [ret2win](04-rop-emporium.md).
- [Protecciones](../04-sistemas-operativos/08-protecciones.md).
- El ejemplo completo en `docs/assets/codigo/ejemplo-writeup.txt`.

## Fuentes

- Salidas capturadas con GCC 14.2.0, binutils y Python 3.13 sobre `labs/crackme/crackme3`.
- `docs/assets/codigo/ejemplo-writeup.txt`, escrito para este curso.
