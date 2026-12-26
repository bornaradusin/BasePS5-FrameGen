# BasePS5-FrameGen

**Current release: v0.7.1**

Frame generation and in-game visual controls for a **jailbroken PS5**, based on [Swordpdf/ps5-mvfg](https://github.com/Swordpdf/ps5-mvfg). Version 0.7.0 adds selected upstream improvements for input pacing, weather, LSFG startup, the menu and live resolution switching, adapted for this project's visual controls and single-folder setup.

[Download the release](https://github.com/bornaradusin/BasePS5-FrameGen/releases)

<p align="right">
  <a href="https://www.buymeacoffee.com/bornaradusin">
    <img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" width="140">
  </a><br>
  <sub>☕ All support goes to the Claude subscription and other costs that keep these projects going. Every coffee helps keep the updates coming. Thank you!</sub>
</p>

## Requirements

- A **jailbroken PS5**.
- Supported game build: **PPSA38500 / 01.002.001**.
- Your own **Lossless Scaling 3.2.2.0 `Lossless.dll`**, placed at:

  ```text
  /data/ps5-lsfg/Lossless.dll
  ```

`Lossless.dll` is not included. Firmware **9.60** has a dedicated profile. Other known profiles and a generic firmware fallback are included, but compatibility with every firmware is not guaranteed.

## Installation

1. Download and extract the release.
2. Fully close the game and stop any different resident frame-generation launcher.
3. Keep your existing DLL and settings in **`/data/ps5-lsfg/`**.
4. Load **one** payload from the table below, then launch the game.

| Payload | How to use it |
| --- | --- |
| **`BasePS5-FrameGen.elf`** | Automatic launcher. Load once after jailbreaking; it handles later game launches. Requires the ELF loader listening on `127.0.0.1:9021`. |
| **`BasePS5-FrameGen-Manual.elf`** | Manual payload. Send before each game launch. Stop the automatic launcher before using it. |

When updating, replace any copy used by your payload manager or autoload setup too. Existing saved settings are preserved; an older weather ON setting migrates to DYNAMIC, while OFF stays OFF.

**No PS Patch System or separate XML is required for the built-in controls.** Disable external patches that conflict with them. The **GPU memory −1 GiB patch is applied automatically on a base PS5**.

## In-game menu

Press **L1 + R1 + touchpad click** to open the menu.

Use **Up/Down** to select, **Left/Right/Cross** to change a value and **Circle** to go back.

| Page | Controls |
| --- | --- |
| **Main** | Preset, mode, generator, sharpness, colour/contrast, Tuning, Upscaling and Game patches. |
| **Upscaling** | GAME TAA, output resolution and live render resolution. |
| **Tuning** | Anti-Lag, HUD handling, UI masks where applicable, scene changes, Character Guard, applicable LSFG settings and Save as preset. |
| **Game patches** | Launch resolution, overlay, motion blur, skip-intro option, Visual settings and Auto-launch. |
| **Game patches → Visual settings** | Internal resolution, vignette, depth of field, lens flare, draw distance and Weather fix. |
| **Visual settings → Advanced patches** | PSSR, GPU memory and close-game fix. |

Visual and game-patch changes apply after **fully closing and relaunching the game**. Ordinary settings changes do not require a PS5 reboot. Generation controls apply live where supported. First use of FSR3 or picture processing can briefly pause while it initialises.

**Tuning → Anti-Lag** offers optional controller-input pacing. It starts **OFF** unless you saved ON, applies live without restarting the game or PS5, and is included in custom presets. It pauses while the frame-generation menu is open or generation is stopped. It retains our existing one-pending-frame threshold near 60 Hz.

## Frame-generation options

| Generator | Description |
| --- | --- |
| **LSFG** | Lossless Scaling frame generation using image-based optical flow. The SDR default and the generator used for the earlier reported solid-60-FPS setup. |
| **MOTION** | Uses the game's motion vectors and depth. Inputs follow the actual render size, including live size changes. |
| **FSR3** | Alternative frame generation using optical flow and available game motion/depth information. Select **Generator → FSR3**. This is **frame generation, not FSR resolution upscaling**. |

**Character Guard** is optional for LSFG in SDR/HDR and MOTION in SDR. LSFG includes the new head/hair correction. **RCAS sharpening** and **colour/contrast presets** are also available. These options are off by default. Picture processing tries approximately **96 MiB of buffers**, with a **64 MiB fallback** if needed, plus GPU time.

Old HYBRID selections and presets now select **FSR3**, following upstream’s removal of the separate HYBRID path. Exact UI masks protect supported generators.

LSFG remains the SDR default unless another generator was saved. HDR can use MOTION automatically; an experimental LSFG HDR option is available under Tuning.

| Mode | Output and requirements |
| --- | --- |
| **30→60** | Normal 30 FPS game mode with one generated frame per real frame, for 60 Hz output; also supported live on 120 Hz output by holding each shown frame for two refreshes. |
| **40→120** | Two generated frames per real frame. Requires a compatible 120 Hz display/output and matching game timing, applied live. |
| **60→120** | One generated frame per real frame. Requires compatible 120 Hz output and enough real-frame performance. |
| **UNLOCKED / OFF** | Options for real frames without frame generation; the game-speed safeguards respect the game's timing. |

120 FPS modes require compatible 120 Hz output and sufficient game performance. Frame generation increases displayed frame count; it does not increase the game's simulation or input-sampling rate.

## BASE 60 preset and visual settings

The **BASE 60** preset selects:

| Setting | Value |
| --- | --- |
| Generator | **LSFG** |
| Mode | **30→60** |
| Internal resolution | **60%** |
| Draw distance | **80%** |
| Character Guard | **Off** |
| Sharpness and colour processing | **Off** |
| Anti-Lag | **Off** |

Internal resolution offers **Stock and 25–65% in 5% steps**, plus the named launch profiles below. It scales the internal render target rather than the TV's resolution. Draw distance offers **Stock, 50, 60, 70, 75, 80, 90 and 100%**; lower values reduce distant detail and may increase pop-in.

Existing choices are preserved until changed. On a fresh configuration, resolution defaults to **60%** and draw distance to **Stock**; selecting **BASE 60** sets draw distance to **80%**. Vignette, depth of field, lens flare and motion blur have On/Off controls.

The new launch profiles are **QUALITY 1440P**, **BALANCED 1260P**, **FAST 1188P** and **PERF 1116P**. The launch-profile row and percentage row share one saved resolution setting. Selecting BASE 60 restores the custom 60% choice. QUALITY/PERFORMANCE presets are also available, alongside BASE 60 and LIGHT.

**Upscaling → GAME TAA** enables live lower render choices through the game’s own reset; this can cause a short hitch. AS LAUNCHED restores the launch size. **4K output requires a stock QUALITY 1440P launch**, then GAME TAA. Live upscaling starts OFF each launch; your launch resolution remains saved. It never requests a render size above the launch allocation. The menu shows the actual render/output dimensions and keeps your selection while a change is pending. It stays open through the game reset, retries unsuccessful changes within a bounded period, and can complete OFF recovery after a later game reset. HUD masks rediscover the UI layer after a live resolution reset.

## Weather fix and single-folder storage

**DYNAMIC weather is the default**, using HSgod’s forecast bypass plus the expanded **181-cycle selection**. The weather can select from the full cycle table instead of the region’s sunny list. Older weather ON settings migrate to DYNAMIC; explicit OFF stays OFF. COMPACT keeps the earlier month-based fix available as an alternative. **Only one method runs at a time**, neither forces immediate rain, and changes apply at the next launch. Original-byte checks and rollback protection are retained.

Everything stays in **`/data/ps5-lsfg/`**:

- **`Lossless.dll`** — your own Lossless Scaling DLL.
- **`visuals.cfg`** — saved visual settings.
- **`preset-*.cfg`** — custom presets, saved directly in the same folder.
- **`presets.list`** — preset index maintained for the menu.
- Useful loader/error/crash logs, including **`fg-loader-prev.txt`**.

No preset subfolder is created. Option switches are empty files. Verbose diagnostic/status output remains suppressed, and the previous false-start popup and deliberate one-launch skip remain removed.

## New in v0.7.1

**Lighter while it waits.** With the automatic launcher on, the payload waiting for the game no longer scans every running program about 33 times a second while you play other games or use the console. It scans quickly only for 10 seconds after a program starts (as the game does), and otherwise about twice a second, so it still catches the game at launch. Nothing else changes.

## New in v0.7.0

1. **Optional Anti-Lag:** live ON/OFF controller-input pacing under Tuning, saved with settings and custom presets. OFF by default.
2. **Expanded DYNAMIC weather:** all 181 weather cycles, with original-byte checks, rollback and mutually exclusive DYNAMIC / COMPACT / OFF choices.
3. **LSFG startup memory:** LSFG shader compilation uses the dedicated compiler arena, retaining our existing larger-block reuse.
4. **Menu input:** avoids duplicate button presses during uneven frame pacing.
5. **Live resolution switching:** preserves menu selections, displays actual dimensions, keeps the menu open through resets and improves bounded retry/OFF recovery.
6. **HUD mask recovery:** searches for the game’s UI layer again after a live resolution reset and suspends mask reads until it is found.

The **one-pending-frame threshold near 60 Hz**, LSFG default, BASE 60 preset, visual settings, automatic memory patch and launcher retry fix are retained. FSR3 queue recovery is confined to measured ~60 Hz; 120 Hz keeps its existing admission threshold. Everything remains in **`/data/ps5-lsfg/`**, including flat presets and optional `uimask.cfg` / `uidesc.cfg` UI-layer cache files.

FSR3 is not confirmed faster than LSFG on this setup. Compare generators using the same settings and location. New picture-processing options may increase GPU workload; performance gains are not guaranteed.

## Credits

- [Swordpdf / ps5-mvfg](https://github.com/Swordpdf/ps5-mvfg) — original project and upstream improvements.
- **Mihawk-99 / PS5 Vulkan and Mesa**, **lsfg-vk**, **Eden Emulator Project** — graphics driver and LSFG backend.
- **arctco**, **AMD FidelityFX / GPUOpen** — upstream FSR3 integration, Anti-Lag input pacing and algorithms.
- **hadobedo**, **bsk193**, **holdmysocks**, **VibePorter**, **ljk1291** — upstream performance, pacing/HUD and hook contributions.
- **emoose** — UI-layer rediscovery after live resolution changes and upstream payload improvements.
- **idarius / ZiZc3**, **HSgod**, **Kuroosh** — weather, visual/resolution/LOD patches and original-byte references.
- **Lilpez / LPZ Framegen**, **leomars32012-cyber**, **X1NONs / PrefBar**, **DejaVu Sans** — launcher ideas, patches, sensors and font.

## Source and build

The matching source is attached to the release as **`BasePS5-FrameGen-source.tar.xz`**. Use that archive when building this release; it includes build instructions, original notices and the verification report. The repository’s automatic GitHub source archives reflect the tagged repository tree.

## Licence

**GPL-3.0-or-later**, with original third-party notices preserved in the source. AMD shader notices are included in `native/m3b3/fsr3/README.md`. `Lossless.dll` is not redistributed.
