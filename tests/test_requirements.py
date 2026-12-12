"""Requirement-based tests on complete scenarios (closed loop with the vehicle model).

Each test checks one requirement (REQ-xx) on the result of a full scenario run.
"""

import time

import pytest

from ecu_sim import CCInputs, CruiseController, run_scenario_file

from conftest import SCENARIO_DIR


def run(name):
    return run_scenario_file(SCENARIO_DIR / f"{name}.json")


def at(trace, t):
    return next(row for row in trace if row["t"] == t)


def test_req01_speed_held_within_1kph():
    """REQ-01: With cruise control active, speed stays within +/-1 km/h of the set speed (after 4 s)."""
    trace = run("set_and_hold")
    for row in trace:
        if row["t"] >= 5.0:
            assert row["state"] == "ACTIVE"
            assert abs(row["speed_kph"] - row["set_speed_kph"]) <= 1.0


def test_req02_new_set_speed_reached_within_10s():
    """REQ-02: After +/- is pressed, the set speed changes by 5 km/h per press and the
    vehicle reaches it (+/-1 km/h) within 10 s."""
    trace = run("speed_up_down")
    initial = at(trace, 1.1)["set_speed_kph"]
    after_plus = at(trace, 5.6)["set_speed_kph"]
    assert after_plus == pytest.approx(initial + 10.0)
    assert abs(at(trace, 15.5)["speed_kph"] - after_plus) <= 1.0
    after_minus = at(trace, 18.1)["set_speed_kph"]
    assert after_minus == pytest.approx(after_plus - 5.0)
    assert abs(at(trace, 28.0)["speed_kph"] - after_minus) <= 1.0


def test_req03_brake_deactivates_and_resume_restores():
    """REQ-03: Braking deactivates; resume returns to the previous set speed within 15 s."""
    trace = run("brake_and_resume")
    set_speed = at(trace, 7.0)["set_speed_kph"]
    assert at(trace, 8.5)["state"] == "STANDBY"
    assert at(trace, 8.5)["accel_mps2"] == 0.0
    assert at(trace, 12.1)["state"] == "ACTIVE"
    assert at(trace, 12.1)["set_speed_kph"] == set_speed
    assert abs(at(trace, 27.0)["speed_kph"] - set_speed) <= 1.0


def test_req04_no_activation_below_min_speed():
    """REQ-04: Cruise control cannot be activated below 30 km/h."""
    trace = run("set_below_min_speed")
    assert all(row["state"] != "ACTIVE" for row in trace)


def test_req05_main_switch_off_clears_set_speed():
    """REQ-05: Main switch off -> state OFF, set speed cleared, resume has no effect."""
    trace = run("main_switch_off")
    for row in trace:
        if row["t"] >= 5.0:
            assert row["state"] == "OFF"
            assert row["set_speed_kph"] is None


@pytest.mark.timing
def test_req06_step_fits_in_cycle_budget():
    """REQ-06: One controller step must take far less than the 10 ms cycle (budget: 1 ms)."""
    cc = CruiseController()
    inputs = CCInputs(main_switch=True, vehicle_speed_kph=100)
    cc.step(inputs)
    worst = 0.0
    for _ in range(5000):
        start = time.perf_counter()
        cc.step(inputs)
        worst = max(worst, time.perf_counter() - start)
    assert worst < 0.001, f"worst-case step time {worst * 1000:.3f} ms exceeds 1 ms budget"
