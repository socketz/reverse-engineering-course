# 00 — Nivelación, laboratorio y ética

**Nivel:** principiante · **Duración:** 10 h · **Prerrequisitos:** ninguno

Antes de analizar un binario hay que tener un sitio donde hacerlo sin romper nada y sin exponerse. Este módulo monta ese sitio: dos máquinas virtuales aisladas, con snapshots, sin carpetas compartidas y con la cadena de custodia mínima. También fija el marco legal, porque el reversing sin permiso es otra cosa.

## Objetivos

1. Montar un laboratorio reproducible con dos VMs y red aislada.
2. Verificar la toolchain en Linux y en Windows.
3. Aplicar una política de snapshots y de hashes que haga reproducible cualquier análisis.
4. Explicar por qué cada laboratorio del curso es legal.
5. Manejar el vocabulario mínimo del oficio.

## 1. El marco legal, en cinco líneas

Solo se analiza **lo propio, lo libre o lo autorizado por escrito**. Las VMs no cambian la ley: cambian el riesgo. El detalle está en [Marco legal](../anexos/marco-legal.md) y [Uso ético](../anexos/uso-etico.md); si no has leído esas dos páginas, hazlo antes de seguir.

> **Regla del curso:** si no puedes demostrar que tienes permiso sobre un sistema, no lo tocas. Ni "solo para ver".

## 2. Las dos máquinas

Montaje paso a paso, verificación del aislamiento y snapshots: [El laboratorio: dos VM, red aislada y snapshot](01-laboratorio-dos-vm.md). Comprobación de las herramientas instaladas: [Toolchain: verificar que está lo que se necesita](02-toolchain-verificar.md). Permiso, licencias y custodia: [Permiso, licencia y custodia: cómo se demuestra](03-permiso-licencia-custodia.md). Cierre con comprobaciones: [Ejercicios del módulo 00](04-ejercicios.md).

| | VM-A | VM-B |
|---|---|---|
| Sistema | Ubuntu 24.04 LTS | Windows 11 (evaluación, 90 días) |
| RAM | 4 GB | 6 GB |
| vCPU | 2 | 2 |
| Disco | 40 GB | 60 GB |
| Red | solo-anfitrión | solo-anfitrión |
| Uso | compilar, desensamblar, depurar en Linux | PE, x64dbg, WinDbg, Ghidra |

**Requisitos del anfitrión:** CPU con VT-x/AMD-V, 16 GB de RAM recomendables, 100 GB libres. Con 8 GB se puede, pero no las dos VMs a la vez.

### Paso a paso

1. Instala **VirtualBox** (o VMware Workstation Player). En Linux, añade tu usuario al grupo `vboxusers` y reinicia la sesión.
2. Descarga la ISO de **Ubuntu 24.04 LTS** (ubuntu.com/download/desktop) y la de **Windows 11 Enterprise Evaluation** (microsoft.com/evalcenter → *Download Windows 11 Enterprise*). Anota la fecha de expiración de la evaluación.
3. Crea VM-A con 4 GB, 2 vCPU y disco VDI de 40 GB. Instala Ubuntu con usuario `analyst` y contraseña que recuerdes: la vas a teclear mucho.
4. Crea VM-B con 6 GB, 2 vCPU y 60 GB. Instala Windows sin cuenta Microsoft (opción *Offline account* / *Domain join*).
5. En **Archivo → Administrador de red de host**, crea `vboxnet0` (192.168.56.1/24) con DHCP activado. Asigna a cada VM un adaptador **solo-anfitrión**.
6. **Desactiva** en ambas: carpetas compartidas, portapapeles bidireccional y arrastrar y soltar. No es paranoia: es evitar que una muestra se escape.
7. Comprueba el aislamiento: desde VM-A, `ping 192.168.56.2` funciona; `ping 8.8.8.8` **no**.

> **Aviso:** si necesitas internet dentro de la VM (para instalar paquetes), usa un segundo adaptador NAT **temporalmente** y quítalo antes de cualquier laboratorio con código desconocido.

## 3. Toolchain en VM-A (Linux)

```bash
sudo apt update
sudo apt install -y build-essential gdb binutils file python3-pip python3-venv \
    strace ltrace git curl wget unzip xxd vim ripgrep
sudo apt install -y radare2 qemu-user upx-ucl || true
python3 -m pip install --user --break-system-packages pwntools pefile capstone
```

Si `radare2` no está en tu repositorio, usa `rizin` (fork mantenido) o instálalo desde su web. No es bloqueante: el curso usa Ghidra para el análisis serio.

Verificación (guarda la salida en `lab/00/entorno.txt`):

```bash
uname -a
gcc --version | head -1
gdb --version | head -1
python3 -c "import pwn, pefile, capstone; print('python ok')"
file /bin/ls
```

## 4. Toolchain en VM-B (Windows)

Instala, en este orden:

1. **Sysinternals Suite** (learn.microsoft.com/sysinternals) — Process Explorer, Procmon, Autoruns, Strings.
2. **PE-bear** (github.com/hasherezade/pe-bear) y **Detect It Easy** (github.com/horsicq/Detect-It-Easy).
3. **x64dbg** (x64dbg.com), versión *snapshot*, descomprimida en `C:\tools\x64dbg`.
4. **Ghidra** + **JDK 21** (adoptium.net). Ghidra no arranca sin JDK; el error típico es `JAVA_HOME` mal puesto.
5. **Python 3.12** y `pip install pefile capstone`.
6. **Visual Studio Build Tools** con la carga *Desktop development with C++* (para `cl.exe`). Alternativa completa: Visual Studio Community.
7. **WinDbg** moderno: `winget install Microsoft.WinDbg`.

Verificación:

```powershell
cl
python -c "import pefile; print(pefile.__version__)"
```

Si `cl` no aparece, abre **x64 Native Tools Command Prompt for VS**.

## 5. Snapshots y cadena de custodia

Reglas, sin excepciones:

1. Snapshot `base-limpia` **antes** de instalar nada más.
2. Un snapshot por módulo: `m00-inicio`, `m01-binarios`, `m06-herramientas`…
3. Antes de ejecutar algo desconocido: snapshot `pre-ejecucion`. Si algo sale mal, se revierte; no se "limpia".
4. **Hash primero**: `sha256sum binario > binario.sha256`. El hash va en las notas y en el informe.
5. Registro de acciones con fecha y hora. En un informe serio, la reproducibilidad es la mitad del valor.

```bash
mkdir -p lab/{00,binarios,notas,herramientas}
sha256sum /bin/ls | tee lab/00/ls.sha256
```

## 6. Ética operativa

- Nada de binarios de terceros sin autorización.
- Nada de muestras reales fuera de la VM aislada.
- Nada de publicar bypasses de anti-cheats, EDR o DRM.
- Cada ataque, con su defensa.
- Si dudas, pregúntate: *¿puedo demostrar que tengo permiso?*

## Laboratorio guiado

1. Instala las dos VMs y verifica el aislamiento de red.
2. Toma `base-limpia` en ambas.
3. Instala la toolchain y guarda la salida de verificación en `lab/00/entorno.txt`.
4. Calcula el SHA-256 de `/bin/ls` y de `C:\Windows\System32\notepad.exe`; anota ambos.
5. `file` y `readelf -h` sobre `/bin/ls`: identifica arquitectura, tipo y entrypoint.
6. Abre `notepad.exe` con PE-bear: anota `ImageBase`, número de secciones y DLLs importadas.
7. Rompe algo a propósito en VM-A (por ejemplo, `sudo rm /usr/bin/xxd`), revierte el snapshot y comprueba que vuelve.
8. Cronometra cuánto tardas en reconstruir el entorno desde cero siguiendo tus notas. Objetivo: menos de 60 minutos.

## Ejercicios

1. ¿Por qué la red solo-anfitrión y no NAT?
2. Calcula el hash de un binario antes y después de copiarlo. ¿Cambia? ¿Por qué?
3. Enumera tres cosas que un snapshot **no** protege.
4. ¿Qué diferencia hay entre revertir un snapshot y desinstalar un programa?

### Soluciones

1. NAT da salida a internet: una muestra podría descargar carga o exfiltrar. Solo-anfitrión limita el tráfico a las VMs.
2. No cambia: el hash cubre el contenido, no los metadatos ni la ubicación.
3. Corrupción del disco anfitrión, fuga por carpeta compartida (si la hay) y acciones fuera de la VM.
4. Revertir devuelve el estado exacto y completo; desinstalar deja restos (registro, archivos, servicios).

## Autoevaluación

1. **¿Cuál es el primer comando ante un binario desconocido?** → Calcular su hash y anotarlo.
2. **¿Por qué desactivar el portapapeles compartido?** → Evita mover datos entre anfitrión y VM sin control; también evita ejecutar texto pegado por error.
3. **¿Qué es un snapshot?** → Estado congelado del disco (y opcionalmente de la RAM) al que puedes volver.
4. **¿Un antivirus en la VM sustituye al aislamiento?** → No. Ayuda, pero no impide ejecución ni fuga.
5. **¿Qué significa "reproducible" en este contexto?** → Que otra persona, con tus notas y hashes, obtiene lo mismo.

## Checklist de dominio

- **Puedo explicar**: por qué el laboratorio está aislado y qué protege cada capa.
- **Puedo hacer**: crear, snapshotear y revertir una VM; verificar la toolchain.
- **Puedo demostrar**: `entorno.txt` con versiones, hashes de dos binarios y el aislamiento de red comprobado.

**Criterio de avance:** reconstruir el laboratorio desde cero en menos de 60 minutos usando solo tus notas.

## Tiempo estimado

| Tarea | Horas |
|---|---|
| Instalación de VMs y toolchain | 4 |
| Snapshots, hashes y notas | 2 |
| Laboratorio y ejercicios | 3 |
| Lectura legal y autoevaluación | 1 |

## Fuentes

- [Marco legal](../anexos/marco-legal.md) y [Uso ético](../anexos/uso-etico.md) de este curso (contenido propio).
- Documentación oficial de VirtualBox y de Microsoft Evaluation Center (**verificar disponibilidad de la ISO**).
- [Fuentes, licencias y uso ético](../anexos/fuentes-licencias.md).
