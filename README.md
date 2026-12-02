# BasePS5-FrameGen

**Current release: v0.5.0**

Frame generation and in-game visual controls for a **jailbroken PS5**, based on [Swordpdf/ps5-mvfg](https://github.com/Swordpdf/ps5-mvfg). Version 0.5.0 incorporates fixes from upstream **v0.8** alongside the features introduced in v0.4.0, adapted for this project's visual controls and single-folder setup.

[Download the release](https://github.com/bornaradusin/BasePS5-FrameGen/releases)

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

When updating, replace any copy used by your payload manager or autoload setup too. Existing saved settings are preserved.

**No PS Patch System or separate XML is required for the built-in controls.** Disable external patches that conflict with them. The **GPU memory −1 GiB patch is applied automatically on a base PS5**.

## In-game menu

Press **L1 + R1 + touchpad click** to open the menu.

Use **Up/Down** to select, **Left/Right/Cross** to change a value and **Circle** to go back.

| Page | Controls |
| --- | --- |
| **Main** | Preset, mode, generator, sharpness, colour/contrast, Tuning and Game patches. |
| **Tuning** | HUD handling, scene changes, Character Guard, applicable LSFG settings and Save as preset. |
| **Game patches** | Overlay, motion blur, skip-intro option and Visual settings. |
| **Game patches → Visual settings** | Internal resolution, vignette, depth of field, lens flare, draw distance and Weather fix. |
| **Visual settings → Advanced patches** | PSSR, GPU memory and close-game fix. |

Visual and game-patch changes apply after **fully closing and relaunching the game**. Ordinary settings changes do not require a PS5 reboot. Generation controls apply live where supported. First use of FSR3/HYBRID or picture processing can briefly pause while it initialises.

## Frame-generation options

| Generator | Description |
| --- | --- |
| **LSFG** | Lossless Scaling frame generation using image-based optical flow. The SDR default and the generator used for the earlier reported solid-60-FPS setup. |
| **MOTION** | Uses the game's motion vectors and depth. Input sampling is adapted for different reported texture sizes; quality at reduced resolution still needs console testing. |
| **FSR3** | Alternative frame generation using optical flow and available game motion/depth information. Select **Generator → FSR3**. This is **frame generation, not FSR resolution upscaling**. |
| **HYBRID** | Combines FSR3 imagery with LSFG handling for HUD/menu areas. SDR only; HDR uses FSR3. Adds processing work. |

**Character Guard** is optional for LSFG and MOTION in SDR and aims to reduce ghosting around the player. **RCAS sharpening** and **colour/contrast presets** are also available. These options are off by default. Picture processing uses approximately **96 MiB of buffers when initialised**, plus GPU time.

LSFG remains the SDR default unless another generator was saved. HDR can use MOTION automatically; an experimental LSFG HDR option is available under Tuning.

| Mode | Output and requirements |
| --- | --- |
| **30→60** | Normal 30 FPS game mode with one generated frame per real frame, for 60 Hz output. |
| **40→120** | Two generated frames per real frame. Requires a compatible 120 Hz display/output and the matching 40 FPS timing patch, applied at the next launch. |
| **60→120** | One generated frame per real frame. Requires compatible 120 Hz output and enough real-frame performance. |
| **UNLOCKED / OFF** | Options for real frames without frame generation; the game-speed safeguards respect the game's timing. |

120 FPS modes are included but have not been verified on the reported base-PS5/9.60 setup. Frame generation increases displayed frame count; it does not increase the game's simulation or input-sampling rate.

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

An earlier custom build delivered user-reported **solid 60 FPS on a base PS5 running firmware 9.60**, using LSFG, 60% internal resolution, 80% draw distance and 60 Hz output. This is an earlier result, not a benchmark of every v0.4.0 generator.

Internal resolution offers **Stock and 25–65% in 5% steps**. It scales the internal render target rather than the TV's resolution. Draw distance offers **Stock, 50, 60, 70, 75, 80, 90 and 100%**; lower values reduce distant detail and may increase pop-in.

Existing choices are preserved until changed. On a fresh configuration, resolution defaults to **60%** and draw distance to **Stock**; selecting **BASE 60** sets draw distance to **80%**. Vignette, depth of field, lens flare and motion blur have On/Off controls.

## Weather fix and single-folder storage

**Compact Weather fix v2 is On by default**, including older configurations missing its setting. It enables month-based season selection and **does not force immediate rain**. Its original-byte checks and rollback protection are retained.

Everything stays in **`/data/ps5-lsfg/`**:

- **`Lossless.dll`** — your own Lossless Scaling DLL.
- **`visuals.cfg`** — saved visual settings.
- **`preset-*.cfg`** — custom presets, saved directly in the same folder.
- **`presets.list`** — preset index maintained for the menu.
- Useful loader/error/crash logs, including **`fg-loader-prev.txt`**.

No preset subfolder is created. Option switches are empty files. Verbose diagnostic/status output remains suppressed, and the previous false-start popup and deliberate one-launch skip remain removed.

## New in v0.5.0

1. **Shader-compilation reliability:** dedicated compiler working memory and compilation on the larger worker stack address an identified startup-crash cause.
2. **MOTION fast-pan fixes:** improved background reconstruction reduces duplicate character outlines and streaks around moving edges.
3. **Compass rendering:** MOTION and FSR3 protect individual compass pixels in SDR while interpolating the scene behind them, reducing broken lettering and delayed rectangular patches.
4. **Character Guard:** improved HUD protection, source-pixel checks and reuse of its calculations. Applies when the optional guard is enabled with LSFG or MOTION in SDR.
5. **Cheaper sharpening and colour processing:** MOTION and FSR3 in SDR can build generated imagery from preprocessed real frames. LSFG, HYBRID and HDR retain their existing processing path.

The new MOTION sharpening path can look slightly softer during movement. The performance improvement applies when sharpening/colour processing is enabled in the supported modes; it is not a general LSFG FPS boost.

The one-pending-frame threshold near 60 Hz, LSFG default, BASE 60 preset, weather fix, visual settings, automatic memory patch and launcher retry fix are retained. Existing settings remain in **`/data/ps5-lsfg/`**; allocation failures append to the existing error log.

v0.4.0 features remain available: four generators, RCAS/colour controls, compact menu, flat custom presets, background settings handling, refresh measurement, startup waits and game-speed safeguards.

## Testing status

The v0.5.0 release passed **build checks, host regression tests and validation of 31 shader modules**. Console testing of this custom release is pending. Upstream v0.8 was tested on a PS5 Pro / 13.00 in SDR; base PS5 and HDR were not tested for that upstream release.

FSR3 is not confirmed faster than LSFG on this setup. Compare generators using the same settings and location. New picture-processing options may increase GPU workload; performance gains are not guaranteed.

## Credits

- [Swordpdf / ps5-mvfg](https://github.com/Swordpdf/ps5-mvfg) — original project and upstream improvements.
- **Mihawk-99 / PS5 Vulkan and Mesa**, **lsfg-vk**, **Eden Emulator Project** — graphics driver and LSFG backend.
- **arctco**, **AMD FidelityFX / GPUOpen** — upstream FSR3 integration and algorithms.
- **hadobedo**, **bsk193**, **holdmysocks** — upstream performance, pacing/HUD and hook contributions.
- **idarius / ZiZc3**, **HSgod**, **Kuroosh** — weather, visual/resolution/LOD patches and original-byte references.
- **Lilpez / LPZ Framegen**, **leomars32012-cyber**, **X1NONs / PrefBar**, **DejaVu Sans** — launcher ideas, patches, sensors and font.

## Source and build

The matching source is attached to the release as **`BasePS5-FrameGen-source.tar.xz`**. Use that archive when building this release; it includes build instructions, original notices and the verification report. The repository’s automatic GitHub source archives reflect the tagged repository tree.

## Licence

**GPL-3.0-or-later**, with original third-party notices preserved in the source. AMD shader notices are included in `native/m3b3/fsr3/README.md`. `Lossless.dll` is not redistributed.
