# Contributing

Thank you for helping improve the project.

## Scope

This repository is a Linux/Wine compatibility layer, not a game installer.
Keep the boundary intact: `install.sh` accepts a prepared game directory and
must not unpack archives, run the game setup, apply patches or copy
protection files.

Do not add game binaries, protection files, Wine builds, DXVK archives or
links to game downloads to the repository.

## Before you start

- Read [README.md](README.md) for the supported game layout.
- Read [docs/TECHNICAL.md](docs/TECHNICAL.md) before changing a Wine fix.
- Keep the English and Russian READMEs in sync.

## Checks

```bash
shellcheck install.sh run.sh uninstall.sh scripts/*.sh
bash -n install.sh run.sh uninstall.sh scripts/*.sh
python3 -m py_compile tests/*.py
python3 -m unittest discover -s tests -v
./install.sh --help
```

## Commits

Use conventional commit subjects:

```text
feat(installer): ...
fix(launcher): ...
docs: ...
test: ...
```
