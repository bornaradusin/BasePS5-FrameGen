#!/usr/bin/env python3
"""Check release ELF structure, nesting, version and required imports."""
from pathlib import Path
import hashlib, json, struct, subprocess, sys
root=Path(__file__).resolve().parents[2]
auto,manual,module=map(Path,sys.argv[1:4])
def embedded(p,start,end):
 b=p.read_bytes();sym={}
 for line in subprocess.check_output(['llvm-nm',str(p)],text=True).splitlines():
  f=line.split()
  if len(f)==3:sym[f[2]]=int(f[0],16)
 a,z=sym[start],sym[end];ph=struct.unpack_from('<Q',b,32)[0];ent,num=struct.unpack_from('<HH',b,54)
 for i in range(num):
  typ,flags,off,va,pa,fs,ms,align=struct.unpack_from('<IIQQQQQQ',b,ph+i*ent)
  if typ==1 and va<=a<z<=va+fs:return b[off+a-va:off+z-va]
 raise RuntimeError('Embedded payload not found')
for p in [auto,manual,module]:
 b=p.read_bytes();assert b[:4]==b'\x7fELF' and b[4:6]==b'\x02\x01' and struct.unpack_from('<H',b,18)[0]==62
 ph=struct.unpack_from('<Q',b,32)[0];ent,num=struct.unpack_from('<HH',b,54)
 assert ent==56 and ph+ent*num<=len(b)
 for i in range(num):
  typ,flags,off,va,pa,fs,ms,align=struct.unpack_from('<IIQQQQQQ',b,ph+i*ent)
  if typ==1:assert off+fs<=len(b) and fs<=ms
assert embedded(auto,'g_payload','g_payload_end')==manual.read_bytes()
assert embedded(manual,'_binary_vk_bin_start','_binary_vk_bin_end')==module.read_bytes()
b=module.read_bytes()
assert b'V0.7.0' in b and b'V0.6.0' not in b
assert b'/data/ps5-lsfg/antilag' in b
assert b'/data/ps5-framegen-logs/' not in b and b'/data/ps5-fg-antilag' not in b
assert b'Frame generation did not start properly last time' not in auto.read_bytes()
subprocess.run(['python3',str(root/'native/m3b3/tests/check_required_imports.py'),str(module)],check=True)
print(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [auto,manual,module]},indent=2))
print('ELF headers, segment bounds, automatic/manual/module nesting, menu version, Anti-Lag path, log paths and launcher policy: PASS.')
