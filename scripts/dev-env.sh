#!/usr/bin/env bash
# Prepara el contenedor de desarrollo para escribir documentación verificada.
#
# Contexto: el proxy de salida (host.docker.internal:9090/9091) bloquea
# deb.debian.org, pypi.org y los assets de GitHub releases. La salida HTTP
# directa (puerto 80) sí funciona, así que apt va sin variables de proxy.
#
# Uso:  bash scripts/dev-env.sh
set -euo pipefail

export DEBIAN_FRONTEND=noninteractive
APT=(env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY apt-get)

"${APT[@]}" update
"${APT[@]}" install -y --no-install-recommends \
  build-essential gdb gdb-multiarch strace ltrace lsof iproute2 file xxd \
  qemu-user qemu-user-static \
  gcc-aarch64-linux-gnu libc6-dev-arm64-cross gcc-arm-linux-gnueabihf libc6-dev-armhf-cross binutils-aarch64-linux-gnu \
  mingw-w64 nasm cmake bison flex \
  rustc golang-go openjdk-21-jdk-headless mono-mcs mono-utils mono-runtime libsmali-java android-framework-res apktool unzip zip \
  python3-pefile python3-capstone

# radare2 no está en Debian: se compila desde el tarball de GitHub.
if ! command -v r2 >/dev/null; then
  mkdir -p /opt/src && cd /opt/src
  curl -sL -o r2.tar.gz "https://codeload.github.com/radareorg/radare2/tar.gz/refs/tags/5.9.8"
  tar xzf r2.tar.gz && cd radare2-5.9.8
  ./configure --prefix=/usr/local >/dev/null
  make -j"$(nproc)" >/dev/null
  make install >/dev/null
  ldconfig
fi

printf 'TMPDIR=/workspace/tmp\n' >> /etc/environment
mkdir -p /workspace/tmp

echo "Listo:"
for t in gcc gdb gdb-multiarch qemu-aarch64 aarch64-linux-gnu-gcc \
         x86_64-w64-mingw32-gcc nasm apktool java r2 objdump readelf; do
  printf '  %-26s %s\n' "$t" "$(command -v "$t" || echo 'NO')"
done
