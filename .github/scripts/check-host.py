#!/usr/bin/env python3
from pathlib import Path
import re, struct, subprocess, tempfile
root=Path(__file__).resolve().parents[2]
def run(*args):subprocess.run(args,cwd=root,check=True)
run('python3','.github/scripts/check-source.py')
run('bash','native/m3b3/check_spv_headers.sh')
run('bash','native/m3b3/tests/run_visuals_test.sh')
for p in ['native/auto/tests/launcher_retry_test.py','native/one/tests/hook_reliability_test.py']:
 run('python3',p)
for name in ['display_queue','upstream_perf','game_timing','launcher_policy','compiler_memory','worker_job','post_pacing','upscale_live','live_timing','antilag']:
 run('python3','native/m3b3/tests/'+name+'_test.py')
with tempfile.TemporaryDirectory() as d:
 count=0
 for header in ['mvfg_spv.h','mvview_spv.h','fsr3_spv.h','post_spv.h']:
  for name,words in re.findall(r'static const uint32_t (\w+)\[\] = \{(.*?)\};',(root/'native/m3b3'/header).read_text(),re.S):
   vals=[int(x,0) for x in re.findall(r'0x[0-9a-fA-F]+|\b[0-9]+\b',words)]
   if not vals or vals[0]!=0x07230203:continue
   p=Path(d)/'shader.spv';p.write_bytes(struct.pack('<'+'I'*len(vals),*vals))
   run('spirv-val','--target-env','vulkan1.1',str(p));count+=1
 assert count==35,count
 print('Validated',count,'embedded shader modules')
print('All required source, host-regression and shader checks passed.')
