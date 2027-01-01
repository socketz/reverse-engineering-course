# Validación en servidor: cliente malo y endurecimiento

**Nivel:** avanzado · **Duración:** 3 h · **Prerrequisitos:** 11.3/01, 11.3/03

```text
$ python3 ataques.py
tipo desconocido -> b'PR\x01\x02\x16\x00error:tipo desconocido\xe3'
payload enorme -> b'PR\x01\x02\x1e\x00error:payload demasiado grande\xc7'
trama corta -> b'PR\x01\x02\x11\x00error:trama corta\xc6'
cuota 1 -> b'PR\x01\x02\x04\x00ok:a|'
cuota 4 -> b'PR\x01\x02\x14\x00error:cuota superada\x0c'
```

El servidor del laboratorio ya comprueba el checksum de cada trama que recibe del cliente en cada conexión abierta. Falta lo que se olvida: tipo, tamaño, tramas truncadas y cuotas. Esta página ataca el protocolo propio con un cliente malo y muestra cómo el servidor rechaza cada caso registrando el motivo.

## Qué vas a saber hacer

- Enumerar las validaciones mínimas de un servidor de protocolo binario.
- Construir un cliente de ataque contra tu propio servidor.
- Escribir reglas de rechazo con motivo y registro.
- Explicar qué defensa es estructural y cuál es solo un parche.

## Paso 1 — La función de validación

```bash
cd labs/protocolo
sed -n '8,22p' servidor_seguro.py
```

**Antes de ejecutarlo.** ¿En qué orden valida el servidor y qué límites usa?

**Qué deberías ver.**

```text
def validar(d, estado):
    if len(d) < 7:
        return None, "trama corta"
    ver, tipo, payload = leer(d)
    if len(payload) > MAX_LEN:
        return None, "payload demasiado grande"
    if tipo not in TIPOS:
        return None, "tipo desconocido"
    ahora = time.time()
    estado["ventana"] = [x for x in estado["ventana"] if ahora - x < 1.0]
    if len(estado["ventana"]) >= CUOTA:
        return None, "cuota superada"
    estado["ventana"].append(ahora)
    return payload, None
```

Cuatro reglas en cascada: longitud mínima, longitud máxima del payload (`MAX_LEN = 64`), tipo en la lista blanca (`TIPOS = {1}`) y cuota de tres tramas por segundo. Cada rechazo devuelve un motivo y el servidor lo registra.

El orden importa: se valida la longitud antes de parsear, porque `leer()` con una longitud imposible puede fallar o reservar de más. La cuota se comprueba al final: una trama inválida no debería gastar cuota de un cliente legítimo.

Ese `if len(d) < 7` es una cuenta: 2 de magia, 1 de versión, 1 de tipo, 2 de longitud y 1 de checksum. Sin esos siete bytes no hay trama posible, y comprobarlo antes de `leer()` evita excepciones que acabarían en un traceback del servidor.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué cuatro cosas valida `validar()` y en qué orden?</summary>

Longitud mínima, máximo del payload, tipo en lista blanca y cuota.

</details>
## Paso 2 — Tipo desconocido

```bash
(python3 servidor_seguro.py > /workspace/tmp/seg.log 2>&1 &)
sleep 0.5
python3 ataques.py
cat /workspace/tmp/seg.log
```

**Antes de ejecutarlo.** El cliente manda un tipo 99 por el puerto 50506. ¿Qué responde el servidor?

**Qué deberías ver.**

```text
tipo desconocido -> b'PR\x01\x02\x16\x00error:tipo desconocido\xe3'
payload enorme -> b'PR\x01\x02\x1e\x00error:payload demasiado grande\xc7'
trama corta -> b'PR\x01\x02\x11\x00error:trama corta\xc6'
cuota 1 -> b'PR\x01\x02\x04\x00ok:a|'
cuota 2 -> b'PR\x01\x02\x04\x00ok:a|'
cuota 3 -> b'PR\x01\x02\x04\x00ok:a|'
cuota 4 -> b'PR\x01\x02\x14\x00error:cuota superada\x0c'
cuota 5 -> b'PR\x01\x02\x14\x00error:cuota superada\x0c'
```

El tipo 99 se rechaza con `error:tipo desconocido`. El servidor de 11.3/01 no lo habría mirado; este sí, porque solo acepta los tipos que define.

Y el rechazo es una trama bien formada: el cliente puede leer el motivo, y el servidor no se cae. Ese detalle separa un servidor de juguete de uno que se puede dejar expuesto: ante basura, responde y sigue vivo.

Esa respuesta viaja como trama `PR` normal, con tipo 2 y el motivo en el payload. Usar el mismo formato para los errores evita que el cliente tenga que interpretar dos protocolos.

Ese tipo 99 no es un ataque sofisticado: es un byte. Si el servidor lo acepta, el handler recibe un tipo que no esperaba y decide qué hacer con datos que no son suyos, que es donde aparecen los fallos.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué pasa si el servidor no valida el tipo y el cliente manda 99?</summary>

Lo procesa como si fuera válido; si el handler no lo contempla, puede fallar o hacer algo inesperado.

</details>
## Paso 3 — Payload enorme y trama corta

```bash
grep rechazado /workspace/tmp/seg.log
```

**Antes de ejecutarlo.** El log de `/workspace/tmp/seg.log` muestra los motivos con los primeros bytes de cada trama. ¿Qué rechazos aparecen?

**Qué deberías ver.**

```text
rechazado: tipo desconocido 50 52 01 63 01 00 78 dd
rechazado: payload demasiado grande 50 52 01 01 64 00 41 41 41 41 41 41 41 4
rechazado: trama corta 50 52 01
```

El payload de 100 bytes (`0x64`) se rechaza porque supera `MAX_LEN = 64`; la trama `50 52 01` (solo tres bytes) se rechaza por longitud mínima. Y el log guarda los bytes iniciales, que es lo que se necesita para investigar después.

Ese registro es la mitad de la defensa: un servidor que rechaza sin registrar deja al operador sin evidencia.

Ese `50 52 01 63` del log es la trama en hex: `PR`, versión 1, tipo 99. Con los bytes se reconstruye el intento aunque el servidor no guarde el mensaje completo, que es lo que se necesita para escribir una regla de detección después.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué se registran los primeros bytes del rechazo?</summary>

Para investigar el origen y el tipo de tráfico; los bytes permiten identificar el intento.

</details>
## Paso 4 — La cuota

```bash
python3 -c "print('cuota: 3 por segundo'); print('4a y 5a -> error:cuota superada')"
```

**Antes de ejecutarlo.** El cliente manda cinco tramas válidas seguidas dentro del mismo segundo. ¿Cuántas pasan?

**Qué deberías ver.**

```text
cuota: 3 por segundo
4a y 5a -> error:cuota superada
```

Pasan tres; la cuarta y la quinta se rechazan. La cuota limita la velocidad de un cliente que, aun mandando tramas válidas, podría saturar el servidor o forzar acciones repetidas.

La ventana se implementa con marcas de tiempo: se limpian las muestras de más de un segundo y se cuenta lo que queda.

Esa ventana deslizante se puede sustituir por un contador con reinicio cada segundo, pero entonces un cliente puede mandar N al final de un segundo y N al principio del siguiente, el doble de lo previsto.

Ese estado `ventana` vive en el servidor y no viaja al cliente: es un límite que se aplica, no una opción del protocolo que el cliente pueda negociar.

<details class="checkpoint">
<summary>Checkpoint: ¿Cómo se implementa una cuota de N por segundo?</summary>

Con una lista de marcas de tiempo y contando las que caen en la última ventana.

</details>
## Paso 5 — Lo que falta por validar

```bash
python3 -c "
falta = ['autenticacion del cliente', 'numero de secuencia (seq)', 'reloj y timeout',
         'tamano maximo de recv', 'TLS si sale de localhost']
for x in falta: print('-', x)"
```

**Antes de ejecutarlo.** El servidor ya valida tipo, tamaño, truncado y cuota. ¿Qué falta?

**Qué deberías ver.**

```text
- autenticacion del cliente
- numero de secuencia (seq)
- reloj y timeout
- tamano maximo de recv
- TLS si sale de localhost
```

Sin autenticación, cualquier cliente puede hablar; sin `seq`, se puede reenviar una trama válida y repetir una acción; sin timeout, una conexión abierta consume recursos; `recv(4096)` limita lo que se lee, pero hay que repetir hasta completar la trama; y fuera de `localhost`, TLS es obligatorio.

Esa lista se convierte en una tabla de casos con resultado esperado, que es lo que se entrega cuando se audita un servidor: cada punto se puede probar con un cliente malo y apuntar el resultado.

Ese `seq` es un contador por sesión que el servidor exige creciente; un número repetido o menor se rechaza. Se complementa con un nonce si la operación no es idempotente.

<details class="checkpoint">
<summary>Checkpoint: ¿Qué permite un ataque de reenvío y qué campo lo evita?</summary>

Los ataques de reenvío; el campo &amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt;seq&amp;amp;amp;amp;amp;amp;amp;amp;amp;lt;/code&amp;amp;amp;amp;amp;amp;amp;amp;amp;gt; (más un identificador de sesión).

</details>
## Paso 6 — El límite de la defensa

```bash
python3 -c "
print('validar en el servidor: estructural')
print('ofuscar el protocolo: parche')
print('WAF o rate limit de red: complemento')"
```

**Antes de ejecutarlo.** ¿Qué defensa aguanta un cliente modificado y cuál solo lo retrasa?

**Qué deberías ver.**

```text
validar en el servidor: estructural
ofuscar el protocolo: parche
WAF o rate limit de red: complemento
```

Validar en el servidor es estructural: aunque el cliente sea modificado, el servidor no acepta lo que no debe. Ofuscar el protocolo (cambiar nombres, quitar el `PR`) solo retrasa el análisis. Un WAF o un limitador de red complementa, pero no sustituye la validación de la lógica.

Esa es la misma lección de 11.3/03 con el otro lado de la moneda: el servidor no confía en el cliente para el estado, y tampoco confía para el protocolo. En un caso la posición se aplica como orden; en el otro, la trama se valida antes de mirar el contenido.

Esa distinción se aplica también al atacante: un cliente que habla un protocolo ofuscado pero contra un servidor que valida sigue chocando con las mismas reglas, solo tarda más en descubrirlas.

<details class="checkpoint">
<summary>Checkpoint: ¿Por qué ofuscar el protocolo es un parche y no una defensa?</summary>

Porque el cliente modificado puede descubrir el protocolo; solo el servidor que valida detiene el efecto.

</details>
## Lo que acabas de aprender

Un servidor que recibe un protocolo binario valida longitud mínima y máxima, tipo en lista blanca y cuota por cliente, y registra cada rechazo con motivo y bytes. Un cliente malo contra tu propio servidor sirve para comprobar que esas reglas existen.

Y lo que falta —autenticación, `seq`, tiempo y TLS— se enumera antes de decir que el servidor está validado, porque validar es una lista que se recorre y se prueba entera.

## Cómo se corrige

Cada regla se prueba con un caso que la viole y otro que la cumpla. Si el servidor acepta un tipo inventado, la lista blanca no está; si se cae con una trama corta, falta la comprobación de longitud; si acepta ráfagas, la cuota no se aplica.

El log se corrige para que cada rechazo diga el motivo y los primeros bytes; sin eso, el rechazo existe pero no se puede auditar.

## Ejercicios

1. Añade una regla de `seq` monótona al servidor y un ataque de reenvío.
2. Baja `CUOTA` a 1 y observa la salida.
3. Añade un tipo 2 con payload fijo de 4 bytes y valida su forma.

## Para profundizar

- [Framing de un protocolo binario](01-framing.md) y [capas y netcode](03-capas-y-netcode.md).
- [Detector propio](../10-integridad/04-detector-propio.md).

## Fuentes

- Salidas capturadas con Python 3.13 sobre `labs/protocolo/servidor_seguro.py` y `ataques.py`.
- Contenido original del curso bajo CC BY-NC-SA 4.0.
