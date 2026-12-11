# Uso ético

Este curso enseña a **comprender** sistemas compilados, no a apropiarse de ellos. La diferencia entre un ingeniero de reversing y un delincuente no es la técnica: es el objetivo y el permiso.

## Las cuatro reglas

1. **Solo analizas lo que es tuyo, lo que es libre o lo que te han autorizado por escrito.**
2. **Todo lo ofensivo se practica contra tus propios binarios, en una VM aislada.**
3. **Cada ataque se entrega con su defensa.** Un exploit sin el parche que lo neutraliza es solo un arma.
4. **Nada de sistemas de terceros, ni en producción, ni "solo para probar".**

## Qué está permitido en este curso

- Analizar binarios **propios**, compilados por ti, con cualquier técnica.
- Resolver **crackmes publicados** para ese fin y **CTFs**.
- Analizar **juegos open source** en local, sin conexión.
- Analizar **muestras académicas** con licencia verificada, en VM sin red.
- Hacer **patch diffing** de parches públicos y releases open source.
- Instrumentar **apps propias** con Frida o cualquier herramienta.
- Escribir exploits contra binarios que hayas escrito tú, incluidos drivers propios.

## Qué no está permitido

- Eludir anti-cheats, EDR o DRM en sistemas reales.
- Distribuir cheats, cracks o bypasses operativos.
- Analizar software comercial sin autorización, aunque sea "para aprender".
- Atacar infraestructura ajena, aunque sea un reto "no oficial".
- Publicar muestras de malware o enlaces de descarga.
- Usar lo aprendido para acceder a cuentas, datos o servicios de otras personas.

## Sobre el juego y el anti-cheat

Analizar un anti-cheat para **diseñar mejores defensas** es legítimo y es un trabajo real en la industria. Publicar un bypass funcional de un anti-cheat en producción no lo es: viola el EULA, puede ser acceso no autorizado y perjudica a otros jugadores.

En este curso se estudia **cómo se detecta**, no **cómo se evade**. La matriz de evasiones del módulo 10 se documenta y **no se implementa**.

## Sobre el malware

- Se analiza en VM sin red, sin carpetas compartidas y con snapshot.
- El hash se anota **antes** de tocar el archivo.
- Las muestras **no se redistribuyen**: se citan por hash y procedencia.
- La posesión y el análisis con fines defensivos no suelen ser delito, pero la difusión y el uso de capacidades sí pueden serlo. **Verifica la normativa de tu país.**

## Divulgación responsable

Si encuentras una vulnerabilidad en un producto real:

1. No la publiques sin avisar al fabricante.
2. Contacta por su canal de seguridad o por `security.txt`.
3. Da un plazo razonable antes de publicar (90 días es el estándar del sector).
4. Documenta el hallazgo sin explotar más de lo necesario para demostrarlo.

## Consecuencias reales

No es retórica: analizar sistemas ajenos ha acabado en expedientes administrativos, despidos y causas penales, incluso sin ánimo de lucro. El permiso por escrito es la única defensa que funciona.

## Si dudas

Pregúntate: *¿tengo permiso explícito sobre este sistema? ¿Puedo demostrar que sí?* Si la respuesta es no, no lo hagas. Y si el material del curso te empuja a algo que te incomoda, abre un issue: se corrige.
