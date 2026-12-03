# Weather fix v2

Adds Weather fix to Overlay & patches → Visual settings, enabled by default. Existing v1 visual configs load the new option as ON while preserving saved resolution, LOD and effects. The weather choice is saved in `/data/ps5-lsfg/visuals.cfg`; no extra folder or separate XML is needed. Close and relaunch the game after changing the option.

Uses the supplied 68-byte month-based season patch and 10-byte hook exactly, with original bytes and replacement bytes independently cross-checked against ZiZc3/VI-Patch commit 2de2286bd0119083afd6023380be090b0a6b53cd, src/patches.h group g6. Credits: idarius and ZiZc3. This compact v2 variant is used rather than the larger later weather patches, which occupy more stub space.

The stub at RVA 0x08f69400..0x08f69444 does not overlap our frame-generation cave 0x08f6a000..0x08f6c000, existing hooks or built-in FPS-counter stub at 0x08f69480. The 68-byte stub is split into 64+4 bytes to respect the verified writer's 64-byte limit; its hook is the third write in the same stopped-process transaction. Unknown bytes or a different fingerprint are refused. Partial-write/readback failures roll back the feature.

The exact injected machine code passed 75 host month/count combinations, including invalid-month fallback and preserving the upper weather index. Host integration, rollback, persistence and menu-layout checks passed. Console testing is pending. The fix follows in-game months; it does not force an immediate storm or promise a particular weather schedule.

Retains LSFG default, existing 60% resolution / 80% draw-distance settings when saved, one-frame queue, shaders, generic firmware fallback, prior hook reliability changes and the automatic-launcher fix. Continue using LSFG with reduced resolution; the user reported that it resolved the breakup seen with MOTION.

GitHub has not been changed.
