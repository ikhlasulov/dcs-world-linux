# Third-party notices

This project would not work without the following components. None of them
are stored in this repository; Wine, DXVK and winetricks are downloaded
during installation.

## Wine

- Upstream: https://github.com/Kron4ek/Wine-Builds
- Version used by the installer: Wine 9.21 staging, wow64
- Licence: GNU Lesser General Public License 2.1 or later

Wine is a compatibility layer; it is not part of this project.

## DXVK

- Upstream: https://github.com/doitsujin/dxvk
- Version used by the installer: 2.7.1
- Licence: zlib

## winetricks

- Upstream: https://github.com/Winetricks/winetricks
- Version used by the installer: 20260125
- Licence: GNU Lesser General Public License 2.1 or later

winetricks installs native Microsoft runtime components (`vcrun2010`,
`d3dx9_43`, `d3dcompiler_43`) into the local Wine prefix.

## DCS World

- Publisher: Eagle Dynamics
- Tested release: 1.2.3.10201 (Russian, x86-64)

The game, its protection files and any paid modules are not distributed
here. The project provides only scripts and documentation for running an
existing installation on Linux.
