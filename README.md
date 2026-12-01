BasePS5-FrameGen
Frame generation and in-game visual controls for a jailbroken PS5, based on Swordpdf/ps5-mvfg.

An earlier build achieved a solid 60 FPS on a base PS5 / firmware 9.60, using 60% internal resolution, normal 30 FPS game mode, 60 Hz output and the GPU memory −1 GiB patch. The latest weather addition has passed build and host checks; console testing is still pending.
Requirements
- A jailbroken PS5. The build includes known firmware profiles plus a generic fallback for other readable firmware versions; it is not locked to 9.60. Compatibility with every firmware is not guaranteed. The user-confirmed custom setup is base PS5 / firmware 9.60.
- Supported game build: PPSA38500 / 01.002.001.
- Your own Lossless Scaling 3.2.2.0 Lossless.dll for LSFG, placed at /data/ps5-lsfg/Lossless.dll. It is not included.
Install or update
1. Fully close the game.
2. Replace BasePS5-FrameGen.elf, including any copy used by your payload manager's autoload.
3. Keep your existing Lossless.dll and settings in /data/ps5-lsfg/.
4. Disable competing PS Patch System/XML patches for this game. The visual controls and automatic base-console memory patch are built in; no XML is required for them.
5. Load BasePS5-FrameGen.elf once after jailbreaking, with the game closed, then launch the game. It stays resident and automatically handles later launches. The console's ELF loader must listen on 127.0.0.1:9021.
A previous custom automatic launcher can be replaced with the game closed. If an upstream automatic launcher is already running, reboot before switching because its lock files use different paths.

BasePS5-FrameGen-Manual.elf is the alternative for one launch at a time. Use only one launcher. An automatic launcher survives closing the game; stop it before returning to an older manual build.
In-game visual settings
Press L1 + R1 + touchpad click → Overlay & patches → Visual settings.

Up/Down selects; Left/Right/Cross changes; Circle goes back. Fully close and relaunch the game after changing visuals. No PS5 reboot is required for ordinary settings changes.
Setting	Options	Default
Internal resolution	Stock; 25–65% in 5% steps	60%
Vignette	On / Off	On
Depth of field	On / Off	On
Lens flare	On / Off	On
Motion blur	On / Off	On, unless patch-noblur was already enabled
Draw distance / LOD	Stock; 50, 60, 70, 75, 80, 90, 100%	Stock
Weather fix	On / Off	On


Lower draw distance reduces distant detail and may increase pop-in; its FPS benefit has not been measured. Stock restores the game's own setting; 100% explicitly requests a 1.0 LOD scale. Resolution percentages control internal render scale, not a percentage of the TV resolution.

The −1 GiB GPU memory patch is automatic on a base PS5. All settings, useful logs and control files remain in /data/ps5-lsfg/. Visual choices use visuals.cfg; option switches are empty files, not subfolders.
Frame-generation modes
- 30→60: normal 30 FPS game mode and 60 Hz output. Leave the separate FPS-unlock patches off for the previously tested setup.
- 40→120: included from upstream; requires compatible 120 Hz output/display and a matching 40 FPS game configuration. This mode has not been verified on the reported 9.60 setup.
SDR defaults to LSFG unless another generator was saved. MOTION uses the game's motion vectors. HDR can select MVFG automatically; the optional LSFG HDR path is also available.

Keep LSFG selected for the reduced-resolution 60% setup. Upstream MVFG assumes 2560×1440 render inputs; reduced internal-resolution presets have not been verified with that path.

The one-pending-frame threshold near 60 Hz, pacing improvements, optional stats overlay and preceding upscaler-hook validation/rollback changes are retained. Generated frames improve displayed motion without increasing the game's simulation rate.
Weather fix
Weather fix v2 is enabled by default, including when upgrading an existing visuals.cfg. Its On/Off switch is under Overlay & patches → Visual settings → Weather fix. It applies after fully closing and relaunching the game. Your saved resolution, draw distance and other options are preserved.

This uses the compact month-based weather patch from the supplied XML, with original bytes checked against its author’s earlier source release. It restores season selection based on the in-game month; it does not force rain immediately. The patch checks the game fingerprint, original instructions and unused stub space before writing, verifies each write and rolls back the weather transaction on failure. No separate XML or extra folder is required. Console testing of this addition is pending.
Retained launcher fix
Removed the false “Frame generation did not start properly last time” warning and the deliberate one-launch skip caused by a leftover guard file. The launcher now attempts every launch, even if that file cannot be deleted. No manual file deletion is needed.

The former automatic one-launch crash fallback is removed. Real loader errors and duplicate-launcher protection remain. This launcher behaviour is retained in the weather update. No FPS or latency gain is claimed for the weather addition.
Credits
- Swordpdf / ps5-mvfg: original project, frame generation, menu and upstream improvements.
- Mihawk-99 / PS5 Vulkan and Mesa, lsfg-vk and Eden Emulator Project: graphics driver and LSFG backend.
- idarius / ZiZc3: the compact weather fix. ZiZc3 and HSgod: visual/XML, resolution and LOD patch work.
- Kuroosh: reference original bytes for visual-patch validation.
- holdmysocks: runtime-upscaler hooks. bsk193: upstream pacing and HUD improvements.
- Lilpez / LPZ Framegen and leomars32012-cyber: automatic-launch ideas and motion-blur patch.
- X1NONs / PrefBar: sensors. DejaVu Sans: menu font.
Additional credits: [UPSTREAM-README.md](docs/UPSTREAM-README.md). Original and third-party notices are preserved in the source.

GPL-3.0-or-later. Lossless.dll is not distributed. Build instructions: [BUILD.md](BUILD.md).
