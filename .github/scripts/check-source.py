#!/usr/bin/env python3
"""Cross-check the selected integration without changing user defaults."""
from pathlib import Path
import re,subprocess
root=Path(__file__).resolve().parents[2]
def read(n):return (root/n).read_text()
menu=read('native/m3b3/menu.inc');loop=read('native/m3b3/loop_label_inline.inc')
assert 'p.v[IT_ANTILAG] = 0;' in menu
assert 'flag_on("antilag") ? 1 : 0' in menu and 'flag_set("antilag", g_ival[IT_ANTILAG] == 1)' in menu
assert menu.index('antilag_on_pad_pre(handle, g_menu_open);') < menu.index('const int32_t rc = ((pad_read_fn)')
assert 'menu_render_read()' not in menu and '150000000ull' in menu
assert 'p.v[IT_MODE] = MODE_30_60, p.v[IT_GEN] = GEN_LSFG' in menu
assert 'g_ul_resets_done' in read('native/m3b3/mvfg.inc')
assert '!g_fg_uim_relocate' in read('native/m3b3/mvfg.inc')
assert 'g_ul_resets_done' in read('native/m3b3/upscale_live.inc')
assert 'ul_fxo_' not in read('native/m3b3/upscale_live.inc') # unselected GPU-remapping experiment
assert 'FSR3_SHADOW_MOVE' not in read('native/m3b3/fsr3/fi_resolve.comp')
a=read('native/m3b3/antilag.inc')
assert '/data/ps5-lsfg/antilag' in a and '/data/ps5-fg-' not in a
assert not re.search(r'\b(g_chain_marker|g_present_done)\b',re.sub(r'/\*.*?\*/','',a,flags=re.S))
assert 'lsfg_heap_scope(1)' in read('native/m3b3/patch_common.py')
assert 'lsfg_heap_scope(-1)' in read('native/m3b3/patch_common.py')
# Visual patch sites must match the generated upstream definitions after XML-to-RVA conversion.
g=read('native/one/game_patches.h');v=read('native/m3b3/visual_patch_data.h')
for n in [0,1,2]:
 index='' if n==0 else str(n)
 for name,part in [('o','orig'),('n','new')]:
  x=re.search(r'gp_'+name+'11_'+str(n)+r'\[\] = \{([^}]+)\}',g)[1]
  y=re.search(r'vp_dynamic_weather_'+part+index+r'\[\] = \{([^}]+)\}',v)[1]
  assert bytes(int(b,16) for b in re.findall(r'0x[0-9a-f]+',x))==bytes(int(b,16) for b in re.findall(r'0x[0-9a-f]+',y))
for addr in [0x057bb0f0,0x018e7421,0x018e749f]:
 assert f'0x{addr-0x400000:08x}u' in v
assert '0x0537b0f0u' not in v
# These revisions are imported selectively; core queue, shaders, firmware and launcher stay unchanged from v0.6.0.
for p in ['native/m3b3/display_queue.h','native/m3b3/heap.cpp','native/m3b3/fsr3/fi_resolve.comp','native/m3b3/fsr3_spv.h','native/m3b3/mvfg_spv.h','native/m3b3/mvview_spv.h','native/m3b3/post_spv.h','native/m3b3/visual_settings.h','native/auto/ps5fg_auto.c','native/m2r/fw_profiles.h']:
 old=subprocess.check_output(['git','show','4f4262af9d014051b7d6708f194328b4967ca319:'+p],cwd=root,stderr=subprocess.DEVNULL)
 assert (root/p).read_bytes()==old,p
subprocess.run(['git','diff','--check'],cwd=root,check=True)
print('Selected scope, live Anti-Lag wiring/OFF default, LSFG default, weather byte/address parity, single-folder paths, preserved queue/shaders/allocator/launcher: PASS.')
