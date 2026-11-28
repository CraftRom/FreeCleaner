from __future__ import annotations

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6")

from PySide6.QtCore import Qt

from freecleaner.qt_app import ToggleSwitch, UiFx


def test_toggle_switch_animates_to_checked(qtbot):
    previous = UiFx.enabled
    UiFx.enabled = True
    try:
        switch = ToggleSwitch()
        qtbot.addWidget(switch)
        switch.show()
        switch.setChecked(True)
        qtbot.waitUntil(lambda: switch.get_position() >= 0.99, timeout=1000)
        assert switch.isChecked()
    finally:
        UiFx.enabled = previous


def test_toggle_switch_reduced_motion_and_keyboard(qtbot):
    previous = UiFx.enabled
    UiFx.enabled = False
    try:
        switch = ToggleSwitch()
        qtbot.addWidget(switch)
        switch.show()
        switch.setFocus()
        qtbot.keyClick(switch, Qt.Key_Space)
        assert switch.isChecked()
        assert switch.get_position() == 1.0
        qtbot.keyClick(switch, Qt.Key_Return)
        assert not switch.isChecked()
        assert switch.get_position() == 0.0
    finally:
        UiFx.enabled = previous


@pytest.mark.parametrize("stop_requested", [False, True])
def test_cleaner_reports_failed_actions_and_stops_remaining_work(qtbot, monkeypatch, stop_requested):
    from PySide6.QtWidgets import QMessageBox

    from freecleaner.qt_app import FreeCleanerQt

    monkeypatch.setattr(FreeCleanerQt, "load_config", lambda _self: {"language": "en"})
    monkeypatch.setattr(FreeCleanerQt, "refresh_backup_state", lambda _self: None)
    monkeypatch.setattr(FreeCleanerQt, "defer_status_sync", lambda _self, *_args: None)
    monkeypatch.setattr(QMessageBox, "exec", lambda _self: QMessageBox.Yes)
    window = FreeCleanerQt()
    qtbot.addWidget(window)
    window.clear_selection()
    first = "recycle"
    second = "registry_leftovers_conservative"
    calls = []

    def first_command():
        calls.append(first)
        if stop_requested:
            window.cancel_event.set()
        return False

    def second_command():
        calls.append(second)
        return True

    window.tasks[first].command = first_command
    window.tasks[second].command = second_command
    window.rows[first].set_selected(True)
    window.rows[second].set_selected(True)
    window.start_clean()
    qtbot.waitUntil(lambda: window.thread is None)

    assert calls == ([first] if stop_requested else [first, second])
    status = window.tr("cleaner_cancelled" if stop_requested else "cleaner_partial")
    assert status in window.result_label.text()
    assert "Errors: 1" in window.result_label.text()
    assert window.rows[first].selected()
    assert window.rows[second].selected()
    window.close()
