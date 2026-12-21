# Changelog

## v1.1 — 2026-12-20

Update over v1.0. The base build changed from danilenko22's `fifa14-fix` fork
(commit `d376ac2`) to the newer **sleevel** FIFA 14 build
(`v0.19.0-0-gc7e065d1-dirty`), with this repo's fixes applied on top.
Credit for the sleevel build, including the night-match graphics fix, goes to
**sleevel**.

### Fixed compared to v1.0

- **Night-match black lines fixed.** v1.0 showed black lines/seams across the
  pitch in night matches. The sleevel build renders night matches cleanly.
- **Career Mode re-entry crash fixed.** Entering Career Mode, exiting, and
  entering again crashed the whole game, because `sceKernelStopUnloadModule`
  is a stub and `FootballCompEngzf.prx` was reused without re-running its
  init. The build now fresh-loads that module on re-entry.
- **Windows 10 support kept on the new base.** The sleevel build alone keeps
  the 1 TiB address-space limit on Windows 10 and FIFA 14 crashes at startup;
  this repo's 8 TiB fix (tunable via `SHADPS4_USER_MAX_TIB`, 1–84) is applied
  to it, same as v1.0.

### Changed / added

- Fixes are applied to the sleevel exe as a binary patch by
  `patch-code/make_sleevel_patch.py`, since that build has no published
  source. Patched exe SHA256:
  `307fd792071cd64b28b6f8a32427882e80f75abbe73399766d087489c0841627`.
  Original sleevel exe SHA256:
  `06a17530e6238e74c97ac23a7c23a098d047a576f6bb93ddf2b7f26d983997d7`.
- Added `patch-code/` with the binary-patch script and the source-level
  patches (`address_space.patch`,
  `fifa14-career-reentry-module-restart.patch`) for reference.
- Documented recommended per-game settings: `resolution_scale=1.0` (this
  build honors it; a leftover `1.5` slows cutscenes), 
  `pipeline_cache_enabled=true`, readbacks on
  (`readbacks_mode=1`, `readback_linear_images_enabled=true` — turning them
  off breaks graphics), `inline_fetch_shader=false`.

### Known issues

- Cutscenes can run below 60 FPS while gameplay is fast (readback
  synchronization; readbacks must stay on).
- Tested on one PC only (Windows 10 build 19045, GTX 1660 Super).
- The exe is a third-party build and is not digitally signed.

## v1.0

First release. Based on danilenko22's `fifa14-fix` fork of shadPS4
(commit `d376ac267507280224c79c915865b3e996cbbb83`) with the Windows 10
address-space fix: 8 TiB user-address-space limit for pre-FW3.00 SDK games
on old Windows builds, tunable via `SHADPS4_USER_MAX_TIB` (1–84), so FIFA 14
boots on Windows 10 instead of crashing at startup.
