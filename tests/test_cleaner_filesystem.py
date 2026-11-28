import os
import subprocess
import threading

import pytest

from freecleaner.logic import IS_WINDOWS, PathFinder, SafeFS


def test_temp_discovery_uses_scoped_roots(monkeypatch, tmp_path):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "Local"))
    monkeypatch.setenv("WINDIR", str(tmp_path / "Windows"))
    monkeypatch.setenv("TEMP", str(tmp_path / "Documents"))
    monkeypatch.setenv("TMP", str(tmp_path / "Downloads"))

    assert PathFinder.get_user_temp_paths() == [str(tmp_path / "Local" / "Temp")]
    assert PathFinder.get_system_temp_paths() == ([str(tmp_path / "Windows" / "Temp")] if IS_WINDOWS else [])

    monkeypatch.delenv("LOCALAPPDATA")
    assert PathFinder.get_user_temp_paths() == []
    assert PathFinder._safe_join("", "Cache") == ""


def test_cleaning_skips_directory_links_and_preserves_target_root(tmp_path):
    cache = tmp_path / "cache"
    cache.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    protected = outside / "keep.txt"
    protected.write_bytes(b"personal data")
    link = cache / "linked"
    if IS_WINDOWS:
        subprocess.run(
            ["cmd.exe", "/d", "/c", "mklink", "/J", str(link), str(outside)],
            check=True, capture_output=True,
        )
    else:
        link.symlink_to(outside, target_is_directory=True)
    child = cache / "child"
    child.mkdir()
    (child / "delete.txt").write_bytes(b"cache")

    assert SafeFS.fast_size(cache.as_posix()) == len(b"cache")
    assert not SafeFS.is_safe_clean_target(str(link / "keep.txt"))

    result = SafeFS.clean_directory(str(cache), lambda _bytes: None, threading.Event())

    assert result == {
        "removed_bytes": 5, "files_removed": 1, "dirs_removed": 1,
        "skipped_links": 1, "skipped_busy": 0, "errors": 0,
    }
    assert cache.is_dir()
    assert link.is_dir()
    assert protected.read_bytes() == b"personal data"


@pytest.mark.parametrize(("winerror", "key"), [(32, "skipped_busy"), (5, "errors")])
def test_unlink_failure_leaves_file_and_counts_reason(monkeypatch, tmp_path, winerror, key):
    cache = tmp_path / "cache"
    cache.mkdir()
    item = cache / "keep.txt"
    item.write_bytes(b"data")
    unlink = os.unlink

    def deny_target(path, *args, **kwargs):
        if os.path.basename(path) == item.name:
            error = PermissionError("simulated Windows deletion failure")
            error.winerror = winerror
            raise error
        return unlink(path, *args, **kwargs)

    monkeypatch.setattr(os, "unlink", deny_target)
    result = SafeFS.clean_directory(str(cache), lambda _bytes: None, threading.Event())

    assert result[key] == 1
    assert result["removed_bytes"] == 0
    assert item.read_bytes() == b"data"


def test_cancel_before_deletion_preserves_files(tmp_path):
    item = tmp_path / "keep.txt"
    item.write_bytes(b"data")
    cancel = threading.Event()
    cancel.set()

    result = SafeFS.clean_directory(str(item), lambda _bytes: None, cancel)

    assert result["removed_bytes"] == 0
    assert item.exists()


def test_redirected_temp_paths_use_registered_scope_and_drop_overlapping_parent(monkeypatch, tmp_path):
    from freecleaner.logic import WindowsOps

    # Windows CI puts tmp_path under the real profile's LocalAppData Temp.
    # Model a separate standard Temp so the redirected fixture is outside it.
    monkeypatch.setattr(PathFinder, "get_user_temp_paths", lambda: [str(tmp_path / "profile" / "Temp")])
    user = tmp_path / "SystemData" / "TEMP" / "User" / "S-1-5-21-111-222-1001"
    machine = tmp_path / "SystemData" / "TEMP" / "System"
    for path in (user, machine):
        path.mkdir(parents=True)
    targets = {
        (False, "TEMP"): str(user),
        (False, "TMP"): str(tmp_path),
        (True, "TEMP"): str(machine),
        (True, "TMP"): str(tmp_path / "SystemData" / "TEMP"),
    }
    monkeypatch.setattr(WindowsOps, "_query_registry_value", lambda key, name: targets[(key.startswith("HKLM"), name)])
    monkeypatch.setenv("TEMP", str(machine))

    assert PathFinder.redirected_temp_targets() == {
        os.path.normcase(str(user)): False,
        os.path.normcase(str(machine)): True,
    }

    machine.rmdir()
    assert os.path.normcase(str(machine)) not in PathFinder.redirected_temp_targets()


def test_age_filter_matches_analysis_and_preserves_recent_files_and_folders(tmp_path):
    import time

    cache = tmp_path / "Temp"
    nested = cache / "nested"
    nested.mkdir(parents=True)
    old = nested / "old.txt"
    fresh = cache / "recent.txt"
    old.write_bytes(b"older")
    fresh.write_bytes(b"recent")
    now = time.time()
    os.utime(old, (now - 172800, now - 172800))
    cutoff = now - 86400

    assert SafeFS.fast_size(str(cache), modified_before=cutoff) == 5
    assert SafeFS.fast_size_many_limited([str(cache)], modified_before=cutoff) == 5
    result = SafeFS.clean_directory(str(cache), lambda _chunk: None, threading.Event(), modified_before=cutoff)

    assert result["removed_bytes"] == 5
    assert not old.exists()
    assert fresh.read_bytes() == b"recent"
    assert nested.is_dir()
