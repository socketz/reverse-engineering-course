# Licencias y traducción: qué se puede, qué no y qué haría falta

> **Actualización:** se adoptó la opción B. El contenido del curso pasa a **CC BY-NC-SA 4.0** (código MIT), lo que desbloquea R07, R02 y los cursos OST2 con NC. Este documento se conserva como razonamiento y para los dos casos que siguen cerrados: obras **sin licencia** y obras **propietarias**.

## 1. El principio que lo explica todo

Traducir es **crear una obra derivada**, y eso es un derecho exclusivo del autor. Una licencia CC no te da "acceso al texto": te da permiso bajo condiciones. Si la condición es **NoComercial (NC)**, la traducción puede existir, pero **hereda el NC**.

El choque, cuando lo hay, no es la traducción: es que **CC BY-SA 4.0 sin NC permite a cualquiera usar el material comercialmente**. Como este repositorio es BY-NC-SA, una adaptación de un recurso BY-SA tendría que seguir siendo BY-SA y aquí no puede: por eso esos recursos se citan y se parafrasean, sin traducir ni copiar.

## 2. Qué permite cada licencia, en la práctica

| Licencia del original | ¿Traducir? | ¿Publicar la traducción bajo BY-SA? | Qué haría falta para publicarla aquí |
|---|---|---|---|
| CC BY 4.0 | Sí | **Sí**, con atribución | Nada |
| CC BY-SA 4.0 | Sí | Sí (misma licencia) | Nada |
| Apache-2.0 | Sí | Sí (con `NOTICE` y cambios declarados) | Nada |
| MIT / BSD estándar | Sí | Sí | Nada |
| Unlicense / dominio público | Sí | Sí | Nada |
| **CC BY-NC-SA 4.0** (R07) | Sí | **Sí**, la adaptación queda NC | Nada: el repo ya es BY-NC-SA |
| **BSD-3 con cláusula NC** (R02) | Sí, uso no comercial | **Sí** | Conservar aviso de copyright y no endoso |
| **CC BY-NC** (algún curso OST2) | Sí | **Sí** | Atribución; sin ShareAlike en ese curso |
| **Sin licencia** (R16) | **No** | **No** | Permiso escrito del autor (o licencia abierta nueva) |
| **Propietaria** (R09, R10, R14, R17) | No | No | Contrato de licencia; en la práctica, no |

## 3. Las cinco opciones reales

### A. Mantener BY-SA y no traducir los NC (situación actual)
- **Coste:** 0 €, 0 h de gestión.
- **Pierdes:** traducción de R07 (0xAX/asm), R02 (ghidra-101) y cursos OST2 con NC.
- **Ganas:** el repo sigue siendo reutilizable por cualquiera, incluso comercialmente, y la licencia es simple de explicar.
- **Mitigación:** el contenido original en castellano ya cubre esos temas (módulos 02 y 06).

### B. Cambiar el contenido a CC BY-NC-SA 4.0 — **ADOPTADA**
- **Desbloquea:** R07 (misma licencia), R02 (NC compatible, conservando su aviso BSD y sin atribuir endoso), OST2 con NC. **Ya en vigor** (ver `licencia-del-curso.md`).
- **Coste:** el curso deja de poder usarse comercialmente por terceros; cualquier derivado hereda NC. Si algún día quisieras publicar un libro o un curso de pago basado en esto, tendrías que rehacerlo.
- **Ojo:** no desbloquea lo propietario. NetAcad y Stallings siguen cerrados.
- **Cómo se hace:** una línea en `LICENSE` y el aviso en el README. Irreversible en la práctica (no se puede "volver" a BY-SA con lo ya traducido).

### C. Mixto: BY-SA + páginas marcadas NC
- **Desbloquea:** lo mismo que B, manteniendo el resto abierto.
- **Coste:** complejidad real. Cada página necesita su propio aviso, el README debe explicar la excepción, y cualquiera que reutilice el repo tiene que comprobar página a página. Además, la marca "curso abierto" deja de ser del todo cierta.
- **Cuándo tiene sentido:** si el objetivo fuera traducir **todo** R07 y R02 y no te importara la limpieza legal.
- **Cómo se haría:** front-matter `licencia: CC BY-NC-SA 4.0` + banner visible + sección en `LICENSE` que liste las excepciones.

### D. Pedir permiso (la vía limpia para seguir en BY-SA)
- **A quién:** al autor de 0xAX/asm, a LLNS (`softwarelicensing@llnl.gov`) y al autor de R16.
- **Qué pedir:** permiso para publicar una **traducción al español bajo CC BY-SA 4.0**, o una licencia dual.
- **Coste:** 0 €, respuesta incierta, entre días y silencio.
- **Probabilidad:** moderada en proyectos personales (0xAX, R16); baja en un laboratorio nacional (LLNS).
- **Si dicen que sí:** se guarda el correo en `docs/anexos/permisos/` y se traduce con esa nota.

### E. Citar sin traducir (siempre disponible)
- Se pueden incluir **fragmentos breves** con fines de cita, análisis o crítica, con autor y fuente. Es lo que permite el derecho de cita (en España, art. 32 TRLPI; **verificar el texto vigente**).
- **No** permite traducir capítulos completos ni reproducir la estructura de la obra.
- Es lo que hace el curso hoy: resumen propio + enlace + cita puntual.

## 4. Qué NO desbloquea ninguna licencia

- **NetAcad, Stallings, JavaRush, Cybrary**: son obras propietarias. Ninguna licencia abierta del repo te da derecho a traducirlas. Solo un contrato con el titular, que no se firma para un curso personal.
- **Contenido de un juego comercial**: assets, código y textos son del publisher. Se analizan, no se redistribuyen.
- **Muestras de malware**: la licencia del repo no cubre su redistribución; además hay normativa específica. Se citan por hash, no se alojan.

## 5. Recomendación

**A + D.** Mantener BY-SA y enviar tres correos pidiendo permiso. Si alguno concede, se traduce ese recurso y se anota el permiso. Si ninguno contesta, el curso ya está completo sin ellos, porque la teoría propia cubre el temario.

**No recomiendo B ni C** salvo que el objetivo pase a ser "traducir literalmente R07 y R02", porque el precio es perder la licencia abierta y complicar el repo para ganar dos recursos que ya están resumidos.

## 6. Plantilla de petición de permiso (inglés)

```
Subject: Permission to translate your course into Spanish (non-profit, CC BY-SA)

Hello [name],

I am building a free, non-commercial Spanish-language course on reverse
engineering (no sales, no ads), published as an open repository.

I would like to translate [resource] into Spanish and publish the
translation with attribution, under CC BY-SA 4.0 — the same license family
as your work, but without the NonCommercial restriction.

Would you be willing to grant permission for a Spanish translation under
CC BY-SA 4.0, or to dual-license the relevant parts? If you prefer, I can
publish it under your current license and keep the repository's main
license separate, with a clear notice on those pages.

If you agree, I will credit you as the original author, link to the
original and state the changes made. A one-line reply confirming the
permission is enough for my records.

Thank you for making [resource] available.
[Name] — [repo URL]
```

## 7. Plantilla en castellano (para autores hispanohablantes)

```
Asunto: Permiso para traducir [obra] al castellano (curso gratuito, CC BY-SA)

Hola [nombre]:

Estoy preparando un curso gratuito y sin ánimo de lucro sobre ingeniería
inversa, publicado como repositorio abierto en castellano.

Me gustaría traducir [obra] y publicar la traducción con atribución bajo
CC BY-SA 4.0, manteniendo el enlace al original y señalando los cambios.

¿Te parecería bien autorizarlo por escrito? Con una respuesta confirmando
el permiso me basta para dejarlo documentado en el repositorio.
```

## 8. Registro de permisos

| Recurso | Solicitado | Respuesta | Fecha | Documento |
|---|---|---|---|---|
| R07 0xAX/asm | — | — | — | — |
| R02 ghidra-101 (LLNS) | — | — | — | — |
| R16 covert channels | — | — | — | — |
