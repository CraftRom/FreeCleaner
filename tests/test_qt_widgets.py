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


def test_home_tiles_open_their_named_pages_in_compact_window(qtbot, monkeypatch):
    from freecleaner.qt_app import APP_QSS, FreeCleanerQt, Page

    monkeypatch.setattr(FreeCleanerQt, "load_config", lambda _self: {"language": "uk", "ui_animations_enabled": False})
    monkeypatch.setattr(FreeCleanerQt, "refresh_backup_state", lambda _self: None)
    window = FreeCleanerQt()
    qtbot.addWidget(window)
    window.setStyleSheet(APP_QSS)
    window.resize(900, 500)
    window.show()

    assert window.width() == 900
    assert window.height() == 500
    for tile, page in (
        (window.home_selected_metric, Page.CLEANER),
        (window.home_optimizer_metric, Page.OPTIMIZER),
        (window.home_backup_metric, Page.REGISTRY),
        (window.home_diag_metric, Page.DIAGNOSTICS),
    ):
        window.set_page(Page.HOME)
        tile.clicked.emit()
        assert window.stack.currentIndex() == page
        assert window.nav_buttons[page].isChecked()
    window.set_page(Page.CLEANER)
    assert window.run_btn.isVisible()
    assert window.temp_rules_btn.isVisible()
    window.close()


def test_optimizer_keeps_confirmed_state_and_removes_stale_checks(qtbot, monkeypatch):
    from freecleaner.qt_app import FreeCleanerQt, WindowsOps

    monkeypatch.setattr(FreeCleanerQt, "load_config", lambda _self: {"language": "en"})
    monkeypatch.setattr(FreeCleanerQt, "refresh_backup_state", lambda _self: None)
    monkeypatch.setattr(WindowsOps, "supports_windows_10_or_11", lambda: True)
    monkeypatch.setattr(WindowsOps, "is_admin", lambda: False)
    window = FreeCleanerQt()
    qtbot.addWidget(window)
    token = window._status_sync_token
    key = "high_perf_plan"
    row = window.rows[key]

    window.on_status_sync_ready(token, {"states": {key: True}, "unavailable": set()})
    assert row.control.isChecked()
    assert row.status_label.text() == "On"
    window.clear_selection()
    assert row.control.isChecked()
    assert row.status_label.text() == "On"

    window.on_status_sync_ready(token, {"states": {key: None}, "unavailable": set()})
    assert not row.control.isChecked()
    assert row.status_label.text() == "Unknown"

    window.on_status_sync_ready(token, {"states": {key: False}, "unavailable": {key}})
    assert not row.control.isEnabled()
    assert row.status_label.text() == "Unavailable"
    window.close()


def test_game_mode_success_requires_readback(qtbot, monkeypatch):
    from freecleaner.qt_app import FreeCleanerQt, WindowsOps

    monkeypatch.setattr(FreeCleanerQt, "load_config", lambda _self: {"language": "en"})
    monkeypatch.setattr(FreeCleanerQt, "refresh_backup_state", lambda _self: None)
    monkeypatch.setattr(FreeCleanerQt, "defer_status_sync", lambda *_: None)
    monkeypatch.setattr(WindowsOps, "supports_windows_10_or_11", lambda: True)
    monkeypatch.setattr(WindowsOps, "game_mode_state", lambda: False)
    monkeypatch.setattr(WindowsOps, "backup_registry_keys", lambda _: "backup")
    monkeypatch.setattr(WindowsOps, "apply_registry_values", lambda _: [True])

    def run(_self, _key, fn):
        assert fn(lambda *_: None) == {"ok": False, "verified": False}

    monkeypatch.setattr(FreeCleanerQt, "run_toggle_worker", run)
    window = FreeCleanerQt()
    qtbot.addWidget(window)
    window.start_toggle_task("enable_game_mode", True)
    window.close()


def test_startup_shows_only_the_styled_main_window(qapp, qtbot, monkeypatch):
    from PySide6.QtCore import QEvent, QObject
    from PySide6.QtGui import QPalette
    from PySide6.QtWidgets import QWidget

    from freecleaner.qt_app import APP_QSS, FreeCleanerQt, launch_existing_app

    monkeypatch.setattr(FreeCleanerQt, "load_config", lambda _self: {"language": "uk"})
    monkeypatch.setattr(FreeCleanerQt, "refresh_backup_state", lambda _self: None)
    shown = []

    class WindowObserver(QObject):
        def eventFilter(self, widget, event):  # noqa: N802
            if event.type() == QEvent.Show and isinstance(widget, QWidget) and widget.isWindow():
                shown.append((widget, widget.windowOpacity(), qapp.styleSheet()))
            return False

    observer = WindowObserver()
    qapp.installEventFilter(observer)

    def process_startup():
        qtbot.wait(50)
        assert len(shown) == 1
        window, opacity, stylesheet = shown[0]
        assert isinstance(window, FreeCleanerQt)
        assert window.isVisible()
        assert window.centralWidget().graphicsEffect() is None
        assert opacity == 1.0
        assert stylesheet == APP_QSS
        assert qapp.palette().color(QPalette.Window).lightness() < 40
        window.close()
        return 0

    stylesheet = qapp.styleSheet()
    palette = qapp.palette()
    monkeypatch.setattr(qapp, "exec", process_startup)
    try:
        assert launch_existing_app(qapp) == 0
    finally:
        qapp.removeEventFilter(observer)
        qapp.setStyleSheet(stylesheet)
        qapp.setPalette(palette)


def test_home_and_sidebar_support_keyboard_navigation(qtbot, monkeypatch):
    from freecleaner.qt_app import FreeCleanerQt, Page

    monkeypatch.setattr(FreeCleanerQt, "load_config", lambda _self: {"language": "uk"})
    monkeypatch.setattr(FreeCleanerQt, "refresh_backup_state", lambda _self: None)
    window = FreeCleanerQt()
    qtbot.addWidget(window)
    window.show()
    window.activateWindow()
    qtbot.waitUntil(window.isActiveWindow)

    tile = window.home_selected_metric
    assert tile.accessibleName() == window.tr("home_tile_cleaner_title")
    tile.setFocus()
    qtbot.keyClick(tile, Qt.Key_Return)
    assert window.stack.currentIndex() == Page.CLEANER
    qtbot.keyClick(window, Qt.Key_4, modifier=Qt.AltModifier)
    qtbot.waitUntil(lambda: window.stack.currentIndex() == Page.OPTIMIZER)
    qtbot.keyClick(window, Qt.Key_F, modifier=Qt.ControlModifier)
    qtbot.waitUntil(window.optimizer_search.hasFocus)
    window.close()


def test_switch_thumb_tracks_updates_while_signals_are_blocked(qtbot):
    switch = ToggleSwitch()
    qtbot.addWidget(switch)
    switch.show()
    switch.blockSignals(True)
    switch.setChecked(True)
    assert switch.isChecked()
    assert switch.get_position() == 1.0
    switch.setChecked(False)
    assert switch.get_position() == 0.0
