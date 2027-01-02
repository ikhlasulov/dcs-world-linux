# SPDX-License-Identifier: GPL-3.0-or-later
"""Tests for installer validation.

The tests do not need the actual game files: they create a temporary
directory with the same required layout.
"""
from __future__ import annotations

import hashlib
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTALL = ROOT / "install.sh"
RUN = ROOT / "run.sh"
SHORTCUT = ROOT / "scripts" / "make_shortcut.sh"

GRAPHICS_CFG = (
    b"DisplayMode\r\n"
    b"{\r\n"
    b"    resolution = {1280, 1024};\r\n"
    b"    bpp = 32;\r\n"
    b"    fullscreen = 0;\r\n"
    b"    aspect = 1.333333333;\r\n"
    b"}\r\n"
)


def make_game(root: Path) -> Path:
    game = root / "DCS World"
    (game / "bin").mkdir(parents=True)
    (game / "Bazar").mkdir(parents=True)
    (game / "Config").mkdir(parents=True)
    (game / "Mods" / "aircrafts" / "Su-25T").mkdir(parents=True)
    (game / "bin" / "DCS.exe").write_bytes(b"MZ")
    (game / "bin" / "Launcher.exe").write_bytes(b"MZ")
    (game / "bin" / "dcs_protect.dll").write_bytes(b"MZ")
    (game / "Config" / "graphics.cfg").write_bytes(GRAPHICS_CFG)
    (game / "Mods" / "aircrafts" / "Su-25T" / "entry.lua").write_text(
        "declare_plugin('Su-25T')", encoding="utf-8"
    )
    return game


def digest_tree(path: Path) -> dict[str, str]:
    result = {}
    for entry in sorted(path.rglob("*")):
        if entry.is_file():
            result[str(entry.relative_to(path))] = hashlib.sha256(
                entry.read_bytes()
            ).hexdigest()
    return result


class InstallValidationTest(unittest.TestCase):
    def run_install(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["bash", str(INSTALL), *args],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )

    def test_help(self) -> None:
        result = self.run_install("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("--game PATH", result.stdout)

    def test_dry_run_accepts_prepared_directory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            game = make_game(Path(tmp))
            dest = Path(tmp) / "dest"
            result = self.run_install(
                "--game", str(game), "--dest", str(dest), "--dry-run"
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("bin/DCS.exe", result.stdout)
            self.assertIn("Su-25T module", result.stdout)
            self.assertIn("protection       yes", result.stdout)
            self.assertIn("vcrun2010", result.stdout)
            self.assertIn("Validation passed", result.stdout)
            self.assertFalse(dest.exists())

    def test_dry_run_does_not_modify_game_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            game = make_game(Path(tmp))
            before = digest_tree(game)
            result = self.run_install(
                "--game", str(game), "--dest", str(Path(tmp) / "dest"),
                "--dry-run",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(before, digest_tree(game))

    def test_dry_run_rejects_unprepared_directory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = self.run_install("--game", tmp, "--dry-run")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("not a prepared DCS World", result.stderr)

    def test_dry_run_rejects_directory_without_launcher(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            game = make_game(Path(tmp))
            (game / "bin" / "Launcher.exe").unlink()
            result = self.run_install("--game", str(game), "--dry-run")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("bin/Launcher.exe", result.stderr)

    def test_validation_runs_before_install_deps(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            marker = root / "sudo-called"
            fake_bin = root / "bin"
            fake_bin.mkdir()
            sudo = fake_bin / "sudo"
            sudo.write_text(f"#!/bin/sh\ntouch '{marker}'\nexit 0\n")
            sudo.chmod(0o755)
            env = dict(
                os.environ,
                PATH=f"{fake_bin}:{os.environ['PATH']}",
            )
            result = subprocess.run(
                ["bash", str(INSTALL), "--game", str(root),
                 "--dest", str(root / "dest"), "--dry-run", "--install-deps"],
                cwd=ROOT, text=True, capture_output=True, check=False, env=env,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("not a prepared DCS World", result.stderr)
            self.assertFalse(marker.exists())

    def test_missing_game_path(self) -> None:
        result = self.run_install("--game", "/nonexistent/dcs", "--dry-run")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("No such directory", result.stderr)
        self.assertIn("/nonexistent/dcs", result.stderr)

    def test_rejects_destination_inside_game(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            game = make_game(Path(tmp))
            result = self.run_install(
                "--game", str(game), "--dest", str(game / "install"), "--dry-run"
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("inside --game", result.stderr)

    def test_rejects_destination_that_resolves_to_home(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            game = make_game(root)
            real_home = root / "real-home"
            real_home.mkdir()
            link_home = root / "link-home"
            link_home.symlink_to(real_home)
            env = dict(os.environ, HOME=str(link_home))
            result = subprocess.run(
                ["bash", str(INSTALL), "--game", str(game),
                 "--dest", str(link_home), "--dry-run"],
                cwd=ROOT, text=True, capture_output=True, check=False, env=env,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Refusing to install", result.stderr)

    def test_installer_does_not_write_graphics_settings(self) -> None:
        script = INSTALL.read_text(encoding="utf-8")
        for marker in ("fix_graphics", "--fov", "viewAngle", "widescreen", "options.lua"):
            self.assertNotIn(marker, script)

    def test_installer_installs_runtime_and_directx9(self) -> None:
        script = INSTALL.read_text(encoding="utf-8")
        self.assertIn("-q vcrun2010 d3dx9_43 d3dcompiler_43", script)
        self.assertIn("for dll in msvcr100 msvcp100 d3dx9_43 d3dcompiler_43", script)
        self.assertIn('WINE_VERSION="9.21"', script)
        self.assertIn('DXVK_VERSION="2.7.1"', script)


class ShortcutTest(unittest.TestCase):
    def test_default_icon_from_destination(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dest = root / "install"
            dest.mkdir()
            (dest / "icon.png").write_bytes(b"\x89PNG\r\n\x1a\n")
            env = dict(
                os.environ,
                HOME=str(root / "home"),
                XDG_DATA_HOME=str(root / "data"),
                XDG_BIN_HOME=str(root / "bin"),
            )
            result = subprocess.run(
                ["bash", str(SHORTCUT), str(dest)],
                cwd=ROOT, text=True, capture_output=True, check=False, env=env,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            desktop = root / "data" / "applications" / "dcs-world.desktop"
            wrapper = root / "bin" / "dcs-world"
            self.assertTrue(desktop.is_file())
            self.assertTrue(wrapper.is_file())
            self.assertIn(f"Exec=\"{dest}/run.sh\"",
                          desktop.read_text(encoding="utf-8"))
            self.assertIn(f"exec \"{dest}/run.sh\"",
                          wrapper.read_text(encoding="utf-8"))


class LauncherTest(unittest.TestCase):
    def test_help(self) -> None:
        result = subprocess.run(
            ["bash", str(RUN), "--help"],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Options menu", result.stdout)
        self.assertNotIn("VIRTUAL_DESKTOP", result.stdout)
        for marker in ("fix_graphics", "--fov", "viewAngle"):
            self.assertNotIn(marker, result.stdout)

    def test_launcher_uses_dxvk_and_native_d3dx(self) -> None:
        script = RUN.read_text(encoding="utf-8")
        self.assertIn("d3d9=n;dxgi=n;d3d11=n", script)
        self.assertIn("d3dx9_43=n;d3dcompiler_43=n", script)
        self.assertIn("d3d9=b;dxgi=b;d3d11=b", script)
        self.assertNotIn("--desktop=", script)

    def test_launcher_starts_the_launcher_or_the_simulator(self) -> None:
        script = RUN.read_text(encoding="utf-8")
        self.assertIn("bin/Launcher.exe", script)
        self.assertIn("bin/DCS.exe", script)

    def test_launcher_does_not_rewrite_configs(self) -> None:
        script = RUN.read_text(encoding="utf-8")
        for marker in ("fix_graphics", "--fov", "viewAngle", "sed -i"):
            self.assertNotIn(marker, script)


if __name__ == "__main__":
    unittest.main()
