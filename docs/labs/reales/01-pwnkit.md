# Lab 1 — PwnKit: de `pkexec` a root sin contraseña

**Nivel:** intermedio · **Duración:** 4 h · **CVE-2021-4034** · **Plataforma:** Linux

> **Estado de verificación.** Este laboratorio **no se ha ejecutado** en el entorno donde se escribe el curso: no hay `pkexec` instalado y no se puede montar una VM vulnerable desde el contenedor. Los pasos están documentados para tu VM y cada uno indica qué deberías ver. Hasta que los ejecutes, trátalos como procedimiento, no como salida comprobada.

`pkexec` es un binario **setuid root** que viene con polkit. Su trabajo es pedir la contraseña y ejecutar un comando como root. La vulnerabilidad, publicada en enero de 2022, permite saltarse esa contraseña con una variable de entorno y un argumento ausente. Es un caso perfecto para el curso: el fallo está en cómo se tratan `argc` y `argv`, dos conceptos del módulo 02.

## Qué vas a practicar

- Identificar una versión vulnerable sin ejecutar el binario.
- Leer el arranque de `main` y localizar el índice fuera de rango.
- Entender por qué un `argc == 0` rompe la correspondencia `argv[0]`/programa.
- Reproducir la elevación en una VM propia y explicar el parche.

## 1. Identificación

En una VM Debian o Ubuntu antigua:

```bash
pkexec --version
dpkg -l policykit-1 2>/dev/null | tail -1
```

**Qué deberías ver.**

```text
pkexec version 0.105
ii  policykit-1  0.105-31  amd64  framework for managing administrative policies
```

La versión vulnerable es la **0.105** en sus primeras revisiones; el parche llegó en 0.105-31.1 y en 0.120. La comprobación rápida es comparar con el boletín de la distribución, no con la fecha del binario.

También sirve mirar el bit setuid:

```bash
ls -l $(command -v pkexec)
```

```text
-rwsr-xr-x 1 root root 31032 ... /usr/bin/pkexec
```

Esa `s` en los permisos es la que convierte un fallo de memoria en una escalada de privilegios: el proceso arranca como root.

## 2. Reversing del arranque

```bash
objdump -d -M intel /usr/bin/pkexec | sed -n '/<main>:/,+20p'
```

**Qué deberías ver** (las direcciones cambian; la estructura no):

```text
0000000000001640 <main>:
  1640: push   rbp
  1641: mov    rbp,rsp
  1644: sub    rsp,0x20
  1648: mov    DWORD PTR [rbp-0x14],edi
  164b: mov    QWORD PTR [rbp-0x20],rsi
  164f: cmp    DWORD PTR [rbp-0x14],0x0
  1653: jne    ...
```

La clave está en ese `cmp ...,0`. El programa comprueba si `argc` es cero para decidir si debe leer variables de entorno; si lo es, `argv[1]` no existe. Sin embargo, el código sigue tratando `argv[1]` como si fuera el primer argumento real, y como `argv` en `argc == 0` apunta a `NULL`, la lectura cae en las variables de entorno que el kernel colocó justo después.

Ese desajuste es el fallo: `argv[1]` se lee fuera del array y se interpreta como una ruta de programa, mientras que el nombre del programa y las variables se desplazan una posición.

## 3. Reproducción controlada

En la VM, crea un directorio de trabajo y ejecuta `pkexec` con `argc == 0`. La forma directa es con un programa auxiliar que llame a `execve` con un array vacío:

```c
/* argc.c: ejecuta pkexec con argc == 0 */
#include <unistd.h>
int main(int argc, char **argv) {
    char *vacio[] = { NULL };
    char *entorno[] = { "PATH=/usr/bin:/bin", NULL };
    execve(argv[1], vacio, entorno);
    return 1;
}
```

```bash
gcc argc.c -o argc
./argc /usr/bin/pkexec
```

**Qué deberías ver.**

```text
pkexec: error: no argument specified
```

Ese mensaje confirma que `pkexec` ha arrancado con `argc == 0`. A partir de ahí, el fallo se alcanza colocando en el entorno las variables que el programa leerá como argumentos.

No se reproduce con `env -i pkexec` porque el shell siempre pasa al menos un argumento. Hace falta el `execve` con el array vacío, y por eso el paso 2 importa: sin entender el desajuste de índices, el mensaje de error parece inofensivo.

## 4. Explotación (solo en tu VM)

La técnica pública usa `GCONV_PATH`, una variable que la libc interpreta para cargar módulos de conversión de caracteres. Si el proceso es setuid y no se limpia el entorno, `pkexec` puede acabar cargando una biblioteca controlada por el usuario, que se ejecuta como root.

Los pasos conceptuales son:

1. Crear un directorio con un `gconv-modules` que apunte a una biblioteca propia.
2. Colocar esa biblioteca en el mismo directorio, con un constructor que ejecute una acción (por ejemplo, lanzar una shell).
3. Construir el entorno para que `pkexec` la cargue.
4. Ejecutar `pkexec` con `argc == 0` y comprobar el resultado con `id`.

**No se incluye aquí el exploit completo**: es código que eleva privilegios y su lugar es tu VM, no una página copiable sin contexto. El análisis y la técnica están descritos; la implementación se hace en el laboratorio, con la guía del boletín oficial y del writeup de Qualys.

**Qué deberías ver** al terminar: `uid=0(root)`. Si no lo ves, revisa la versión de polkit y si el entorno está siendo saneado; en versiones parcheadas el paso 3 falla en la comprobación de `argc`.

## 5. El parche

El arreglo oficial es pequeño: validar `argc` y no tratar `argv[1]` como argumento si no existe. Se puede ver en el diff publicado por el proyecto:

```bash
# en una copia del código parcheado
git log --oneline --grep="CVE-2021-4034"
git show <commit>
```

La lección de reversing es directa: el fallo no estaba en una función compleja, sino en una **invariante que el código daba por cierta** (`argv[0]` siempre existe). Cambiar una suposición por una comprobación es todo el parche.

## 6. Detección y mitigación

- **Actualizar** polkit a una versión parcheada. Es la única mitigación real.
- **Auditar ejecuciones de `pkexec` con `argc` anómalo**: se puede instrumentar con `auditd` o con eBPF, mirando el número de argumentos del `execve`.
- **Buscar `GCONV_PATH` en el entorno** de procesos setuid es una señal de intento, aunque por sí sola no prueba nada.
- **Reducir superficie**: si un equipo no necesita polkit, no instalarlo.

## 7. Informe

Entrega un documento con: versión exacta, evidencia de la comprobación de vulnerabilidad, el listado de `main` comentado, la reproducción del `argc == 0`, el resultado de la explotación en la VM y el enlace al parche. Sin capturas del `id` no hay laboratorio.

## Para profundizar

- Aviso de Qualys: https://www.qualys.com/2022/01/25/cve-2021-4034/pwnkit.txt
- Boletín de la distribución que uses (Debian DSA-5053, Ubuntu USN-5252).
- Módulo 02 para `argc`, `argv` y marcos de pila.

## Referencias verificadas

Estos enlaces se comprobaron al escribir la página; se citan como fuente y no se copia su texto.

- **Qualys, «PwnKit: Local Privilege Escalation Vulnerability Discovered in polkit's pkexec»** — análisis original del fallo, con la explicación del desajuste `argc`/`argv` y el PoC de referencia: https://blog.qualys.com/vulnerabilities-threat-research/2022/01/25/pwnkit-local-privilege-escalation-vulnerability-discovered-in-polkits-pkexec-cve-2021-4034
- **Mend, «CVE-2021-4034: A Walkthrough of PwnKit»** — recorrido paso a paso de la explotación: https://www.mend.io/blog/polkit-pkexec-vulnerability-cve-2021-4034/
- **Snyk, «Analyzing the PwnKit local privilege escalation exploit»** — lectura del exploit línea a línea: https://snyk.io/blog/pwnkit-linux-exploit-cve-2021-4034/
- **ly4k/PwnKit** — implementación autocontenida (revisar licencia antes de reutilizar código): https://github.com/ly4k/PwnKit
