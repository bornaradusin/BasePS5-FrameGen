#!/usr/bin/env python3
"""Extract a module, group its diagnostic output and relocate its MVFG switch.

ELF offsets, instructions, other control flags, and DLL paths stay in place.
No compiler or third-party Python package is needed for extraction.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess


def extract(payload):
    symbols = {}
    for line in subprocess.check_output(['nm', str(payload)], text=True).splitlines():
        parts = line.split()
        if len(parts) == 3 and parts[2].startswith('_binary_vk_bin_'):
            symbols[parts[2]] = int(parts[0], 16)
    start, end = (symbols['_binary_vk_bin_' + suffix] for suffix in ('start', 'end'))
    data = payload.read_bytes()
    phoff = struct.unpack_from('<Q', data, 32)[0]
    phnum = struct.unpack_from('<H', data, 56)[0]
    for i in range(phnum):
        typ, _, off, va, _, size, _, _ = struct.unpack_from('<IIQQQQQQ', data, phoff + 56 * i)
        if typ == 1 and va <= start < end <= va + size:
            blob = data[off + start - va:off + end - va]
            assert blob.startswith(b'\x7fELF')
            return blob
    raise ValueError('Module symbols are not inside a file-backed segment')


def grouped(blob):
    result = bytearray(blob)
    edits = []
    # Include printf-style capture names. The MVFG marker uses the log folder;
    # other runtime controls retain their upstream locations.
    path = re.compile(rb'/data/ps5-([A-Za-z0-9_%.-]+\.(?:txt|bin|raw))')
    for match in re.finditer(rb'[\x09\x0a\x0d\x20-\x7e]+\x00', blob):
        old = match[0]
        new = path.sub(lambda m: b'/data/fg/' + m[1], old)
        new = new.replace(b'mkdir /data/ps5-fg-mvfg', b'create /data/fg/mvfg')
        new = new.replace(b'/data/ps5-fg-mvfg', b'/data/fg/mvfg')
        if new != old:
            assert len(new) <= len(old)
            result[match.start():match.end()] = new.ljust(len(old), b'\x00')
            edits.append({'offset': hex(match.start()), 'before': old[:-1].decode(),
                          'after': new[:-1].decode()})
    assert edits and len(result) == len(blob)
    assert not path.search(result), 'Ungrouped output path remains'
    assert b'/data/ps5-fg-mvfg' not in result, 'Old MVFG switch remains'
    return bytes(result), edits


def main():
    raise SystemExit("This legacy module patcher is superseded: run build-baseps5.sh for the single-folder build.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('payload', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    before = extract(args.payload)
    after, edits = grouped(before)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(after)
    report = {'payload_sha256': hashlib.sha256(args.payload.read_bytes()).hexdigest(),
              'module_before_sha256': hashlib.sha256(before).hexdigest(),
              'module_after_sha256': hashlib.sha256(after).hexdigest(),
              'module_bytes': len(before), 'changes': edits}
    args.output.with_suffix('.log-edits.json').write_text(json.dumps(report, indent=2) + '\n')
    print(f'{args.output}: {len(before)} bytes, {len(edits)} diagnostic strings redirected')


if __name__ == '__main__':
    main()
