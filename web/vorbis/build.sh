#!/usr/bin/env bash
# Builds web/static/vorbis.wasm from stb_vorbis 1.22 and vorbis.c. Needs clang with wasm-ld (Ubuntu: apt install clang lld) and pip.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
pip download --quiet --no-deps --no-binary :all: --no-build-isolation -d "$work" miniaudio==1.73   # a package that carries the source as Sean Barrett wrote it
tar -xzf "$work"/miniaudio-1.73.tar.gz -C "$work" miniaudio-1.73/miniaudio/stb_vorbis.c
mv "$work"/miniaudio-1.73/miniaudio/stb_vorbis.c "$work"/
echo "4c7cb2ff1f7011e9d67950446b7eb9ca044f2e464d76bfbb0b84dd2e23e65636  $work/stb_vorbis.c" | sha256sum --check --quiet
clang --target=wasm32 -O2 -ffreestanding -fno-builtin-memcpy -fno-builtin-memset -mno-bulk-memory -nostdlib -w -Wno-int-conversion -I "$work" \
  -Wl,--no-entry -Wl,--strip-all -Wl,-z,stack-size=65536 -o "$here/../static/vorbis.wasm" "$here/vorbis.c"
ls -l "$here/../static/vorbis.wasm"
