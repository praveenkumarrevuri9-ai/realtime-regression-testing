"""Tests for the scenario loader: broken test data must be rejected early."""

import pytest

from ecu_sim.simulation import validate_scenario

VALID = {
    "name": "x", "cycle_time_ms": 10, "duration_s": 1,
    "initial_speed_kph": 50, "events": [{"t": 0.0, "main_switch": True}],
}


def test_valid_scenario_passes():
    validate_scenario(VALID)


@pytest.mark.parametrize("missing", ["name", "cycle_time_ms", "duration_s", "initial_speed_kph", "events"])
def test_missing_field_rejected(missing):
    broken = {k: v for k, v in VALID.items() if k != missing}
    with pytest.raises(ValueError, match=missing):
        validate_scenario(broken)


def test_unknown_button_rejected():
    broken = dict(VALID, events=[{"t": 0.0, "press": "horn"}])
    with pytest.raises(ValueError, match="Unknown button"):
        validate_scenario(broken)


def test_unknown_key_rejected():
    broken = dict(VALID, events=[{"t": 0.0, "wiper": True}])
    with pytest.raises(ValueError, match="Unknown event key"):
        validate_scenario(broken)
