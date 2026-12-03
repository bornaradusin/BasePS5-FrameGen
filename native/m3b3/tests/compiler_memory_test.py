#!/usr/bin/env python3
from pathlib import Path
import subprocess,tempfile
m=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='fg-compiler-') as d:
 d=Path(d);src=d/'heap.cpp';obj=d/'heap.o';log=d/'heap-error.txt'
 # Redirect only the error-log path; allocator logic is the production source.
 t=(m/'heap.cpp').read_text();assert 'open(FG_ERROR_LOG,' in t
 src.write_text(t.replace('open(FG_ERROR_LOG,','open("'+str(log)+'",'))
 names=['malloc','free','calloc','realloc','posix_memalign','aligned_alloc','memalign']
 subprocess.run(['c++','-std=c++17','-O1','-g','-pthread','-I'+str(m),*['-D'+n+'=lsfg_'+n for n in names],'-c',str(src),'-o',str(obj)],check=True)
 for test in ['heap_reuse_test.cpp','compiler_arena_test.cpp']:
  exe=d/test.removesuffix('.cpp');subprocess.run(['c++','-std=c++17','-O1','-g','-pthread',str(m/'tests'/test),str(obj),'-o',str(exe)],check=True)
  if test=='compiler_arena_test.cpp':log.write_text('earlier error preserved\n')
  subprocess.run([str(exe)],check=True)
 assert log.read_text().startswith('earlier error preserved\n') and 'SYSTEM HEAP REFUSED' in log.read_text()
 print('Allocation failures append to the existing log without truncating earlier errors: PASS.')
