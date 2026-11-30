# BasePS5-FrameGen

A base-PS5 build of [Swordpdf/ps5-mvfg](https://github.com/Swordpdf/ps5-mvfg),
with an experimental firmware 9.60 profile and diagnostic output grouped in
`/data/fg/`.

**Download and use [BasePS5-FrameGen.elf](https://github.com/bornaradusin/BasePS5-FrameGen/releases/download/v0.1.0/BasePS5-FrameGen.elf).** It is the
same binary as the tested `baseps5-mvfg-fw960-grouped-logs-EXPERIMENTAL.elf`;
only the filename changed.

## Downloads and source

- [Releases](https://github.com/bornaradusin/BasePS5-FrameGen/releases)
- [Complete modified source ZIP](https://github.com/bornaradusin/BasePS5-FrameGen/releases/download/v0.1.0/BasePS5-FrameGen-source.zip)

The complete source tree, including the driver, original licenses, modified
loader, tests and build scripts, is supplied in the source ZIP. Extract it
before following the build instructions below. The repository landing page
contains the setup guide; source files are in the downloadable archive.

## Reported result

One user reports a solid **60 FPS** on a **base PS5 running firmware 9.60**
with a **60% internal-resolution setting**. This is one reported run, not a
benchmark or a guarantee. Scene, duration, counter method, rendered/generated
frame split, and confirmed active generator were not recorded. The percentage
is the user's setting label, not a verified pixel dimension.

The 9.60 profile remains marked untested in the compiled binary. This first
release preserves the exact file that was tested rather than rebuilding it
to change status text. Other consoles, backports and scenes need their own tests.

## Compatibility and requirements

- A jailbroken **base PS5**; firmware 9.60 has the single user report above.
- The specific **PPSA38500 game build and matching backport** this project hooks.
  The supplied patch metadata targets **AppVer 01.002.001**. This is not a
  universal frame-generation payload for other games.
- Your own **Lossless Scaling 3.2.2.0** `Lossless.dll`, copied to
  `/data/ps5-lsfg/Lossless.dll`. No DLL is distributed here. The payload checks it
  before loading, including when you intend to use motion-vector generation.
- The matching **GPU memory -1 GiB (base PS5 frame generation)** game patch from
  [patches/PPSA38500.xml](https://github.com/Swordpdf/ps5-mvfg/blob/2b0249f57905338c03eb979c425a446690bfcf2b/patches/PPSA38500.xml). Lower internal resolution does
  not replace this memory patch. Confirm your game/backport matches the patch.
- The loader is built with **`SF_POOL_BYTES=0`**, avoiding the separate 1.25 GiB
  device-memory pool. This is an additional memory setting, not the game patch.

## Which frame generation?

**MVFG** uses the game's motion vectors and depth. Create an empty directory:

```text
/data/ps5-fg-mvfg
```

The directory is a runtime setting flag, not a log directory. In SDR, absence
of this flag selects **LSFG**, which estimates motion from rendered images
using optical flow. Upstream also selects MVFG automatically when HDR is detected.
A flag requests a mode; initialization and the logs establish whether it ran.

## Setup

| PS5 output | Game setup | Intended mode |
| --- | --- | --- |
| 60 Hz | Normal 30 FPS game mode; disable the 40 FPS patch | 30 real + 30 generated, targeting 60 displayed FPS |
| 120 Hz | Matching 40 FPS game patch and supported 120 Hz output | 40 real + 80 generated, targeting 120 displayed FPS |

These are pacing targets, not promised performance. The module measures the
active display timing. A 1080p TV can use the 60 Hz setup.

1. Apply the matching base-PS5 memory patch and prepare the output/FPS settings
   above. Do not stack conflicting FPS patches.
2. Put your DLL at `/data/ps5-lsfg/Lossless.dll` and create the empty
   `/data/ps5-fg-mvfg` directory if you want motion-vector generation.
3. Close the game completely.
4. Send **`BasePS5-FrameGen.elf`** using your payload loader, then launch the game.
5. Enter gameplay. The payload waits for the world before loading generation.
6. Close the game before sending another generation payload or changing builds.
   Never load multiple frame-generation payloads into the same running game.

The optional firmware probe is a diagnostic, not the frame-generation payload.
It can be built with `native/m2r/build-fwprobe.sh` and collects reports without
patching the game. For a new 9.60 setup, two runs can compare allocator addresses.

## Logs

`/data/fg/` is created automatically. Important files:

| File | Contents |
| --- | --- |
| `fg-loader.txt` | Launch, game checks and module-loading progress |
| `worker.txt` | Timing, frame counts and active generator changes |
| `lsfg-dbg.txt`, `lsfg-err.txt` | Module diagnostics |
| `lsfg-crash*.txt`, `hang.*` | Crash/hang diagnostics, when produced |
| `fwprobe*.txt` | Firmware-probe reports, if the probe was run |

Look in `worker.txt` for `MOTION-VECTOR frame generation (mvfg)` and check for
initialization failures. Save logs before another run overwrites them. In a
report, include the console, firmware, game/backport, patch settings, display
output, actual scene/test duration, and both `game_fps` and `gen_fps` values.
Review logs before posting them publicly.

DLL/runtime data remain under `/data/ps5-lsfg/`, including the loader's
`module.img`. Runtime setting flags retain their upstream `/data/ps5-fg-*`
locations. Only diagnostic logs and captures are grouped under `/data/fg/`.

## Changes and source

Based on upstream commit `2b0249f57905338c03eb979c425a446690bfcf2b`.

- Added a 9.60 row using the previous generic recipe: 4 extra buffers, memory
  type 12, no early module region, and allocator fallback **zero**. This is not
  a measured firmware-specific allocator recipe. Other unlisted firmware is refused.
- Grouped loader, module, driver diagnostic strings and optional probe output.
- Kept game fingerprints, per-write checks, and the upstream frame-generation
  algorithms. Module executable bytes are unchanged; only diagnostic strings
  were rewritten in place, with addresses and binary layout preserved.
- Built the loader with `TESTER=1`, `SF_POOL_BYTES=0`, SDK v0.50 and LLVM 19.1.7.

The release module matches the upstream v0.2 `baseps5.elf` module exactly before
log-path edits (SHA-256 `6741b9eda60d8cdc0ae3b807fb5dbfe689b3399c80ac3c9bb17c6a918531b5ee`).
`group_logs_module.py` records every string edit. `build-baseps5.sh` pins this
module hash and refuses an unexpected replacement.

To rebuild just this loader using the upstream release module:

```bash
export PS5_PAYLOAD_SDK=/absolute/path/to/ps5-payload-sdk
export LLVM_BIN=/absolute/path/to/llvm/bin
bash build-baseps5.sh
# output: dist/BasePS5-FrameGen.elf
```

The script downloads the upstream module-bearing payload, verifies the module,
redirects diagnostic strings and builds the loader. Set `INPUT_BASEPS5` to the
original upstream payload path to use a local copy instead. This module-reuse
path avoids a full driver/module rebuild; the source and instructions for that
are in BUILD.md in the source ZIP. The wider project's README is preserved in
docs/UPSTREAM-README.md in the source ZIP.

Host tests cover firmware selection, unresolved allocator handling, repeat
buffer registrations and log bounds. The payload/module ELF layouts and the
unchanged module executable segments were also checked. These checks do not
replace console testing.

## Credits and license

Original project: [Swordpdf/ps5-mvfg](https://github.com/Swordpdf/ps5-mvfg).
PS5 Vulkan driver: Mihawk-99, with Mesa-derived components. LSFG backend:
lsfg-vk and Eden Emulator Project. All original copyright notices and bundled
third-party licenses are retained. This fork is **GPL-3.0-or-later**; see
[the original GPL license](https://github.com/Swordpdf/ps5-mvfg/blob/2b0249f57905338c03eb979c425a446690bfcf2b/LICENSE) and upstream/per-component notices. Lossless Scaling belongs
to its developer and is not included.
