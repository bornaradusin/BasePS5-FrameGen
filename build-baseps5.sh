#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
: "${PS5SX2:?set PS5SX2 to the public PS5SX2 checkout}"
PAYLOAD_SDK=${PS5_PAYLOAD_SDK:-$HERE/toolchain/ps5-payload-sdk}
(
 . "$HERE/toolchain/env.sh"
 export LLD_EXTRA= G6_MULTIGEN=1 G6_INLINE=1 G6_MVFG=1
 bash "$HERE/native/m3b3/setup.sh"
 bash "$HERE/native/m3b3/build-lsfg.sh"
 python3 "$HERE/native/m3b3/tests/check_required_imports.py" /tmp/g6mod/lsfg/mod-native.elf
 cp /tmp/g6mod/lsfg/mod-native.elf "$HERE/native/m3b3/vk.bin"
 cd "$HERE/native/m3b3"
 "$LLD" -m elf_x86_64 -r -b binary -o vk_blob.o vk.bin
)
PS5_PAYLOAD_SDK="$PAYLOAD_SDK" TESTER=1 VARIANT=120 bash "$HERE/native/one/build.sh"
PS5_PAYLOAD_SDK="$PAYLOAD_SDK" PAYLOAD="$HERE/native/one/ps5-fg-tester.elf" OUT=BasePS5-FrameGen.elf bash "$HERE/native/auto/build.sh"
mkdir -p "$HERE/dist"
cp "$HERE/native/auto/BasePS5-FrameGen.elf" "$HERE/dist/BasePS5-FrameGen.elf"
cp "$HERE/native/one/ps5-fg-tester.elf" "$HERE/dist/BasePS5-FrameGen-Manual.elf"
sha256sum "$HERE/dist/"*.elf
