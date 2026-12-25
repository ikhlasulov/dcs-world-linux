<p align="center">
  <img src="assets/logo.png" alt="DCS World" width="160"/>
</p>

<h1 align="center">DCS World 1.2.3 on Linux</h1>

<p align="center">
  A reproducible Wine 9.21 + DXVK environment for<br>
  <strong>DCS World 1.2.3</strong> (Eagle Dynamics, 2013).
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-GPLv3-blue.svg" alt="License: GPL v3"/></a>
  <a href="https://www.winehq.org/"><img src="https://img.shields.io/badge/Wine-9.21-8B1A1A?logo=wine" alt="Wine 9.21"/></a>
  <a href="https://github.com/doitsujin/dxvk"><img src="https://img.shields.io/badge/DXVK-2.7.1-1f425f" alt="DXVK 2.7.1"/></a>
  <a href="https://www.linux.org/"><img src="https://img.shields.io/badge/Platform-Linux-FCC624?logo=linux&amp;logoColor=black" alt="Linux"/></a>
</p>

<p align="center">
  <a href="README.md">English</a> · <a href="README.ru.md">Русский</a>
</p>

## Overview

This project is a **Linux compatibility layer**, not a game installer. It
takes an already prepared DCS World 1.2.3 directory and creates a
self-contained Wine environment around it: a private Wine build, DXVK, the
native Windows components the game actually imports, the Russian locale and
a desktop entry.

The game itself is not included. You need a directory that already contains
the installed DCS World 1.2.3 files, including the protection layer that
matches your copy. Preparing that directory is a one-time manual step.

This project covers **DCS World 1.2.3** only. The standalone DCS: Black
Shark 1.0.2 and Lock On: Горячие скалы 1.1 have separate repositories.

## Game files

A prepared directory looks like this:

```text
DCS World/
├── bin/
│   ├── DCS.exe               # simulator (x86-64)
│   ├── Launcher.exe          # main menu and mission launcher
│   ├── dcs_protect.dll       # protection layer
│   ├── dcs_protect.exe
│   └── ...
├── Bazar/
├── Config/
│   └── graphics.cfg          # default graphics template
├── Mods/
│   └── aircrafts/Su-25T/
├── autoupdate.cfg
└── ...
```

The tested configuration is the Russian 1.2.3.10201 release with the free
Su-25T module. Only this layout is validated.

## Requirements

- Linux x86_64 with a Vulkan-capable GPU driver (RADV, NVIDIA or Intel).
- `curl`, `tar`, `python3` and `cabextract`.
- About 11 GB of free space (game, Wine, prefix).
- The `ru_RU.UTF-8` locale for Russian text. The launcher warns and falls
  back if it is missing.

```bash
# Fedora / AlmaLinux
sudo dnf install -y curl tar python3 cabextract glibc-langpack-ru

# Debian / Ubuntu
sudo apt install -y curl tar python3 cabextract locales

# Arch
sudo pacman -S --needed curl tar python cabextract
```

Tested on AlmaLinux 10 with KDE Plasma on Wayland and an AMD RADV GPU.

## Installation

```bash
git clone https://github.com/ikhlasulov/dcs-world-linux.git
cd dcs-world-linux
./install.sh --game /path/to/prepared/DCS-World
```

If `--game` is omitted, the installer asks for the path. The default
installation directory is `~/Games/DCSWorld`.

```bash
# Validate the game directory and print the plan without changing anything
./install.sh --game /path/to/DCS-World --dry-run

# Choose another installation directory
./install.sh --game /path/to/DCS-World --dest ~/Games/DCSWorld

# Replace an already copied game directory
./install.sh --game /path/to/DCS-World --force

# Do not create the desktop entry
./install.sh --game /path/to/DCS-World --no-shortcut
```

The installer checks that the directory contains `bin/DCS.exe`,
`bin/Launcher.exe`, `Bazar/`, `Config/graphics.cfg` and
`Mods/aircrafts/Su-25T`, and reports whether `bin/dcs_protect.dll` is
present.

### What the installer does

1. Downloads a pinned Wine 9.21 staging build (Kron4ek, wow64) and DXVK
   2.7.1, verifying their SHA-256 checksums.
2. Creates a Windows 7 Wine prefix and installs DXVK into it.
3. Copies the prepared game directory into the prefix.
4. Installs the Visual C++ 2010 runtime, `d3dx9_43` and `d3dcompiler_43`
   through a pinned winetricks release.
5. Registers the native runtime and DirectX 9 DLLs, and DXVK for Direct3D 9.
6. Sets the Russian locale and code page 1251.
7. Creates the desktop entry and the `~/.local/bin/dcs-world` command.

It does not edit `Config/graphics.cfg` or the game's `Saved Games\DCS`
configuration.

```text
~/Games/DCSWorld/
├── lib/wine/          Wine 9.21 staging (Kron4ek, wow64)
├── lib/dxvk/          DXVK 2.7.1
├── prefix/            Wine prefix (Windows 7)
│   └── drive_c/Games/DCS World/   the game
├── run.sh             launcher
└── icon.png
```

## Running

Launch **DCS World** from the application menu, run
`~/.local/bin/dcs-world`, or use the launcher directly:

```bash
~/Games/DCSWorld/run.sh
```

`Launcher.exe` opens the main menu; when you load a mission it starts
`DCS.exe`. The launch command returns immediately — that is normal.

### Configuration

| Variable | Default | Meaning |
|---|---|---|
| `DCSW_D3D9` | `dxvk` | `wined3d` uses Wine's Direct3D 9 implementation |
| `DCSW_FPS` | `2 × refresh rate` | DXVK frame limit; `0` disables it |
| `DCSW_VSYNC` | automatic | `1` or `0` sets the DXVK present interval |
| `DCSW_EXE` | `bin/Launcher.exe` | game executable relative to the game directory |
| `DCSW_LOCALE` | `ru_RU.UTF-8` | launcher locale |

Example:

```bash
DCSW_FPS=60 ~/Games/DCSWorld/run.sh
```

Display resolution, fullscreen mode and graphics quality are set in the
game's own Options menu. DCS World 1.2.3 stores them in
`Saved Games\DCS\Config\options.lua` inside the prefix:

```text
~/Games/DCSWorld/prefix/drive_c/users/<user>/Saved Games/DCS/
```

## What this project fixes

| Problem | Solution |
|---|---|
| `d3d9.dll` missing or slow | DXVK 2.7.1 for Direct3D 9 |
| `d3dx9_43.dll` / `d3dcompiler_43.dll` missing | native Microsoft DLLs through winetricks |
| `msvcr100.dll` / `msvcp100.dll` missing | Visual C++ 2010 runtime through winetricks |
| No sound, `Can't init XAudio2` | Wine's built-in XAudio2 and FAudio |
| `??` instead of Russian text | Russian locale and code page 1251 |
| Hundreds of menu frames per second | DXVK frame limit at twice the refresh rate |

A detailed symptom → cause → fix report is in
[docs/TECHNICAL.md](docs/TECHNICAL.md).

## Troubleshooting

- **The game does not start or asks for activation.** The tested copy
  includes `bin/dcs_protect.dll`. The installer does not activate the game
  or add license files; use an installation that already runs on Windows.
- **`d3dx9_43.dll` or `d3dcompiler_43.dll` cannot be loaded.** Rerun
  `./install.sh --game PATH` or install them manually:
  `WINEPREFIX=~/Games/DCSWorld/prefix ~/Games/DCSWorld/lib/winetricks -q d3dx9_43 d3dcompiler_43`.
- **`msvcr100.dll` or `msvcp100.dll` is missing.** Install the runtime with
  `WINEPREFIX=~/Games/DCSWorld/prefix ~/Games/DCSWorld/lib/winetricks -q vcrun2010`.
- **No sound.** Check that PulseAudio or PipeWire is running; the game uses
  Wine's XAudio2 → FAudio path.
- **Russian text is garbled.** Install the `ru_RU.UTF-8` locale or set
  `DCSW_LOCALE`.
- **The screen mode is wrong.** Change it in the in-game Options menu; do
  not edit `options.lua` while the game is running.

If the game does not start, run the launcher from a terminal and include the
output in a bug report. The game's own log is in
`~/Games/DCSWorld/prefix/drive_c/users/<user>/Saved Games/DCS/Logs/dcs.log`.

## Uninstallation

```bash
./uninstall.sh                          # remove the desktop entry and command
./uninstall.sh --purge                  # also delete ~/Games/DCSWorld
./uninstall.sh --dest ~/Games/DCSWorld --purge --yes
```

## Project structure

```text
install.sh                 Wine environment installer
run.sh                     game launcher
uninstall.sh               shortcut and installation removal
scripts/make_shortcut.sh   desktop entry and ~/.local/bin wrapper
docs/TECHNICAL.md          verified-run notes and Linux fixes
assets/logo.png            project logo
tests/                     validation and launcher tests
```

## Credits

- **Wine 9.21** — [Kron4ek/Wine-Builds](https://github.com/Kron4ek/Wine-Builds);
- **DXVK** — [doitsujin/dxvk](https://github.com/doitsujin/dxvk);
- **winetricks** — [Winetricks](https://github.com/Winetricks/winetricks);
- **DCS World** — Eagle Dynamics.

The installer downloads Wine, DXVK and winetricks from their official
releases. Microsoft redistributable components are installed into the local
Wine prefix by winetricks.

## License

Copyright (C) 2026 Ikhlasulov.

The scripts and documentation are free software under the **GNU General
Public License, version 3 or later**. See [LICENSE](LICENSE) for the full
text.

## Author

**Ikhlasulov** — [github.com/ikhlasulov](https://github.com/ikhlasulov)
