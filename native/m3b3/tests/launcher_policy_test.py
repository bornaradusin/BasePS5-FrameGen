#!/usr/bin/env python3
from pathlib import Path
m=Path(__file__).resolve().parents[1]
auto=(m.parent/'auto/ps5fg_auto.c').read_text()
assert 'Frame generation did not start properly last time' not in auto
assert 'run_generated(' not in auto and 'run_flips(' not in auto
assert 'touch(GUARD)' not in auto and auto.count('LEGACY_GUARD')==2
assert 'rename(LOADER_LOG, LOADER_PREV)' in auto
print('Launcher preserves retry-on-every-launch policy and previous loader log: PASS.')
