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
