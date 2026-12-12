"""Regression tests: every scenario must reproduce its golden (reference) trace.

If a code change alters the behaviour, these tests fail and show the first
difference. Either the change is a bug (write a problem report and fix it),
or the change is intended (review it, then run tools/update_golden.py).
"""

import json

import pytest

from ecu_sim import run_scenario_file

from conftest import GOLDEN_DIR, SCENARIO_DIR

SPEED_TOLERANCE_KPH = 0.05
ACCEL_TOLERANCE_MPS2 = 0.005

SCENARIOS = sorted(SCENARIO_DIR.glob("*.json"))


@pytest.mark.regression
@pytest.mark.parametrize("scenario_path", SCENARIOS, ids=[p.stem for p in SCENARIOS])
def test_scenario_matches_golden_trace(scenario_path):
    golden_path = GOLDEN_DIR / scenario_path.name
    assert golden_path.exists(), (
        f"No golden trace for {scenario_path.name}. Run: python tools/update_golden.py"
    )
    expected = json.loads(golden_path.read_text(encoding="utf-8"))
    actual = run_scenario_file(scenario_path)

    assert len(actual) == len(expected), "Trace length changed"
    for exp, act in zip(expected, actual):
        where = f"{scenario_path.stem} at t={exp['t']} s"
        assert act["state"] == exp["state"], f"{where}: state {act['state']} != {exp['state']}"
        assert act["set_speed_kph"] == exp["set_speed_kph"], f"{where}: set speed changed"
        assert act["speed_kph"] == pytest.approx(exp["speed_kph"], abs=SPEED_TOLERANCE_KPH), \
            f"{where}: speed {act['speed_kph']} != {exp['speed_kph']}"
        assert act["accel_mps2"] == pytest.approx(exp["accel_mps2"], abs=ACCEL_TOLERANCE_MPS2), \
            f"{where}: accel {act['accel_mps2']} != {exp['accel_mps2']}"
