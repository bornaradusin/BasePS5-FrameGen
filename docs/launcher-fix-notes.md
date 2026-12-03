# Automatic launcher fix

The old launcher created `/data/ps5-lsfg/guard` before arming and deliberately skipped a later launch if that file remained. The file could survive without a confirmed crash: the game-side cleanup depends on a background writer, reaching its generated-frame threshold and filesystem deletion access. A reboot or ending a session early can also leave it behind. The user's exact reason for the uncleared file has not been confirmed from console logs.

This update removes the file-based one-launch skip. The launcher attempts every launch, cleans up the legacy marker once where possible, and proceeds even if deletion fails. Real loader errors and duplicate-launcher protection remain. It does not automatically restart the game.

Only the outer automatic launcher is rebuilt. The complete embedded manual payload and frame-generation module are byte-for-byte identical to the preceding hook update: firmware 9.60 profile, one-frame queue, 60% resolution default, visual controls, LSFG default, shaders, memory patches and one data folder are retained.

Close the game, load `BasePS5-FrameGen.elf` to replace the previous custom automatic launcher, then launch the game. Keep `Lossless.dll` and your settings in `/data/ps5-lsfg/`. No manual guard deletion is required. This version no longer provides the old automatic one-launch crash fallback.

Host tests cover stale and undeletable markers, repeated sessions, loader-send retries, an already armed payload and waiting for a running game to close. Console testing is pending. GitHub has not been changed.
