# Technical notes: DCS World 1.2.3

This document records what was verified in the prepared game directory and
why the Linux setup looks the way it does. It deliberately does not reuse
the Lock On or DCS: Black Shark fixes: the games share an engine lineage but
have different executables, runtimes, protection and configuration models.

## Layout

The tested directory is the Russian DCS World 1.2.3.10201 release. The game
root contains:

```text
bin/DCS.exe             simulator (x86-64)
bin/Launcher.exe        main menu and mission launcher (x86-64)
bin/dcs_protect.dll     protection layer
bin/dcs_protect.exe     protection service
Bazar/                  terrain, models, textures, effects
Config/graphics.cfg     default graphics template
Mods/aircrafts/Su-25T/  the free aircraft shipped with 1.2.3
autoupdate.cfg          installed module list
```

`bin/` contains only 64-bit executables and DLLs; there is no `bin64/` in
1.2.3. `Launcher.exe` reads a mission and starts `DCS.exe` with
`--noreplay --trackfile`; the simulator writes its log to
`Saved Games\DCS\Logs\dcs.log`.

## Verified run

The prepared directory was started under the pinned Wine build on the
reference host (AlmaLinux 10, KDE Plasma on Wayland, AMD RADV):

- Wine `9.21 (Staging)`, 64-bit wow64 prefix, Windows 7, DXVK 2.7.1.
- `Launcher.exe` opened the main menu and created a Direct3D 9 device
  through DXVK (`D3D9DeviceEx::ResetSwapChain`, 8 compiler threads).
- A mission started through `DCS.exe` (`--noreplay --trackfile`); the
  terrain, cockpit and 3D scene rendered and the mission ran without a
  crash while the user played.
- The game reported `DCS/1.2.3.10201 (x86_64; Windows/6.1.7601)` and
  `XAudio2: Using device ... PulseAudio Output`, so sound went through
  Wine's XAudio2 implementation and FAudio.
- `dcs_protect.dll` and `dcs_protect.exe` loaded. The base game and the
  free Su-25T module started without an activation prompt.

The launch command returns as soon as `Launcher.exe` detaches; that is
normal. `Launcher.exe` stays alive at the menu and `DCS.exe` starts when a
mission is loaded.

## Protection

`DCS.exe` has no import table: the executable is wrapped by the protection
layer, and `dcs_protect.dll` describes itself as "Protection Technology,
Ltd." (StarForce). The tested copy is the installed 1.2.3 directory with
the protection files intact. Wine loads the user-mode part and the free
content runs; the driver-management strings in `dcs_protect.dll` do not
produce a driver prompt in this prefix.

The installer only checks that `bin/dcs_protect.dll` is present. It does
not copy, patch or activate anything, and it makes no claim about paid
modules that need a license.

## Imported Windows components

| Component | Used by | Source |
|---|---|---|
| `d3d9.dll` | `DXRenderer.dll` | DXVK 2.7.1 (native) |
| `d3dx9_43.dll` | `DXRenderer.dll`, `GraphicsXP.dll`, `Effects.dll` | Microsoft, winetricks `d3dx9_43` (native) |
| `d3dcompiler_43.dll` | shader compilation in the renderer | Microsoft, winetricks `d3dcompiler_43` (native) |
| `msvcr100.dll`, `msvcp100.dll` | all game DLLs | Microsoft, winetricks `vcrun2010` (native) |
| XAudio2 | `ed_sound.dll` at runtime | Wine built-in XAudio2 → FAudio |

`ed_sound.dll` does not import an XAudio2 DLL directly; it loads XAudio2 at
runtime and prints `Can't init XAudio2` when no implementation is available.
Wine's built-in `xaudio2_7` works and routes to the host PulseAudio device.

## Configuration model

DCS World 1.2.3 does not keep `options.lua` inside the installation. The
engine sets its write directory to `%USERPROFILE%\Saved Games\DCS` and
creates the tree on first start:

```text
Saved Games\DCS\
├── Config\options.lua     display, graphics and sound settings
├── Logs\dcs.log
├── Missions\
└── Tracks\
```

`Config/graphics.cfg` in the game directory is the default template; the
per-user values live in `Saved Games\DCS\Config\options.lua`. Because the
prefix is private, the directory is
`~/Games/DCSWorld/prefix/drive_c/users/<user>/Saved Games/DCS`.

The installer and the launcher never edit either file. Resolution,
fullscreen mode, aspect ratio and graphics quality are set in the game's
own Options menu, which writes `options.lua` on exit.

## Display settings

DCS World 1.2.3 handles widescreen aspect ratios in its own renderer and
options screen. The project does not ship or apply an aspect or field-of-view
patch for this game. The launcher only sets the DXVK frame limit and the
present interval, and passes them through `DXVK_CONFIG`.

## What was intentionally not reused

- **Native `d3dxof`.** That fix belongs to DCS: Black Shark 1.0.2, whose
  `Effects.dll` parses `.x` files through `d3dxof`. DCS World 1.2.3 imports
  `d3dx9_43` and reads its effects from Lua/CFG data, so `d3dxof` is not
  installed and not overridden.
- **The Options input patch.** DCS World uses a different input layer
  (`Scripts/Input`, `newinput`-style device enumeration) and did not hit the
  nil-key failure of Black Shark's `me_options.lua`.
- **The Lock On widescreen wrapper.** DCS World owns its aspect handling;
  rewriting `graphics.cfg` would be overwritten by the per-user
  `options.lua`.

## Open questions

- Paid modules and their activation are out of scope; only the free
  Su-25T content was started.
- Multiplayer, the mission editor and long missions were not part of the
  verified run.
- Fullscreen behaviour depends on the Wayland/XWayland compositor; the
  tested run used the resolution stored in the game's own options.
