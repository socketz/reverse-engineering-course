# Cómo usar el curso

## Para quién es

Para alguien con base media de programación (C/C++, C#, Java o similar), uso básico de Windows y Linux y nociones de redes. Si falta algo de eso, el [módulo 00](00-nivelacion/index.md) incluye la nivelación.

No hace falta título, ni experiencia previa en reversing, ni dinero: el núcleo se hace con software libre y dos máquinas virtuales.

## Qué necesitas

- Un equipo con **virtualización** (VT-x/AMD-V), 16 GB de RAM recomendables, 80 GB libres.
- **VirtualBox** o **VMware Workstation Player**.
- **VM-A**: Ubuntu 24.04 LTS. **VM-B**: Windows 11 (ISO de evaluación oficial, 90 días).
- Red **solo-anfitrión**, sin carpetas compartidas ni portapapeles.
- Un snapshot por módulo, tomado antes de empezar.

## Método de estudio

1. **Lee la teoría del módulo** en la [ruta de aprendizaje](ruta-de-aprendizaje.md). No pasa nada si no se entiende todo: el laboratorio fija los conceptos.
2. **Ejecuta el laboratorio** en la VM. Un módulo sin laboratorio hecho no está aprobado.
3. **Responde la autoevaluación** sin mirar las soluciones. Si fallas dos o más, vuelve a la teoría.
4. **Guarda evidencia**: comandos, capturas, hashes. Usa la [plantilla de nota](anexos/plantillas/nota-estudio.md).
5. **Cierra con el checklist** de «puedo explicar / puedo hacer / puedo demostrar».

Ritmo recomendado: **17–18 h por semana**, 21 semanas de núcleo. Menos de 10 h/semana alarga el curso sin mejorar el resultado.

## Convenciones del texto

- Primera aparición de un término técnico: **castellano (inglés)**, por ejemplo «pila (stack)».
- Los nombres de herramientas, funciones, comandos y APIs **no se traducen**.
- `código` y bloques de comandos: literales, sin retocar.
- Los avisos van en cita:

> **Aviso:** así se marca algo importante.

- Las páginas traducidas o adaptadas llevan su aviso de atribución al principio. Si no lo llevan, son redacción propia.

## Convenciones de los laboratorios

- Carpeta por módulo en `labs/`, con `README.md` de resultados.
- `sha256sum` del binario **antes** de tocarlo.
- Nada de ejecutar código desconocido fuera de la VM.
- Todo lo ofensivo: contra binarios propios o material de práctica publicado, y **siempre** con la defensa documentada.

## Qué NO hacer

- Analizar software comercial o de terceros sin autorización.
- Ejecutar muestras reales fuera de una VM aislada.
- Publicar bypasses operativos de anti-cheats, EDR o DRM.
- Copiar capítulos de libros con copyright: se citan y se resumen.

## Si algo no compila o no funciona

1. Comprueba que estás en la VM correcta y con el snapshot del módulo.
2. Revisa la versión de la herramienta: el curso fija versiones en cada página.
3. Si el fallo es del material del curso, abre un issue con el comando exacto y la salida.

## Navegación

El sitio se publica con **MkDocs Material** y también se puede leer en **GitBook**. La navegación es la misma: núcleo numerado, pistas y anexos. El índice está en `docs/SUMMARY.md` y en el `nav` de `mkdocs.yml`; un script comprueba que no se desincronicen.
