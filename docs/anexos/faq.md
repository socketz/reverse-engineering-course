# Preguntas frecuentes

## Sobre el curso

**¿Cuánto dura?**
Núcleo: 362 h (21 semanas a 17–18 h/semana). Con una pista: 446–482 h. El catálogo completo ronda las 924 h, pero eso es un plan de año largo, no un requisito.

**¿Necesito saber C++ antes de empezar?**
Sí, base media. Si no la tienes, el módulo 00 incluye nivelación y el 05 explica cómo se ve cada lenguaje compilado.

**¿Sirve para encontrar trabajo?**
Cubre las competencias que se piden a un reverse engineer: ensamblador x86-64 y ARM, Ghidra/IDA, debuggers, Windows y Linux internals, kernel, malware, parches y explotación. El capstone y el portafolio son lo que se enseña en una entrevista. No garantiza empleo: eso depende del mercado y de ti.

**¿Está atado a videojuegos?**
No. Los juegos son el hilo de ejemplos; los módulos de malware, kernel, protocolos y exploit development son generalistas. El módulo 10 (integridad y anti-cheat) se aplica a EDR y protección de producto.

## Sobre el laboratorio

**¿Puedo hacerlo en un solo equipo?**
Sí: dos VMs con red solo-anfitrión. Necesitas 16 GB de RAM para ir cómodo.

**¿Y si no tengo Windows?**
Puedes hacer casi todo en Linux; el módulo 12 (kernel Windows) y parte del 10 requieren una VM de Windows. La ISO de evaluación oficial es gratuita.

**¿Necesito hardware especial?**
Solo para la pista P7, y es opt-in: tiene ruta de 0 € con emulación (QEMU/OVMF, OP-TEE, KVM) y ruta física desde 10–20 € (Raspberry Pi Pico). Nada del núcleo exige comprar nada.

**¿Puedo usar macOS/iOS?**
El bloque existe (P4), pero es opt-in: exige hardware Apple y cuenta de desarrollador. No bloquea el avance.

## Sobre licencias

**¿Por qué CC BY-NC-SA y no BY-SA?**
Porque el curso es gratuito y no se vende, y así se pueden traducir recursos con licencia NoComercial (0xAX/asm, ghidra-101, cursos OST2 con NC) sin saltarse sus condiciones. El precio: nadie puede venderlo, tú tampoco.

**¿Puedo copiar el curso y publicarlo?**
Sí, con atribución, manteniendo la misma licencia y sin venderlo.

**¿Puedo usar los scripts en mi trabajo?**
Sí: el código es MIT.

**¿Por qué no traducís el curso de X?**
Si su licencia no lo permite, no se traduce: se cita y se resume. Hay una lista con el motivo de cada recurso en [Fuentes, licencias y uso ético](fuentes-licencias.md). Si eres autor y quieres que se traduzca, abre un issue.

**¿Y las obras sin licencia?**
Todos los derechos reservados. Se enlazan y se resumen con palabras propias; no se traducen ni se copian.

## Sobre la ética

**¿Voy a aprender a hacer cheats?**
Vas a aprender cómo funcionan y cómo se detectan, construyendo un trainer contra un juego open source offline. No vas a aprender a evadir anti-cheats en producción: eso está fuera del curso y es ilegal o contrario al EULA en la mayoría de casos.

**¿Puedo analizar un juego que tengo comprado?**
Depende de la jurisdicción y del EULA. El curso no lo necesita: usa binarios propios, crackmes, CTF y juegos open source. Si lo haces por tu cuenta, es tu responsabilidad.

**¿Y malware real?**
Solo muestras académicas con licencia verificada, en VM aislada, sin redistribuir. El resto se sustituye por binarios propios con comportamiento malicioso simulado.

## Sobre el sitio

**¿MkDocs o GitBook?**
Los dos, desde el mismo `docs/`: `mkdocs.yml` para Material y `.gitbook.yaml` + `SUMMARY.md` para GitBook. No se duplica contenido.

**¿Por qué no hay HTML ni admonitions?**
Para que GitBook renderice igual que MkDocs. Los avisos van en cita (`>`).

**¿Cómo contribuyo?**
Issues con el comando exacto y la salida. Para contenido, respeta la política de traducción y el glosario.
