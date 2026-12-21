# shadPS4 build for FIFA 14 on Windows 10

A modified build of the [shadPS4](https://github.com/shadps4-emu/shadPS4) PS4 emulator that lets **FIFA 14 (CUSA00128)** start and run on **Windows 10**, with the night-match graphics fix and a Career Mode re-entry crash fix.

This repository contains the patches, patch code, source references and notes. It does **not** contain any game files, firmware or keys. You need your own legally obtained copy of the game.

## Latest update — v1.1 (2026-12-20)

This release updates the previous build (v1.0, based on danilenko22's `fifa14-fix` fork) to the newer **sleevel** FIFA 14 build (`v0.19.0-0-gc7e065d1-dirty`), with this repo's Windows 10 fix and an additional Career Mode crash fix applied on top.

### What was fixed compared to the old build

- **Black lines in night matches are fixed.** The old build showed black lines/seams across the pitch in night matches, which ruined the look of the game. The sleevel build fixes this; night matches now render cleanly.
- **Career Mode re-entry crash is fixed.** In the old build (and in the unmodified sleevel build), entering Career Mode, exiting it, and entering it again crashed the whole game. Cause: `sceKernelStopUnloadModule` is a stub in shadPS4, so `FootballCompEngzf.prx` was never actually stopped, and re-entering returned the stale module handle without re-running its init. The fix fresh-loads `FootballCompEngzf.prx` on re-entry instead of reusing the stopped module.
- **Windows 10 support is kept.** The sleevel build on its own keeps the 1 TiB user-address-space limit on Windows 10, so FIFA 14 would crash at startup. This repo's fix (8 TiB default for pre-FW3.00 SDK games, tunable via `SHADPS4_USER_MAX_TIB`, range 1–84) is applied to the new build, so it boots on Windows 10 exactly like v1.0 did.
- **Cutscene performance note:** if cutscenes run at low FPS, check that `resolution_scale` is `1.0` — this build actually honors that setting (the old build ignored it), so a leftover `1.5` renders at 2880×1620 and slows cutscenes down.

### How this build was made

The sleevel build is distributed as a compiled exe without source, so the two fixes above are applied as a binary patch by [`patch-code/make_sleevel_patch.py`](patch-code/make_sleevel_patch.py):

1. The Windows 10 user-address-space cap from this repo.
2. The Career Mode re-entry fix described above.

The `shadPS4.exe` in the v1.1 release zip is the already-patched build:

- Patched exe SHA256: `307fd792071cd64b28b6f8a32427882e80f75abbe73399766d087489c0841627`
- Original sleevel exe SHA256: `06a17530e6238e74c97ac23a7c23a098d047a576f6bb93ddf2b7f26d983997d7`

To reproduce it, put the original sleevel exe next to the script as `shadps4-full.exe` and run `python make_sleevel_patch.py` (needs the `keystone-engine` pip package).

The equivalent source-level changes are also included for reference:

- [`patch-code/address_space.patch`](patch-code/address_space.patch) — the Windows 10 address-space fix (same as [`address_space.patch`](address_space.patch) in the repo root).
- [`patch-code/fifa14-career-reentry-module-restart.patch`](patch-code/fifa14-career-reentry-module-restart.patch) — source-level version of the module stop/restart fix.

### Recommended per-game settings

The exact per-game config this build was tested with is included in this repo as [`config/CUSA00128.json`](config/CUSA00128.json). Install it as described in [Step 3](#step-3--install-the-fifa-14-config-file) below. The important values in it are:

- `resolution_scale=1.0`
- `pipeline_cache_enabled=true`
- `readbacks_mode=1` with `readback_linear_images_enabled=true` (turning readbacks off breaks the graphics on this build)
- `inline_fetch_shader=false`
- FSR and RCAS off, `present_mode=Immediate`

Note: this exe is a third-party build and is not digitally signed.

## The Windows 10 problem

On Windows 10 (and Windows 11 22H2 and older), shadPS4 limits the user address space of the emulated console to 1 TiB. The reason is that these Windows versions can hang the whole machine if the emulator reserves more.

FIFA 14 reserves a very large virtual memory range (about 7 TiB). With the 1 TiB limit it crashes at startup. The shadPS4 developers know about this: FIFA 14 appears in the list of games affected by the memory limit on older Windows, and they have said these games will not improve on Windows 10 because the limit exists on purpose. See [shadPS4 PR #3697](https://github.com/shadps4-emu/shadPS4/pull/3697).

## The Windows 10 fix

The patch changes one place in `src/core/address_space.cpp`:

- On old Windows builds, for games built with an SDK older than firmware 3.00 (like FIFA 14), the user address space limit is **8 TiB** instead of 1 TiB.
- Games built for firmware 3.00 or newer keep the original 1 TiB limit. Nothing changes for them.
- The limit can be changed with the environment variable `SHADPS4_USER_MAX_TIB` (value in TiB, accepted range 1 to 84).
- Extra log lines (`AddressSpace: ...`) show how long each step of the memory setup takes. They do not change behavior.

The full patch is in [`address_space.patch`](address_space.patch).

## How to use this build (step by step)

You need three things: the **shadPS4 QtLauncher**, this build's **`shadPS4.exe`**, and your own legally obtained **FIFA 14 (CUSA00128)** dump. This repo does not include the game.

### Step 1 — Install the QtLauncher

1. Download the Windows QtLauncher (`shadPS4QtLauncher-win64-qt-...zip`) from the official [shadPS4 downloads](https://shadps4.net/) and extract it to a folder you own, for example `E:\shadPS4QtLauncher`. Do not put it in `Program Files`.
2. Run `shadPS4QtLauncher.exe` once so it creates its data folder, then close it. Its data (settings, saves, logs) lives in `%AppData%\shadPS4` — that is `C:\Users\<your username>\AppData\Roaming\shadPS4`.

### Step 2 — Put this build into the emulator

The release zip from this repo contains only the emulator core, `shadPS4.exe` — it is not a full emulator package, so it goes inside/ next to the QtLauncher:

1. Download `shadPS4-fifa14-win10-v1.1.zip` from the [Releases](https://github.com/mohamadmossaalyan/shadps4-fifa14-win10/releases) page and extract it.
2. Inside your QtLauncher folder, create a subfolder for this build, for example `shadPS4-fifa14-win10`, and copy the extracted `shadPS4.exe` into it. Your layout should look like:

   ```text
   E:\shadPS4QtLauncher\
       shadPS4QtLauncher.exe
       shadPS4-fifa14-win10\
           shadPS4.exe        <- this build
   ```

   If you already have a `shadPS4.exe` from a previous build in that subfolder, rename the old one first (for example to `shadPS4.exe.bak`) so you can go back, then copy the new one in with the exact name `shadPS4.exe`.
3. Open `shadPS4QtLauncher.exe`, open the **Version Manager**, and point it at / select the `shadPS4.exe` from the subfolder you just created, so the launcher starts FIFA 14 with this build and not with a downloaded official build. Make sure this version is the selected/active one before launching the game.
4. Add your FIFA 14 folder in the launcher the normal shadPS4 way (Settings → Paths → Game Folders, pointing at the folder that contains the `CUSA00128` game folder), so FIFA 14 appears in the game list.

Do not use the official shadPS4 build or the original fork build on Windows 10 for this game. They keep the 1 TiB limit and crash the same way.

### Step 3 — Install the FIFA 14 config file

This repo includes the exact per-game settings file this build was tested with: [`config/CUSA00128.json`](config/CUSA00128.json). To use the same settings:

1. Close the game and the QtLauncher completely (the emulator can overwrite the config when it exits).
2. Download `CUSA00128.json` from the `config` folder of this repo (open the file on GitHub and use the download button, or clone/download the repo zip).
3. Press `Win + R`, type `%AppData%\shadPS4\custom_configs` and press Enter. This opens `C:\Users\<your username>\AppData\Roaming\shadPS4\custom_configs`. If the `custom_configs` folder does not exist, create it inside `%AppData%\shadPS4`.
4. If a `CUSA00128.json` already exists there, rename it to `CUSA00128.json.bak` first so you can restore your old settings.
5. Copy the downloaded `CUSA00128.json` into that folder. The file name must stay exactly `CUSA00128.json` — that is how shadPS4 knows these settings belong to FIFA 14.
6. Open the QtLauncher and start FIFA 14. The settings are picked up automatically; you do not need to select anything in the launcher.

Notes about this config:

- `resolution_scale` is `1.0` (native 1920×1080). This build honors that setting, so raising it to `1.5` renders at 2880×1620 and makes cutscenes slow.
- `readbacks_mode=1` and `readback_linear_images_enabled=true` must stay on. Turning readbacks off breaks the graphics on this build (black scenes / floating blocks).
- `pipeline_cache_enabled=true`, FSR/RCAS off, `inline_fetch_shader=false`, `present_mode=Immediate`.
- The window size in the file is 1280×720 windowed; change it in the launcher settings if you want fullscreen or another size. Changing settings in the launcher afterwards will rewrite this file, which is fine.

### Step 4 — Play

1. Open `shadPS4QtLauncher.exe`.
2. Make sure the version from Step 2 is the selected one.
3. Double-click FIFA 14 in the game list.

The 8 TiB address-space default is enough for FIFA 14. To try another limit, run the core directly from PowerShell in the build folder:

```powershell
$env:SHADPS4_USER_MAX_TIB=12; .\shadPS4.exe -g <path to the game>
```

## Source reference (v1.0 build)

| Item | Value |
| --- | --- |
| Base | [danilenko22/shadPS4](https://github.com/danilenko22/shadPS4), branch `fifa14-fix` |
| Base commit | `d376ac267507280224c79c915865b3e996cbbb83` |
| Upstream | [shadps4-emu/shadPS4](https://github.com/shadps4-emu/shadPS4) |
| Patch | `address_space.patch` (applies on top of the base commit) |
| Toolchain | clang-cl 19.1.1 and lld-link, cross-compiled on Linux with the Windows SDK and CRT |
| License | GPL-2.0-or-later, same as shadPS4 |

To build v1.0 yourself: clone the fork, check out the base commit, apply the patch with `git apply address_space.patch`, then follow the normal [shadPS4 build instructions](https://github.com/shadps4-emu/shadPS4/blob/main/documents/Building.md).

## Known issues

- Cutscenes (lineups, stadium shots) can run below 60 FPS even though gameplay is fast. This appears to be readback synchronization in the emulator; readbacks must stay on or the graphics break. `resolution_scale=1.0` gives the best result found so far.
- This build was tested on one PC only (Windows 10 build 19045, GTX 1660 Super). Other hardware may behave differently.
- Raising the address-space limit above the default is untested beyond what is described here.

## Credits

- **sleevel** — author of the newer FIFA 14 shadPS4 build (`v0.19.0-0-gc7e065d1-dirty`) that v1.1 is based on, including the night-match graphics fix. All credit for that build goes to sleevel.
- The [shadPS4 developers](https://github.com/shadps4-emu/shadPS4) for the emulator.
- [danilenko22](https://github.com/danilenko22) for the FIFA 14 fix fork the v1.0 build was based on.
- Reddit user [u/Ok-Celebration-2767](https://www.reddit.com/r/shadps4/comments/1x57le8/fifa_14_ps4_now_full_playable_on_pc_with_shadps4/) for the post that pointed to the Windows 10 fix.

## Disclaimer

This project is not affiliated with shadPS4, Sony or EA. No copyrighted game content is included or distributed.
