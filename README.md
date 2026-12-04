# shadPS4 build for FIFA 14 on Windows 10

A modified build of the [shadPS4](https://github.com/shadps4-emu/shadPS4) PS4 emulator that lets **FIFA 14 (CUSA00128)** start and run on **Windows 10**.

This repository contains the patch, the source reference and notes. It does **not** contain any game files, firmware or keys. You need your own legally obtained copy of the game.

## The problem

On Windows 10 (and Windows 11 22H2 and older), shadPS4 limits the user address space of the emulated console to 1 TiB. The reason is that these Windows versions can hang the whole machine if the emulator reserves more.

FIFA 14 reserves a very large virtual memory range (about 7 TiB). With the 1 TiB limit it crashes at startup. The shadPS4 developers know about this: FIFA 14 appears in the list of games affected by the memory limit on older Windows, and they have said these games will not improve on Windows 10 because the limit exists on purpose. See [shadPS4 PR #3697](https://github.com/shadps4-emu/shadPS4/pull/3697).

## The fix

The patch changes one place in `src/core/address_space.cpp`:

- On old Windows builds, for games built with an SDK older than firmware 3.00 (like FIFA 14), the user address space limit is **8 TiB** instead of 1 TiB.
- Games built for firmware 3.00 or newer keep the original 1 TiB limit. Nothing changes for them.
- The limit can be changed with the environment variable `SHADPS4_USER_MAX_TIB` (value in TiB, accepted range 1 to 84).
- Extra log lines (`AddressSpace: ...`) show how long each step of the memory setup takes. They do not change behavior.

The full patch is in [`address_space.patch`](address_space.patch).

## Prior work

I am not sure whether someone else has already made or published a similar Windows 10 workaround for FIFA 14 before this one. I did not find one, but I could not verify it. If you know of earlier work, please open an issue so I can add credit.

## Source reference

| Item | Value |
| --- | --- |
| Base | [danilenko22/shadPS4](https://github.com/danilenko22/shadPS4), branch `fifa14-fix` |
| Base commit | `d376ac267507280224c79c915865b3e996cbbb83` |
| Upstream | [shadps4-emu/shadPS4](https://github.com/shadps4-emu/shadPS4) |
| Patch | `address_space.patch` (applies on top of the base commit) |
| Toolchain | clang-cl 19.1.1 and lld-link, cross-compiled on Linux with the Windows SDK and CRT |
| License | GPL-2.0-or-later, same as shadPS4 |

To build it yourself: clone the fork, check out the base commit, apply the patch with `git apply address_space.patch`, then follow the normal [shadPS4 build instructions](https://github.com/shadps4-emu/shadPS4/blob/main/documents/Building.md).

## Usage

1. Download the zip from the Releases page and extract it.
2. Install the game with your own dump, the same way as for normal shadPS4.
3. Run `shadPS4.exe` and start FIFA 14 from it.

The 8 TiB default is enough for FIFA 14. To try another limit, run from PowerShell in the emulator folder:

```powershell
$env:SHADPS4_USER_MAX_TIB=12; .\shadPS4.exe -g <path to the game>
```

Do not use the official shadPS4 build or the original fork build on Windows 10 for this game. They keep the 1 TiB limit and crash the same way.

## Known issues

- Small black speckles or seams can show up on faces and in close-ups. This is most likely an emulator limitation. No fix is known. Turning off RCAS did not help, and turning off readback breaks the pitch.
- This build was tested on one PC only (Windows 10 build 19045, GTX 1660 Super). Other hardware may behave differently.
- Raising the limit above the default is untested beyond what is described here.

## Credits

- The [shadPS4 developers](https://github.com/shadps4-emu/shadPS4) for the emulator.
- [danilenko22](https://github.com/danilenko22) for the FIFA 14 fix fork this build is based on.
- Reddit user [u/Ok-Celebration-2767](https://www.reddit.com/r/shadps4/comments/1x57le8/fifa_14_ps4_now_full_playable_on_pc_with_shadps4/) for the post that pointed to the fix.

## Disclaimer

This project is not affiliated with shadPS4, Sony or EA. No copyrighted game content is included or distributed.
