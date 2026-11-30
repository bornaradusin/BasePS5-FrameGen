#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Reject a native module missing an API required for frame generation."""
import base64
import hashlib
from pathlib import Path
import sys

SALT = bytes.fromhex('518d64a635ded8c1e6b039b1c3e55230')
REQUIRED = ('sceAgcCbNop', 'sceAgcCbReleaseMem',
            'sceVideoOutSubmitFlip', 'sceVideoOutSetFlipRate')


def nid(name):
    digest = hashlib.sha1(name.encode() + SALT).digest()
    return base64.b64encode(digest[:8][::-1]).decode().replace('/', '-')[:11]


def main():
    data = Path(sys.argv[1]).read_bytes()
    if not data.startswith(b'\x7fELF'):
        raise SystemExit('Not an ELF module')
    missing = [name for name in REQUIRED if (nid(name) + '#').encode() not in data]
    if missing:
        raise SystemExit('Missing required frame-generation imports: ' + ', '.join(missing))
    print('Required AGC / video-output imports present: ' + ', '.join(REQUIRED))


if __name__ == '__main__':
    main()
