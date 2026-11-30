# BasePS5-FrameGen console tools

Follow the repository README for the tested settings. All console files use
`/data/ps5-lsfg/`, including your own `Lossless.dll`, logs, module image and
optional empty setting files. No additional folder is needed.

- `python tools/setup_console.py <console-ip> <Lossless.dll>` uploads the DLL.
  It does not enable MVFG or other settings automatically.
- `python tools/setup_console.py <console-ip> --flags list` lists setting files.
- `python tools/setup_console.py <console-ip> --flags set mvfg` creates the MVFG marker.
- `python tools/setup_console.py <console-ip> --flags clear mvfg` removes it.
- `python tools/collect_logs.py <console-ip>` downloads the text logs.

In SDR, the `mvfg` file selects motion-vector generation; otherwise LSFG is used.
HDR can select MVFG automatically. Full build notes: `docs/SETUP-AND-BUILD.md`.

Original project: Swordpdf/ps5-mvfg. Original credits and licenses are retained.
