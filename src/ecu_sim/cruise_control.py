"""Cruise control ECU logic.

A simplified cruise control function as it could run on a vehicle ECU.
It is called once per fixed cycle (e.g. every 10 ms), reads the driver
inputs and the vehicle speed, and returns an acceleration request.

States:
    OFF      main switch is off
    STANDBY  main switch is on, but the controller is not regulating
    ACTIVE   the controller regulates the vehicle to the set speed
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class CCState(str, Enum):
    OFF = "OFF"
    STANDBY = "STANDBY"
    ACTIVE = "ACTIVE"


@dataclass(frozen=True)
class CCConfig:
    """Calibration parameters of the cruise control."""

    min_set_speed_kph: float = 30.0
    max_set_speed_kph: float = 180.0
    speed_step_kph: float = 5.0
    max_accel_mps2: float = 2.0
    max_decel_mps2: float = 3.0
    kp: float = 1.0          # proportional gain (1/s)
    ki: float = 0.5          # integral gain (1/s^2)
    integral_limit: float = 5.0


@dataclass
class CCInputs:
    """Inputs read by the ECU in one cycle."""

    main_switch: bool = False
    set_pressed: bool = False
    resume_pressed: bool = False
    plus_pressed: bool = False
    minus_pressed: bool = False
    brake_pedal: bool = False
    vehicle_speed_kph: float = 0.0


@dataclass
class CCOutputs:
    """Outputs written by the ECU in one cycle."""

    state: CCState
    set_speed_kph: Optional[float]
    accel_request_mps2: float


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


class CruiseController:
    """Cyclic cruise control function. Call step() once per cycle."""

    def __init__(self, config: CCConfig = CCConfig(), cycle_time_s: float = 0.01):
        self.config = config
        self.cycle_time_s = cycle_time_s
        self.state = CCState.OFF
        self.set_speed_kph: Optional[float] = None
        self._integral = 0.0
        self._prev = CCInputs()

    # ------------------------------------------------------------------ #
    def _rising(self, name: str, inputs: CCInputs) -> bool:
        """True only in the cycle in which a button goes from released to pressed."""
        return getattr(inputs, name) and not getattr(self._prev, name)

    def _speed_in_range(self, speed_kph: float) -> bool:
        c = self.config
        return c.min_set_speed_kph <= speed_kph <= c.max_set_speed_kph

    def _deactivate(self) -> None:
        self.state = CCState.STANDBY
        self._integral = 0.0

    # ------------------------------------------------------------------ #
    def step(self, inputs: CCInputs) -> CCOutputs:
        c = self.config

        # 1. Main switch has the highest priority.
        if not inputs.main_switch:
            self.state = CCState.OFF
            self.set_speed_kph = None
            self._integral = 0.0
        elif self.state == CCState.OFF:
            self.state = CCState.STANDBY

        # 2. Brake pedal always deactivates (set speed is kept for resume).
        if self.state == CCState.ACTIVE and inputs.brake_pedal:
            self._deactivate()

        # 3. Driver buttons (edge-triggered).
        if self.state == CCState.STANDBY and not inputs.brake_pedal:
            if self._rising("set_pressed", inputs) and self._speed_in_range(inputs.vehicle_speed_kph):
                self.set_speed_kph = round(inputs.vehicle_speed_kph, 1)
                self.state = CCState.ACTIVE
            elif self._rising("resume_pressed", inputs) and self.set_speed_kph is not None:
                self.state = CCState.ACTIVE
        elif self.state == CCState.ACTIVE:
            if self._rising("plus_pressed", inputs):
                self.set_speed_kph = min(c.max_set_speed_kph, self.set_speed_kph + c.speed_step_kph)
            if self._rising("minus_pressed", inputs):
                self.set_speed_kph = max(c.min_set_speed_kph, self.set_speed_kph - c.speed_step_kph)

        # 4. Speed controller (PI with anti-windup).
        accel = 0.0
        if self.state == CCState.ACTIVE:
            error_mps = (self.set_speed_kph - inputs.vehicle_speed_kph) / 3.6
            self._integral = _clamp(
                self._integral + error_mps * self.cycle_time_s, -c.integral_limit, c.integral_limit
            )
            accel = _clamp(c.kp * error_mps + c.ki * self._integral, -c.max_decel_mps2, c.max_accel_mps2)

        self._prev = CCInputs(**vars(inputs))
        return CCOutputs(state=self.state, set_speed_kph=self.set_speed_kph, accel_request_mps2=accel)
