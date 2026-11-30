# BasePS5-FrameGen

Frame generation for a **jailbroken PS5**.

**Tested on a base PS5 running firmware 9.60 with 60% internal resolution: reported solid 60 FPS.**

## Frame-generation modes

- **30 → 60 FPS:** normal 30 FPS game mode and 60 Hz output.
- **40 → 120 FPS:** matching 40 FPS game patch and a compatible **120 Hz** display/output.

The 9.60 result above is for 60 FPS. The 120 FPS mode has not been confirmed on that setup.

## Tested 60 FPS settings

- PS5 output: **60 Hz**; normal **30 FPS** game mode.
- Enable **Internal resolution 60% (choose ONE)** in the supplied XML.
- Enable **GPU memory -1 GiB (base PS5 frame generation)**.
- Keep the separate **40 FPS**, **60 FPS unlock** off. The xml has loads of options so play around and see what looks best for you.
- **MVFG folder:** not created in the tested setup. `/data/ps5-lsfg/mvfg` is an optional **empty file**, not another folder: it selects motion-vector/depth generation in SDR. Without it SDR uses LSFG; HDR can select MVFG automatically.
- Put your own **Lossless Scaling 3.2.2.0** `Lossless.dll` in `/data/ps5-lsfg/`.

Load `BasePS5-FrameGen.elf` with the game closed, then start the game. All files use **`/data/ps5-lsfg/`**. The quiet build keeps `fg-loader.txt` and creates error/crash logs only when needed. Routine diagnostics and status files are removed; keep your DLL, `module.img` and settings.
The XML targets **PPSA38500 / version 01.002.001**.

**THIS WAS SIMPLY MADE AS I WAS TOO EAGER TO WAIT, I HAVE A PS5 BASE FAT WITH 9.60FW AND EVERYTHING IS SORROUNDING THIS, IT COULD VERY WELL WORK ON OTHER FIRMWARES BUT IS PROVIDED AS-IS!**

## Credits

- **[Swordpdf / ps5-mvfg](https://github.com/Swordpdf/ps5-mvfg)** — original frame-generation project.
- **Mihawk-99** — PS5 Vulkan driver, with Mesa-derived components.
- **lsfg-vk and Eden Emulator Project** — LSFG backend.
- **ZiZc3, Criminal, HSgod, EizoVoid and idarius** — XML patch contributions, as credited in the file.

The corrected single-folder build was confirmed working. This quiet-logging update needs a fresh console test.

GPL-3.0-or-later. Original license notices are retained in the source archive. Lossless.dll is not included.
