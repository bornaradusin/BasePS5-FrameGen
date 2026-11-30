# BasePS5-FrameGen

Frame generation for a **jailbroken PS5**.

**Tested on a base PS5 running firmware 9.60 with 60% internal resolution: reported solid 60 FPS.**

## Settings for 30 → 60 FPS

- PS5 output: **60 Hz**; normal **30 FPS** game mode.
- Enable **Internal resolution 60% (choose ONE)** in the supplied XML.
- Enable **GPU memory -1 GiB (base PS5 frame generation)**.
- Keep the separate **40 FPS**, **60 FPS unlock**, and **Weather fix** patches off. Use only one resolution patch.
- **MVFG folder:** not created in the tested setup. `/data/ps5-lsfg/mvfg` is an optional **empty file**, not another folder: it selects motion-vector/depth generation in SDR. Without it SDR uses LSFG; HDR can select MVFG automatically.
- Put your own **Lossless Scaling 3.2.2.0** `Lossless.dll` in `/data/ps5-lsfg/`.

Load `BasePS5-FrameGen.elf` with the game closed, then start the game. All DLL, module, logs, captures and setting files are kept in **`/data/ps5-lsfg/`**.
The XML targets **PPSA38500 / version 01.002.001**.

## Credits

- **[Swordpdf / ps5-mvfg](https://github.com/Swordpdf/ps5-mvfg)** — original frame-generation project.
- **Mihawk-99** — PS5 Vulkan driver, with Mesa-derived components.
- **lsfg-vk and Eden Emulator Project** — LSFG backend.
- **ZiZc3, Criminal, HSgod, EizoVoid and idarius** — XML patch contributions, as credited in the file.

The single-folder rebuild needs a fresh console test; the 60 FPS report above is from the earlier build.

GPL-3.0-or-later. Original license notices are retained in the source archive. Lossless.dll is not included.
