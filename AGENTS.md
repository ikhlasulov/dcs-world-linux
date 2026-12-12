# Project guide for AI agents

This file documents the project invariants for future coding agents.

## What the project is

A Linux/Wine compatibility layer for DCS World 1.2.3 (Eagle Dynamics,
2013). The repository contains scripts and documentation only. It does not
contain the game, its protection files, Wine, DXVK or Microsoft
redistributables.

## Invariants

- `install.sh --game PATH` accepts a prepared game directory. It must not
  unpack archives, run the game setup, apply patches or copy protection
  files.
- The game directory must contain `bin/DCS.exe`, `bin/Launcher.exe`,
  `Bazar/`, `Config/graphics.cfg` and `Mods/aircrafts/Su-25T`. Validate the
  directory before changing anything.
- `--dry-run` must not create directories, download files or modify the
  prefix.
- Never run `sudo` unless the user passed `--install-deps`.
- Keep Wine, DXVK and winetricks versions and SHA-256 checks pinned in
  `install.sh`.
- DCS World 1.2.3 stores its settings in
  `Saved Games\DCS\Config\options.lua`. Neither `install.sh` nor `run.sh`
  may create or edit that file, `Config/graphics.cfg` or any view script.
  Resolution, fullscreen mode and aspect ratio belong to the in-game
  Options menu.
- The game is x86-64 only; `bin/` has no 32-bit executables and no
  `bin64/`. Keep the prefix 64-bit capable.
- Do not reuse the Lock On or DCS: Black Shark patches. In particular,
  `d3dxof` is not imported here, the input layer is different and there is
  no external widescreen patch.
- Do not add game files, protection files or links to game downloads.
- Keep `README.md` and `README.ru.md` in sync.
- Documentation style: concise, factual, no marketing language.

## Checks

```bash
shellcheck install.sh run.sh uninstall.sh scripts/*.sh
bash -n install.sh run.sh uninstall.sh scripts/*.sh
python3 -m py_compile tests/*.py
python3 -m unittest discover -s tests -v
./install.sh --help
```

A dry run against a real prepared game directory:

```bash
./install.sh --game /path/to/DCS-World --dry-run
```

## Layout

- `install.sh` — Wine environment installer.
- `run.sh` — launcher and runtime configuration.
- `uninstall.sh` — desktop entry and installation removal.
- `scripts/make_shortcut.sh` — desktop entry and `~/.local/bin` wrapper.
- `docs/` — verified-run notes and technical details.
- `tests/` — validation and launcher tests; no game files required.

## Commits

Use conventional commit subjects, for example:

```text
feat(installer): set up Wine and DXVK for DCS World 1.2.3
docs: record the verified run
test: cover installer validation
```
