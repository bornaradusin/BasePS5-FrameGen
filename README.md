BasePS5-FrameGen
Frame generation and in-game visual controls for a jailbroken PS5, based on Swordpdf/ps5-mvfg.

Requirements
- A jailbroken PS5. This custom build retains the firmware 9.60 configuration.
- Supported game build: PPSA38500 / 01.002.001.
- Your own Lossless Scaling 3.2.2.0 Lossless.dll for LSFG, placed at /data/ps5-lsfg/Lossless.dll. It is not included.
- Compatible display/output for the selected frame-generation mode.
Setup
1. Fully close the game and disable its existing PS Patch System/XML patches. The settings listed below are built into this payload; it does not load an XML file. Avoid another payload applying competing patches.
2. Load BasePS5-FrameGen.elf once with the game closed, then launch the game. This is the automatic launcher: it stays resident and handles later launches. The console's ELF loader must listen on 127.0.0.1:9021.
3. Press L1 + R1 + touchpad click to open the menu.
4. Open Overlay & patches → Visual settings. Use Up/Down to select, Left/Right/Cross to change, and Circle to go back.
5. Fully close and relaunch the game after changing visual settings. A PS5 reboot is not required for ordinary settings changes.
The −1 GiB GPU memory patch is automatic on a base PS5. The non-PSSR upscaler required for frame generation is also selected automatically. No separate XML is needed for either patch.

Use only one launcher. BasePS5-FrameGen-Manual.elf is the alternative for one launch at a time; do not load both versions. A previous version of this custom automatic launcher can be replaced with the game closed. If an upstream automatic launcher is already running, reboot before switching because its lock files use different paths. An automatic launcher survives closing the game; stop it before returning to an older manual build.
Visual settings
Setting	Options	Default
Internal resolution	Stock; 25–65% in 5% steps	60%
Vignette	On / Off	On
Depth of field	On / Off	On
Lens flare	On / Off	On
Motion blur	On / Off	On, unless the existing patch-noblur option is enabled
Draw distance / LOD	Stock; 50, 60, 70, 75, 80, 90, 100%	Stock


Lower draw-distance settings reduce distant detail and may increase visible pop-in. Their FPS benefit depends on the scene and has not been measured in this build. Stock restores the game's own setting; 100% explicitly requests a 1.0 LOD scale.

Internal-resolution percentages are render-scale overrides, not a percentage of the TV resolution. Stock restores the game's own render-scale code. All settings in this table apply at the next game launch.
60 and 120 FPS modes
- 30→60: use normal 30 FPS game mode and 60 Hz output. Leave the separate FPS-unlock patches off for the previously tested setup.
- 40→120: included from upstream; requires a compatible 120 Hz display/output and matching 40 FPS game configuration. This mode has not been verified on the reported 9.60 setup.
A 60 Hz display cannot show 120 distinct frames per second. Generated frames improve displayed motion; they do not increase the game's underlying simulation rate.

SDR defaults to LSFG unless MVFG was explicitly selected. Choose MOTION in the menu to use the game's motion vectors. HDR can select MVFG automatically; the optional LSFG HDR path is also available.

The one-pending-frame threshold near 60 Hz is retained. The build also includes upstream refresh tracking, late-block recovery, limiter cadence, settings-poll scheduling, Zen 2 copy and allocator-alignment improvements, updated MVFG/HDR support, automatic launching, game-patch controls and an optional stats overlay.
One folder
Everything stays in /data/ps5-lsfg/:
- Lossless.dll: your LSFG shader source.
- visuals.cfg: saved visual choices, created when settings are changed in the menu.
- Existing option switches: empty files, not subfolders.
- Small useful loader, automatic-launcher, error and crash logs.
- Small automatic-launcher PID/guard files; sensors.txt when the optional sensor overlay is enabled.
Verbose diagnostic dumps and the old lsfg-ok.txt / lsfg-step.txt status files are not required. Automatic crash recovery skips one launch if a session ends before 300 generated frames, then retries the next launch.
Credits
- Swordpdf / ps5-mvfg: original project, frame generation, menu and upstream improvements.
- Mihawk-99 / PS5 Vulkan and Mesa, lsfg-vk and Eden Emulator Project: graphics driver and LSFG backend work.
- ZiZc3 and HSgod: original visual/XML and resolution patches.
- HSgod / ps5-fpsunlocker-gta6: resolution contexts and LOD-scale patch method/data.
- Kuroosh / vice-mod-menu-ps5: reference original bytes for visual-patch validation.
- Lilpez / LPZ Framegen and leomars32012-cyber: automatic-launch ideas and motion-blur patch.
- X1NONs / PrefBar: sensors. DejaVu Sans: menu font.
Additional upstream credits are preserved in [UPSTREAM-README.md](docs/UPSTREAM-README.md). Based on ps5-mvfg commit 192a8b9c8f3af1fdaa46c2ff38ab3ac5714439fc; patch reference commits are recorded in the source.
Source and license
Licensed under GPL-3.0-or-later, with original and third-party notices preserved in the source. Lossless.dll is not distributed.
