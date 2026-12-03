# Hook reliability update

- Ported upstream #73 runtime fallback/PSSR hook selection and startup counting.
- Ported hook rollback, with confirmed process-stop and original-pointer preflight checks.
- Also restore the failed slot after partial writes; report incomplete rollback and abort module loading.
- Retain the previous visual controls, 60% resolution default, Stock LOD default, one-frame queue near 60 Hz, SDR LSFG default, explicit firmware 9.60 profile, automatic base memory reduction and `/data/ps5-lsfg/` paths.
- No custom XML loader, new HUD defaults or experimental PSSR-enabling code imported.
- New host fault-injection tests cover pointer installation, rollback, timeout restoration and module upscaler validation. Console validation is pending; no FPS gain is claimed.

Load `BasePS5-FrameGen.elf` with the game closed, then launch the game. Keep `Lossless.dll` and existing settings in `/data/ps5-lsfg/`. The matching custom automatic launcher can replace its previous instance with the game closed. Use only one launcher. Keep LSFG for the reduced-resolution preset pending MVFG scale verification.

Credits: Swordpdf/ps5-mvfg, holdmysocks (#73), and the upstream contributors already credited in the README. GPL-3.0-or-later and third-party notices are preserved.
