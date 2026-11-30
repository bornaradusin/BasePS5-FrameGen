# Single-folder build

All console data and setting files use `/data/ps5-lsfg/`. The DLL stays at
`/data/ps5-lsfg/Lossless.dll`. The default quiet build keeps `fg-loader.txt`, with `lsfg-err.txt` and
`lsfg-crash.txt` when needed. It suppresses verbose diagnostics and status files.
The loader removes only known obsolete diagnostics after checking the game is
closed; DLL, module image, settings and unrelated files are preserved.
Initialization uses the existing shared-memory completion/result fields.

Optional settings are empty files, not directories. For example:

- `mvfg`: select motion-vector generation in SDR; absent means LSFG in SDR.
- `flow50`, `flow75`, `flow100`: optional LSFG optical-flow settings (one only).
- `nosuspend`, `off`, `gens0`, `gens1`, `hdr`, `sdr`: upstream controls.

HDR can auto-select MVFG. The directory's existence alone does not select it.
No settings are automatically created by the DLL-upload helper.

## Build

See upstream BUILD.md for dependencies. Use LLVM, both public PS5 payload SDKs,
Vulkan headers and the original native module link tool. No Lossless.dll is
needed to compile the tester payload; users supply it on their console.

1. Prepare the public SDKs and native tool with `bash toolchain/setup.sh`.
2. Obtain https://github.com/Swordpdf/PS5SX2 and set `PS5SX2` to that checkout.
   This build used revision `6ca7271e90ae0b7907d602fdd2543ba1796edfb6`.
3. Put the LLVM tools on PATH and run `bash build-baseps5.sh`.
4. Output is `dist/BasePS5-FrameGen.elf`.

The script rebuilds the in-game module and loader. It reuses the original shader
headers and prebuilt driver archives. `fs_paths.cpp` plus linker `--wrap=open`
and `--wrap=fopen` redirect the older paths inside those archives. The required `sceAgcCbNop` SDK import is retained and checked before packaging.
It must not be linked to zero: that disables frame generation.
The loader uses `TESTER=1`, `SF_POOL_BYTES=0` and the experimental 9.60 row.

The corrected single-folder binary was confirmed working by the user. This
quiet rebuild changes file handling and needs a new console test; see
quiet-build-checks.json. The release ELF is named BasePS5-FrameGen-Quiet.elf.

## Tools

`tester-package/tools/setup_console.py` uploads your own supported DLL without
changing mode settings. `--flags set mvfg` creates an empty marker file and
`--flags clear mvfg` removes it. `collect_logs.py` reads this directory's text
logs. These tools do not remove any old logs or settings outside the directory.

All original project and third-party licenses remain in the source tree.
