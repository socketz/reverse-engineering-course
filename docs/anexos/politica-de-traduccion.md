# Política de traducción

**Decisión:** el sitio se publica en **castellano**. Todo lo que la licencia permita traducir, se traduce. Lo que no, se cita, se resume con palabras propias y se enlaza. El contenido va bajo **CC BY-NC-SA 4.0** y el código bajo **MIT** (ver `licencia-del-curso.md`).

## 1. Regla de oro

> Traducir es **crear una obra derivada**. Solo se puede derivar de lo que lo autoriza.

La licencia del original manda. Con el repositorio en **BY-NC-SA**, las obras NC ya encajan; lo que sigue fuera es lo **sin licencia** y lo **propietario**, porque ahí no hay permiso que heredar.

## 2. Qué se traduce y qué no

> Si te preguntas «¿qué licencia haría falta para traducir lo que falta?», la respuesta corta está en `licencias-y-traduccion.md`: ninguna lo desbloquea todo; hay que elegir entre cambiar la licencia del repo, pedir permiso al autor, o no traducir.

| Licencia del original | ¿Traducir? | ¿Publicar la traducción bajo BY-SA? | Condición |
|---|---|---|---|
| **CC BY 4.0** | Sí | Sí | Atribución, enlace a la licencia e indicación de cambios |
| **CC BY-SA 4.0** | Sí | Sí (misma licencia) | Atribución y ShareAlike |
| **Apache-2.0** | Sí | Sí | Conservar `LICENSE`/`NOTICE` y declarar modificaciones |
| **MIT / BSD-2 / BSD-3 estándar** | Sí | Sí | Conservar aviso de copyright |
| **Unlicense / dominio público** | Sí | Sí | Cortesía: citar autoría |
| **CC BY-NC / CC BY-NC-SA** | **Sí** | **Sí** (la adaptación queda NC) | Atribución y ShareAlike; el repo ya es NC |
| **BSD-3 con cláusula no comercial** | **Sí**, uso no comercial | **Sí** | Conservar aviso de copyright y no endoso; repo NC |
| **AGPL / GPL (código)** | No se copia | — | Se usa como herramienta; nunca se incorpora |
| **Sin licencia declarada** | **No** | **No** | Todos los derechos reservados: solo enlace |
| **Propietario (libros, plataformas)** | **No** | **No** | Resumen propio, sin reproducir estructura ni texto |

## 3. Inventario traducible (resumen)

Detalle y horas en `plan-de-traduccion.md`.

**Se traduce**
- **R01** mytechnotalent/Reverse-Engineering — Apache-2.0. Núcleo del curso.
- **R07** 0xAX/asm — CC BY-NC-SA 4.0. Ahora compatible con la licencia del repo.
- **R02** ghidra-101 — BSD-3 no comercial. Compatible en uso no comercial, conservando su aviso.
- **R03** FLARE Learning Hub — Apache-2.0.
- **R04** dsasmblr/game-hacking — Unlicense (solo el texto propio del repo, no los enlaces externos).
- **R24** RISC-V Assembly Programmer's Manual — CC BY 4.0.
- **Microsoft Learn** (PE format, WinDbg, ETW, WDK) — CC BY 4.0, repos `MicrosoftDocs/*` verificados.
- **Cursos OST2 con licencia CC BY o BY-SA** — hay que comprobar la ficha de cada uno.

**No se traduce (solo enlace + resumen original)**
- **R16** covert channels: **sin licencia**, todos los derechos reservados. No hay permiso que heredar.
- **R09, R10, R14, R17**: propietarios.
- **R12**: ya está en castellano; se enlaza.
- Muestras de malware y assets de juegos comerciales: se citan, no se traducen ni se redistribuyen.

## 4. Cómo se traduce (procedimiento)

1. **Verificar licencia** en la fuente primaria y anotarla en `auditoria-recursos.md`. Sin licencia clara, no se traduce.
2. **Descargar el original** y guardar el hash y la fecha de la versión traducida (para poder citar la versión exacta).
3. **Traducir por secciones**, no de golpe. Cada sección se cierra antes de empezar la siguiente.
4. **Terminología**: usar el `glosario.md`. Primera aparición de un término técnico: castellano con el inglés entre paréntesis, p. ej. «pila (stack)».
5. **No tocar el código**: bloques, comandos y rutas se copian literalmente. Solo se traducen los comentarios si el original los tiene en inglés y el código es propio o libre.
6. **No añadir afirmaciones**: si el original dice algo dudoso, se traduce y se añade una nota «según la fuente». No se "mejora" el contenido ajeno.
7. **Revisión en dos pasadas**: una de fidelidad (¿dice lo mismo?) y otra de castellano (¿se entiende?). La segunda la puede hacer otra persona o una relectura en voz alta.
8. **Marcar la página** con el aviso de adaptación y la licencia.
9. **Enlazar el original** siempre, con la versión y la fecha.

## 5. Formato de atribución (obligatorio)

Al inicio de cada página traducida:

```
> **Adaptación al castellano.** Original: «Título de la obra», de Autor,
> publicado en https://… bajo licencia CC BY 4.0
> (https://creativecommons.org/licenses/by/4.0/).
> Traducción y adaptación: [nombre], 2026. Cambios: traducción al español,
> reorganización de ejemplos y omisión de las secciones X e Y.
> Esta adaptación se distribuye bajo CC BY-SA 4.0.
```

Para Apache-2.0, añadir al final de la página:

```
> Este material incluye contenido adaptado de [proyecto], licenciado bajo
> Apache License 2.0. Se han realizado modificaciones (traducción y
> reorganización). Copia de la licencia: [enlace].
```

## 6. Traducción automática: permitida como borrador, nunca como resultado

- Se puede usar un traductor automático para el primer borrador.
- **Obligatorio** revisar a mano: la traducción automática destroza términos técnicos («stack» → «pila de la pila»), invierte el sentido de negaciones y traduce identificadores.
- Prohibido publicar texto sin revisar. Un error técnico en un curso de reversing cuesta horas de confusión.
- Señal de alarma: si una frase traducida no se puede explicar en voz alta, está mal traducida.

## 7. Control de calidad

- [ ] Licencia verificada y anotada.
- [ ] Aviso de adaptación al inicio.
- [ ] Enlace al original, a la versión y a la licencia.
- [ ] Glosario respetado (término + inglés entre paréntesis la primera vez).
- [ ] Código y comandos intactos.
- [ ] Sin afirmaciones nuevas.
- [ ] Revisión de fidelidad y de estilo.
- [ ] Enlaces relativos funcionando en MkDocs y en GitBook.

## 8. Qué pasa si una licencia cambia

Si un recurso cambia de licencia o desaparece, se retira la traducción y se deja el enlace con nota. Se guarda el historial en Git: la fecha del commit es la prueba de qué licencia regía cuando se tradujo.
