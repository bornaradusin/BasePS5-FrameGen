#!/usr/bin/env python3
"""Package the built ELFs with source from the exact published main commit."""
from pathlib import Path
import hashlib,io,shutil,subprocess,tarfile,zipfile
root=Path(__file__).resolve().parents[2]
out=root/'release-dist';out.mkdir(exist_ok=True)
for name in ['BasePS5-FrameGen.elf','BasePS5-FrameGen-Manual.elf']:shutil.copy2(root/'dist'/name,out/name)
for name in ['README.md','LICENSE']:shutil.copy2(root/name,out/name)
shutil.copy2(root/'docs/v0.7.0-release-notes.md',out/'RELEASE-NOTES.md')
shutil.copy2(root/'native/m3b3/fsr3/README.md',out/'AMD-NOTICE.md')
archive=subprocess.check_output(['git','archive','--format=tar','--prefix=BasePS5-FrameGen/','HEAD'],cwd=root)
with tarfile.open(fileobj=io.BytesIO(archive)) as t:
 assert not any(m.name.lower().endswith('.dll') for m in t.getmembers())
 with tarfile.open(out/'BasePS5-FrameGen-source.tar.xz','w:xz') as x,zipfile.ZipFile(out/'BasePS5-FrameGen-source.zip','w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for m in t.getmembers():
   if not m.isfile():continue
   data=t.extractfile(m).read();x.addfile(m,io.BytesIO(data));z.writestr(m.name,data)
for suffix,elf in [('Auto','BasePS5-FrameGen.elf'),('Manual','BasePS5-FrameGen-Manual.elf')]:
 with zipfile.ZipFile(out/('BasePS5-FrameGen-'+suffix+'.zip'),'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for name in [elf,'README.md','RELEASE-NOTES.md','LICENSE','AMD-NOTICE.md']:z.write(out/name,name)
# Checksums cover the actual published asset names, including both ZIPs and source archives.
assets=sorted([*out.glob('*.elf'),*out.glob('*.zip'),*out.glob('*.tar.xz')])
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
(out/'SHA256SUMS.txt').write_text(''.join(sha(p)+'  '+p.name+'\n' for p in assets))
for suffix,elf in [('Auto','BasePS5-FrameGen.elf'),('Manual','BasePS5-FrameGen-Manual.elf')]:
 with zipfile.ZipFile(out/('BasePS5-FrameGen-'+suffix+'.zip')) as z:assert z.read(elf)==(out/elf).read_bytes()
with tarfile.open(out/'BasePS5-FrameGen-source.tar.xz') as t:
 for m in t.getmembers():
  path=m.name.removeprefix('BasePS5-FrameGen/')
  assert t.extractfile(m).read()==(root/path).read_bytes(),path
print((out/'SHA256SUMS.txt').read_text())
