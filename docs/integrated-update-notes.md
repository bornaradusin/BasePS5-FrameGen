# BasePS5-FrameGen — upstream v0.7 integration

Based on Swordpdf/ps5-mvfg tag **v0.7**, commit **13e2a7faa444cabef6ad0848c4007f4278076a01**. This is a custom test build, not an upstream release. No GitHub changes were made.

## All ten updates

1. **Background settings/file access.** Upstream's switch cache and housekeeping thread are integrated. Repeated flag polling and counters leave the frame worker. Custom visual-config and preset saves also run in the background. Flags remain empty files. Initial lookups/startup loading, error reporting and the fallback if the background thread cannot start may still perform direct I/O.
2. **Refresh measurement.** The two-pass refresh fit counts missed vblank periods. The existing one-pending-frame admission threshold remains enabled for successfully measured ~60 Hz / one-generated-frame operation. No zero-queue change.
3. **Startup and allocation handling.** Wait for registration/allocation completion before judging startup. The additional display-buffer check allows completion time and stops waiting if the game closes. Upstream's compiler-heap probe/pool fallback is included for consoles where it applies. Existing AGC imports and custom hook preflight/readback/rollback checks are retained.
4. **Sharpness and colour.** Optional RCAS Low/Medium/High plus Subtle/Vivid/Cinema colour controls, for SDR/HDR. Off by default. Allocated on first use; the post-processing buffers consume about 96 MiB and processing costs GPU time.
5. **Character Guard.** Optional SDR guard for LSFG and MOTION. It uses game motion/depth to protect the player's outline. Off by default to preserve the established LSFG workload. Live motion/depth sampling is adapted to the descriptors' reported texture sizes and converted into the existing reference coordinate system.
6. **FSR3.** Adds upstream's FSR3/Optical Flow generator, with lazy initialisation. Its live motion/depth input sampling is adapted for different reported source texture sizes; the history grids stay fixed. A missing game-input hook retains upstream's optical-flow fallback. PS5 image quality and performance at each custom scale still require hardware testing.
7. **HYBRID.** Adds FSR3 imagery with LSFG handling for the HUD/menu areas. SDR only; HDR uses FSR3. More GPU work than either path alone can be expected, with no FPS improvement promised.
8. **Compact menu and presets.** Five pages retain every existing visual/weather control and advanced patch switch. BASE 60 selects LSFG, 30→60, 60% resolution and 80% draw distance, with guard/sharpening/colour off. Saved presets include visual settings and use flat `preset-*.cfg` files inside `/data/ps5-lsfg/`. A small `presets.list` lets the module find them at launch. No preset subfolder or XML importer is required.
9. **Payload replacement and previous log.** Fork-specific process names let newer waiting payloads replace older ones. Names are compared in full; existing PID/start-time lock checks remain. One previous loader log is retained as `fg-loader-prev.txt` in the same folder. The custom retry-on-every-launch policy remains: no old-guard popup, health-log requirement or deliberate skipped launch.
10. **Game-speed safeguards.** Runtime pacing respects the game's timestep when generation is disabled or output changes. Selecting 40→120 supplies the built-in 40 FPS timing patch at the next launch. Merely forcing a 120 Hz output must not run a stock 30 FPS simulation too fast.

## Retained

- Base PS5 firmware 9.60 profile and generic firmware fallback; no claim that every firmware works.
- `/data/ps5-lsfg/` as the single data/settings/log folder; existing `visuals.cfg` and generator switches are read.
- Automatic base-console GPU memory −1 GiB patch, compact weather v2, visual patch fingerprint/original-byte validation and weather rollback.
- Minimal useful error/crash/loader logs; verbose status files remain suppressed.
- LSFG as the SDR default. Existing saved settings take precedence. Fresh visual defaults remain 60% resolution, stock draw distance; BASE 60 explicitly sets 80% draw distance.

## Validation and limits

The package includes the source, checksums and a machine-readable verification report. Host checks cover menu navigation/settings/presets, refresh fitting with missed vblanks, game-speed rules, queue limits, hook rollback, weather code, shader compilation/validation and ELF embedding/imports. They do not prove PS5 runtime compatibility, rendering quality or sustained FPS. First selecting FSR3/HYBRID or post-processing may pause while pipelines are built and memory is allocated; these are optional comparison modes.

The previously reported solid 60 FPS was on the earlier custom build: base PS5 9.60, LSFG, 60% internal resolution, 80% draw distance. This updated build has not yet been tested on the console. Keep that previous working ELF for comparison.
