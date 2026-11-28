import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.skipif(
    os.name != "nt" or os.environ.get("GITHUB_ACTIONS") != "true",
    reason="Uses the disposable Windows GitHub Actions runner and its Inno Setup compiler",
)


def test_install_update_and_uninstall_preserve_user_data(tmp_path):
    import winreg

    repo = Path(__file__).resolve().parents[1]
    package = tmp_path / "test package"
    package.mkdir()
    shutil.copyfile(sys.executable, package / "FreeCleaner.exe")
    output = tmp_path / "compiled setup"
    target = tmp_path / "FreeCleaner installation"
    settings_key = r"Software\FreeCleaner"
    registry_view = winreg.KEY_READ | winreg.KEY_WOW64_64KEY
    with pytest.raises(FileNotFoundError):
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, settings_key, 0, registry_view):
            pass

    def compile_setup(version):
        subprocess.run(
            [
                "pwsh", "-NoProfile", "-File", str(repo / "scripts" / "build_installer.ps1"),
                "-ExePath", str(package / "FreeCleaner.exe"), "-Arch", "win64",
                "-Version", version, "-OutputDir", str(output),
            ],
            cwd=tmp_path, check=True, timeout=120,
        )
        return output / f"FreeCleaner-{version}-win64-setup.exe"

    def run_setup(executable, *options):
        log = tmp_path / f"{executable.stem}.log"
        result = subprocess.run(
            [str(executable), "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", f"/LOG={log}", *options],
            cwd=tmp_path, timeout=60,
        )
        assert result.returncode == 0, log.read_text(encoding="utf-8-sig", errors="replace") if log.exists() else ""

    def read_install_properties():
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, settings_key, 0, registry_view) as key:
            return {name: winreg.QueryValueEx(key, name)[0]
                    for name in ("Version", "InstallDir", "LastInstallMode", "DefaultLanguage")}

    first_version, update_version = "1.2.0.0-build-9001", "1.2.0.0-build-9002"
    install, update = compile_setup(first_version), compile_setup(update_version)
    run_setup(install, f"/DIR={target}")
    marker = target / "user-settings.json"
    try:
        first = read_install_properties()
        assert first["Version"] == first_version
        assert first["LastInstallMode"] == "install"
        assert Path(first["InstallDir"]) == target
        marker.write_text("keep", encoding="utf-8")

        run_setup(update)
        updated = read_install_properties()
        assert updated["Version"] == update_version
        assert updated["LastInstallMode"] == "update"
        assert updated["DefaultLanguage"] == first["DefaultLanguage"]
        assert Path(updated["InstallDir"]) == target
        assert marker.read_text(encoding="utf-8") == "keep"
    finally:
        run_setup(target / "unins000.exe")

    assert not (target / "FreeCleaner.exe").exists()
    assert marker.read_text(encoding="utf-8") == "keep"
    with pytest.raises(FileNotFoundError):
        read_install_properties()
