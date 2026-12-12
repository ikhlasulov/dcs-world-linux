#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
#
# Launch DCS World 1.2.3 through the private Wine build.
# The game directory must already be prepared by install.sh.
set -e

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
GAME="$HERE/prefix/drive_c/Games/DCS World"

usage() {
    cat <<EOF
Usage: run.sh [--help]

Environment:
  DCSW_D3D9=wined3d       use Wine's wined3d instead of DXVK for Direct3D 9
  DCSW_FPS=N              DXVK frame limit (0 = unlimited, default: 2x refresh rate)
  DCSW_VSYNC=0|1          DXVK present interval (default: automatic)
  DCSW_EXE=PATH           game executable relative to the game directory
  DCSW_LOCALE=...         override the locale (default: ru_RU.UTF-8)

The display resolution, fullscreen mode and graphics quality are set in
the game's own Options menu.  The launcher does not rewrite the files in
Saved Games\\DCS or Config/graphics.cfg.
EOF
}

case "${1:-}" in
    -h|--help) usage; exit 0 ;;
    "") ;;
    *) echo "Unknown argument: $1 (see --help)" >&2; exit 2 ;;
esac

find_game_file() {
    local pattern="$1"
    find "$GAME" -maxdepth 6 -ipath "$pattern" -print -quit 2>/dev/null || true
}

LAUNCHER="$(find_game_file '*/bin/launcher.exe')"
SIMULATOR="$(find_game_file '*/bin/dcs.exe')"
[[ -n "$SIMULATOR" ]] || {
    echo "DCS World is not installed in $GAME" >&2
    echo "Run install.sh --game PATH first." >&2
    exit 1
}

if [[ -n "${DCSW_EXE:-}" ]]; then
    EXE_REL="$DCSW_EXE"
else
    EXE_REL="bin/Launcher.exe"
    [[ -n "$LAUNCHER" ]] || EXE_REL="bin/DCS.exe"
fi
[[ -f "$GAME/$EXE_REL" ]] || {
    echo "Game executable not found: $GAME/$EXE_REL" >&2
    exit 1
}

export WINEPREFIX="$HERE/prefix"

# The game is Russian and stores its data as code page 1251.  Keep the
# Russian locale when it is available; fall back to C.UTF-8 otherwise.
if [[ -n "${DCSW_LOCALE:-}" ]]; then
    export LANG="$DCSW_LOCALE" LC_ALL="$DCSW_LOCALE"
elif command -v locale >/dev/null 2>&1 && locale -a 2>/dev/null | grep -qiE '^ru_RU\.utf-?8$'; then
    export LANG=ru_RU.UTF-8 LC_ALL=ru_RU.UTF-8
else
    export LANG="${LANG:-C.UTF-8}" LC_ALL="${LC_ALL:-C.UTF-8}"
    echo "warning: ru_RU.UTF-8 locale is not available; using $LC_ALL" >&2
    echo "         install the Russian locale if the in-game text is garbled." >&2
fi

detect_refresh() {
    if command -v kscreen-doctor >/dev/null 2>&1 && command -v python3 >/dev/null 2>&1; then
        local hz
        hz=$(kscreen-doctor -j 2>/dev/null | python3 -c '
import json, sys
try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(1)
for out in data.get("outputs", []):
    if not (out.get("enabled") and out.get("connected")):
        continue
    cur = str(out.get("currentModeId"))
    for mode in out.get("modes", []):
        if str(mode.get("id")) == cur:
            rate = mode.get("refreshRate")
            if rate:
                print(round(float(rate)))
                sys.exit(0)
sys.exit(1)
' 2>/dev/null || true)
        if [[ "$hz" =~ ^[0-9]+$ ]] && [ "$hz" -gt 0 ]; then
            echo "$hz"
            return
        fi
    fi
    echo "60"
}

# Limit the frame rate to twice the monitor refresh rate by default.  The
# 1.2.3 menus render as fast as possible and keep the GPU busy without it.
# This is a Linux-side setting; it does not change game files.
REFRESH="$(detect_refresh)"
FPS="${DCSW_FPS:-$((REFRESH * 2))}"
[[ "$FPS" =~ ^[0-9]+$ ]] || FPS=0

if [ -n "${DCSW_VSYNC:-}" ]; then
    VSYNC="$DCSW_VSYNC"
elif [ "$FPS" = "0" ] || { [[ "$FPS" =~ ^[0-9]+$ ]] && [ "$FPS" -gt "$REFRESH" ]; }; then
    VSYNC=0
else
    VSYNC=1
fi
if [ "$VSYNC" = "0" ]; then
    export vblank_mode=0
fi

DXVK_OPTS="d3d9.maxFrameRate = $([ "$FPS" = "0" ] && echo 0 || echo "$FPS")"
if [ "$VSYNC" = "0" ]; then
    DXVK_OPTS="d3d9.presentInterval = 0; $DXVK_OPTS"
else
    DXVK_OPTS="d3d9.presentInterval = 1; $DXVK_OPTS"
fi
export DXVK_CONFIG="$DXVK_OPTS${DXVK_CONFIG:+; $DXVK_CONFIG}"

# DXRenderer.dll and Effects.dll import d3dx9_43; the renderer compiles
# shaders through d3dcompiler_43.  The installer puts Microsoft's DLLs in
# the prefix, so the native override always resolves.
if [ "${DCSW_D3D9:-dxvk}" = "wined3d" ]; then
    DLL_OVERRIDES="d3d9=b;dxgi=b;d3d11=b"
else
    DLL_OVERRIDES="d3d9=n;dxgi=n;d3d11=n"
fi
DLL_OVERRIDES="$DLL_OVERRIDES;d3dx9_43=n;d3dcompiler_43=n"
export WINEDLLOVERRIDES="$DLL_OVERRIDES${WINEDLLOVERRIDES:+;$WINEDLLOVERRIDES}"

cd "$GAME"
EXE_WIN="C:\\Games\\DCS World\\${EXE_REL//\//\\}"
exec "$HERE/lib/wine/bin/wine" "$EXE_WIN" "$@"
