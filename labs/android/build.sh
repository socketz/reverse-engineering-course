#!/bin/bash
set -e
cd "$(dirname "$0")"
rm -rf build
mkdir -p build/lib/arm64-v8a
java -jar /usr/share/java/smali.jar assemble smali -o build/classes.dex
aapt2 compile --dir res -o build/res.zip
aapt2 link -o build/app.apk -I /usr/share/android-framework-res/framework-res.apk \
    --manifest AndroidManifest.xml build/res.zip \
    --min-sdk-version 24 --target-sdk-version 33
aarch64-linux-gnu-gcc -O0 -fPIC -shared -nostdlib suma.so.c -o build/lib/arm64-v8a/libsuma.so
(cd build && zip -q -j app.apk classes.dex && zip -q -r app.apk lib)
echo "APK: build/app.apk"
unzip -l build/app.apk
