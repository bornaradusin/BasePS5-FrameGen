# BasePS5-FrameGen — quiet logging update

All console files now use **`/data/ps5-lsfg/`**:

- Your own `Lossless.dll` and the loader's `module.img`.
- Small `fg-loader.txt`, plus `lsfg-err.txt` and `lsfg-crash.txt` when needed.
- Optional settings as empty files: `mvfg`, `flow75`, `nosuspend`, etc.

**No additional log or settings directory is required.** For SDR, an empty
`mvfg` file selects motion-vector generation; without it SDR uses LSFG. HDR
can select MVFG automatically. The directory alone does not enable MVFG.

**Fix for the 30 FPS regression:** retain the required `sceAgcCbNop` SDK import.
The first single-folder rebuild incorrectly linked it to zero, disabling the
inline generation path. The build now checks the required imports, and the
module logs a clear error if this prerequisite is unavailable.

The frame-generation module and loader were rebuilt from source. The prebuilt
driver's older log paths are routed through file-I/O wrappers into the same
folder. The game-specific hooks, shader algorithms and pacing policy were
not intentionally changed. Firmware 9.60 retains the experimental recipe.

The earlier build was reported to give solid 60 FPS on a base PS5 / 9.60 at
60% internal resolution. **The user has now confirmed that the corrected single-folder ELF works.**
No fresh per-frame measurements were supplied with that confirmation.

Use the matching `PPSA38500.xml` settings: normal 30 FPS game mode at 60 Hz,
Internal resolution 60%, GPU memory -1 GiB, and the separate 40/60 FPS unlock
and Weather fix patches off. Use only one resolution patch.

Credits: Swordpdf / ps5-mvfg; Mihawk-99 / PS5 Vulkan; lsfg-vk and Eden Emulator
Project. XML authors are credited in the file. GPL-3.0-or-later. No DLL is included.


## Quiet logging

Keeps `fg-loader.txt`, plus `lsfg-err.txt` and a compact `lsfg-crash.txt` when
needed. Removes known old verbose diagnostics at startup after checking that
the game is closed. It does not delete DLL, module image, settings or unrelated
files. Initialization uses the shared-memory completion/result instead of
`lsfg-ok.txt` or `lsfg-step.txt`. The required AGC import check remains enabled.

Both 30->60 (60 Hz) and 40->120 (120 Hz with the matching 40 FPS patch) modes
remain in the code. The user's confirmed 9.60 result is for 60 FPS; 120 FPS on
that setup and this quiet-logging rebuild require console testing.
