#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Rebuild the module and loader with all console files in /data/ps5-lsfg.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
: "${PS5SX2:?set PS5SX2 to a checkout of Swordpdf/PS5SX2}"
PAYLOAD_SDK=${PS5_PAYLOAD_SDK:-$HERE/toolchain/ps5-payload-sdk}
(
    . "$HERE/toolchain/env.sh"
    # Keep required AGC imports, including the weak-declared sceAgcCbNop.
    # Do not use a flag that resolves undefined weak functions to zero.
    export LLD_EXTRA=
    export G6_MULTIGEN=1 G6_INLINE=1 G6_MVFG=1
    bash "$HERE/native/m3b3/setup.sh"
    bash "$HERE/native/m3b3/build-lsfg.sh"
    python3 "$HERE/native/m3b3/tests/check_required_imports.py" /tmp/g6mod/lsfg/mod-native.elf
    cp /tmp/g6mod/lsfg/mod-native.elf "$HERE/native/m3b3/vk.bin"
    cd "$HERE/native/m3b3"
    "$LLD" -m elf_x86_64 -r -b binary -o vk_blob.o vk.bin
)
PS5_PAYLOAD_SDK="$PAYLOAD_SDK" TESTER=1 SF_POOL_BYTES=0 VARIANT=120 bash "$HERE/native/one/build.sh"
mkdir -p "$HERE/dist"
cp "$HERE/native/one/ps5-fg-tester.elf" "$HERE/dist/BasePS5-FrameGen.elf"
sha256sum "$HERE/dist/BasePS5-FrameGen.elf"
