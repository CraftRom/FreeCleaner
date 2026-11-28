import pytest

from freecleaner import logic
from freecleaner.logic import WindowsOps


@pytest.mark.parametrize(("value", "registry_status", "expected"), [
    (1, "ok", True),
    (0, "different", False),
    (None, "missing", None),
    (None, "access_denied", None),
    ("1", "type_mismatch", None),
    (2, "different", None),
])
def test_game_mode_reports_only_an_explicit_preference(monkeypatch, value, registry_status, expected):
    def query(spec):
        assert spec.name == "AutoGameModeEnabled"
        return {"current": value, "status": registry_status}

    monkeypatch.setattr(WindowsOps, "registry_value_status", query)
    assert WindowsOps.game_mode_state() is expected


def test_pointer_switch_preserves_thresholds_and_rechecks_active_state(monkeypatch):
    state = [7, 14, 2]

    def spi(action, _, values, flags):
        if action == 3:
            values[:] = state
            return True
        assert action == 4 and flags == 3
        state[:] = list(values)
        return True

    monkeypatch.setattr(WindowsOps, "_mouse_system_parameters", lambda: spi)
    assert WindowsOps.mouse_acceleration_state() is True
    assert WindowsOps.set_mouse_acceleration(False)
    assert state == [7, 14, 0]
    assert WindowsOps.set_mouse_acceleration(True)
    assert state == [7, 14, 1]


def test_diagnostics_keep_missing_capture_and_driver_state_unknown(monkeypatch):
    monkeypatch.setattr(logic, "IS_WINDOWS", True)
    monkeypatch.setattr(logic, "is_32bit_process_on_64bit_windows", lambda: False)
    monkeypatch.setattr(WindowsOps, "read_gpu_preferences", list)
    monkeypatch.setattr(WindowsOps, "active_power_scheme_guid", lambda **_: None)
    monkeypatch.setattr(WindowsOps, "mouse_acceleration_state", lambda: None)
    monkeypatch.setattr(WindowsOps, "game_mode_state", lambda: None)
    monkeypatch.setattr(WindowsOps, "is_admin", lambda: False)
    monkeypatch.setattr(WindowsOps, "supports_hags", lambda: True)
    monkeypatch.setattr(WindowsOps, "_registry_bool_state", lambda _, name: "enabled" if name == "AllowGameDVR" else "unknown")
    monkeypatch.setattr(WindowsOps, "_query_registry_value", lambda _, name: 2 if name == "HwSchMode" else None)

    report = WindowsOps.collect_gaming_compat_report()
    assert report["game_mode"] == "unknown"
    assert report["game_dvr"] == "unknown"
    assert report["capture_policy"] == "allowed"
    assert report["hags_preference"] == "requested_on"
    assert report["dynamic_tick_boot_override"] == "unknown"


def test_missing_power_plan_inventory_does_not_trigger_a_write(monkeypatch):
    monkeypatch.setattr(logic, "IS_WINDOWS", True)
    monkeypatch.setattr(WindowsOps, "run_command_capture", lambda *_args, **_kwargs: (0, "No readable schemes"))

    def unexpected_write(*args, **kwargs):
        pytest.fail("No writes are allowed without a valid power scheme inventory")

    monkeypatch.setattr(WindowsOps, "run_command_args", unexpected_write)
    assert not WindowsOps.try_enable_ultimate_performance()
