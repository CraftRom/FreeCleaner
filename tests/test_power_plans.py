import pytest

from freecleaner import logic
from freecleaner.logic import WindowsOps


@pytest.mark.parametrize("command_ok, active_matches", [(False, False), (True, False), (True, True)])
def test_power_plan_activation_checks_the_active_guid(monkeypatch, command_ok, active_matches):
    monkeypatch.setattr(logic, "IS_WINDOWS", True)
    target = WindowsOps.HIGH_PERFORMANCE_POWER_SCHEME
    active = target if active_matches else WindowsOps.BALANCED_POWER_SCHEME
    commands = []

    def run(args, **_kwargs):
        commands.append(args[1:])
        return command_ok

    def capture(args, **_kwargs):
        commands.append(args[1:])
        return 0, f"GUID схеми живлення: {active.upper()} (План)"

    monkeypatch.setattr(WindowsOps, "run_command_args", run)
    monkeypatch.setattr(WindowsOps, "run_command_capture", capture)

    assert WindowsOps.activate_power_scheme(target) is (command_ok and active_matches)
    assert commands[0] == ["/setactive", target]
    assert commands[1:] == ([["/getactivescheme"]] if command_ok else [])


@pytest.mark.parametrize("existing_plan", [None, "managed", "original"])
def test_ultimate_performance_reuses_a_scheme(monkeypatch, existing_plan):
    monkeypatch.setattr(logic, "IS_WINDOWS", True)
    managed = WindowsOps.FREECLEANER_ULTIMATE_POWER_SCHEME
    original = WindowsOps.ULTIMATE_POWER_SCHEME
    existing_guid = {"original": original, "managed": managed}.get(existing_plan)
    target = existing_guid or managed
    commands = []

    def run(args, **_kwargs):
        commands.append(args[1:])
        return True

    def capture(args, **_kwargs):
        return 0, (existing_guid or WindowsOps.BALANCED_POWER_SCHEME) if args[1] == "/list" else f"GUID: {target}"

    monkeypatch.setattr(WindowsOps, "run_command_args", run)
    monkeypatch.setattr(WindowsOps, "run_command_capture", capture)

    assert WindowsOps.try_enable_ultimate_performance()
    expected = [["/duplicatescheme", original, managed]] if existing_plan is None else []
    assert commands == [*expected, ["/setactive", target]]
