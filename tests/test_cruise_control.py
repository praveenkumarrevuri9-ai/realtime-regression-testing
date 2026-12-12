"""Unit tests: check single requirements of the cruise control logic."""

import pytest

from ecu_sim import CCConfig, CCInputs, CCState, CruiseController


def on(**kwargs):
    """Helper: inputs with the main switch on."""
    return CCInputs(main_switch=True, **kwargs)


# --- State machine -------------------------------------------------------

def test_starts_in_off(cc):
    assert cc.state == CCState.OFF


def test_main_switch_on_goes_to_standby(cc):
    assert cc.step(on(vehicle_speed_kph=50)).state == CCState.STANDBY


def test_set_activates_and_stores_speed(cc):
    cc.step(on(vehicle_speed_kph=87.34))
    out = cc.step(on(set_pressed=True, vehicle_speed_kph=87.34))
    assert out.state == CCState.ACTIVE
    assert out.set_speed_kph == 87.3


@pytest.mark.parametrize("speed", [0.0, 29.9, 180.1, 250.0])
def test_set_rejected_outside_speed_range(cc, speed):
    cc.step(on(vehicle_speed_kph=speed))
    out = cc.step(on(set_pressed=True, vehicle_speed_kph=speed))
    assert out.state == CCState.STANDBY
    assert out.set_speed_kph is None


@pytest.mark.parametrize("speed", [30.0, 180.0])
def test_set_accepted_at_range_limits(cc, speed):
    cc.step(on(vehicle_speed_kph=speed))
    assert cc.step(on(set_pressed=True, vehicle_speed_kph=speed)).state == CCState.ACTIVE


def test_brake_deactivates_but_keeps_set_speed(active_cc):
    out = active_cc.step(on(brake_pedal=True, vehicle_speed_kph=100))
    assert out.state == CCState.STANDBY
    assert out.set_speed_kph == 100.0
    assert out.accel_request_mps2 == 0.0


def test_resume_reactivates_with_old_set_speed(active_cc):
    active_cc.step(on(brake_pedal=True, vehicle_speed_kph=90))
    active_cc.step(on(vehicle_speed_kph=85))
    out = active_cc.step(on(resume_pressed=True, vehicle_speed_kph=85))
    assert out.state == CCState.ACTIVE
    assert out.set_speed_kph == 100.0


def test_resume_without_set_speed_does_nothing(cc):
    cc.step(on(vehicle_speed_kph=80))
    assert cc.step(on(resume_pressed=True, vehicle_speed_kph=80)).state == CCState.STANDBY


def test_resume_ignored_while_braking(active_cc):
    active_cc.step(on(brake_pedal=True, vehicle_speed_kph=90))
    out = active_cc.step(on(brake_pedal=True, resume_pressed=True, vehicle_speed_kph=90))
    assert out.state == CCState.STANDBY


def test_main_switch_off_clears_everything(active_cc):
    out = active_cc.step(CCInputs(main_switch=False, vehicle_speed_kph=100))
    assert out.state == CCState.OFF
    assert out.set_speed_kph is None
    assert out.accel_request_mps2 == 0.0


# --- Buttons ---------------------------------------------------------------

def test_plus_and_minus_change_set_speed(active_cc):
    active_cc.step(on(plus_pressed=True, vehicle_speed_kph=100))
    assert active_cc.set_speed_kph == 105.0
    active_cc.step(on(vehicle_speed_kph=100))
    active_cc.step(on(minus_pressed=True, vehicle_speed_kph=100))
    assert active_cc.set_speed_kph == 100.0


def test_held_button_counts_only_once(active_cc):
    for _ in range(50):  # button held for 0.5 s
        active_cc.step(on(plus_pressed=True, vehicle_speed_kph=100))
    assert active_cc.set_speed_kph == 105.0


def test_set_speed_limited_to_max(cc):
    cc.step(on(vehicle_speed_kph=178))
    cc.step(on(set_pressed=True, vehicle_speed_kph=178))
    cc.step(on(vehicle_speed_kph=178))
    cc.step(on(plus_pressed=True, vehicle_speed_kph=178))
    assert cc.set_speed_kph == 180.0


def test_set_speed_limited_to_min(cc):
    cc.step(on(vehicle_speed_kph=32))
    cc.step(on(set_pressed=True, vehicle_speed_kph=32))
    cc.step(on(vehicle_speed_kph=32))
    cc.step(on(minus_pressed=True, vehicle_speed_kph=32))
    assert cc.set_speed_kph == 30.0


# --- Controller output -----------------------------------------------------

def test_accel_positive_when_too_slow(active_cc):
    assert active_cc.step(on(vehicle_speed_kph=90)).accel_request_mps2 > 0


def test_accel_negative_when_too_fast(active_cc):
    assert active_cc.step(on(vehicle_speed_kph=110)).accel_request_mps2 < 0


@pytest.mark.parametrize("speed", [30.0, 179.0])
def test_accel_request_within_limits(active_cc, speed):
    config = CCConfig()
    for _ in range(500):
        accel = active_cc.step(on(vehicle_speed_kph=speed)).accel_request_mps2
        assert -config.max_decel_mps2 <= accel <= config.max_accel_mps2


def test_no_accel_request_when_not_active(cc):
    cc.step(on(vehicle_speed_kph=100))
    assert cc.step(on(vehicle_speed_kph=50)).accel_request_mps2 == 0.0


def test_integral_reset_after_deactivation():
    cc = CruiseController()
    cc.step(on(vehicle_speed_kph=100))
    cc.step(on(set_pressed=True, vehicle_speed_kph=100))
    for _ in range(300):
        cc.step(on(vehicle_speed_kph=80))      # build up integral
    cc.step(on(brake_pedal=True, vehicle_speed_kph=80))
    assert cc._integral == 0.0



def test_default_accel_limit_is_comfort_value():
    """Problem report #2: max acceleration must stay at 2.0 m/s²."""
    assert CCConfig().max_accel_mps2 == 2.0