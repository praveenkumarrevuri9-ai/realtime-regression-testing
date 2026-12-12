"""Closed-loop simulation: runs a test scenario against the cruise control.

A scenario is a JSON file with a list of timed driver events, for example:

    {
      "name": "set_and_hold",
      "cycle_time_ms": 10,
      "duration_s": 20,
      "initial_speed_kph": 100,
      "events": [
        {"t": 0.0, "main_switch": true},
        {"t": 1.0, "press": "set"}
      ]
    }

"press" events are momentary button presses (one cycle long).
All other keys (main_switch, brake_pedal, driver_accel_mps2) are levels
that stay at the given value until the next event changes them.
"""

import json
from pathlib import Path
from typing import Dict, List

from .cruise_control import CCInputs, CruiseController
from .vehicle import Vehicle

BUTTONS = {"set": "set_pressed", "resume": "resume_pressed",
           "plus": "plus_pressed", "minus": "minus_pressed"}
LEVELS = {"main_switch", "brake_pedal", "driver_accel_mps2"}
SAMPLE_PERIOD_S = 0.1   # one trace row every 100 ms


def load_scenario(path) -> Dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def validate_scenario(scenario: Dict) -> None:
    for key in ("name", "cycle_time_ms", "duration_s", "initial_speed_kph", "events"):
        if key not in scenario:
            raise ValueError(f"Scenario is missing '{key}'")
    for event in scenario["events"]:
        if "t" not in event:
            raise ValueError(f"Event without time: {event}")
        for key in event:
            if key not in LEVELS | {"t", "press"}:
                raise ValueError(f"Unknown event key '{key}' in {event}")
        if "press" in event and event["press"] not in BUTTONS:
            raise ValueError(f"Unknown button '{event['press']}'")


def run_scenario(scenario: Dict) -> List[Dict]:
    """Run a scenario and return the sampled trace (list of dicts)."""
    validate_scenario(scenario)
    dt = scenario["cycle_time_ms"] / 1000.0
    n_cycles = int(round(scenario["duration_s"] / dt))
    sample_every = int(round(SAMPLE_PERIOD_S / dt))

    controller = CruiseController(cycle_time_s=dt)
    vehicle = Vehicle(speed_kph=scenario["initial_speed_kph"])

    # Convert event times to cycle numbers.
    events_by_cycle: Dict[int, List[Dict]] = {}
    for event in scenario["events"]:
        events_by_cycle.setdefault(int(round(event["t"] / dt)), []).append(event)

    levels = {"main_switch": False, "brake_pedal": False, "driver_accel_mps2": 0.0}
    trace = []

    for cycle in range(n_cycles + 1):
        pressed = set()
        for event in events_by_cycle.get(cycle, []):
            for key, value in event.items():
                if key in LEVELS:
                    levels[key] = value
            if "press" in event:
                pressed.add(BUTTONS[event["press"]])

        inputs = CCInputs(
            main_switch=levels["main_switch"],
            brake_pedal=levels["brake_pedal"],
            vehicle_speed_kph=vehicle.speed_kph,
            **{name: (name in pressed) for name in BUTTONS.values()},
        )
        out = controller.step(inputs)

        # Driver pedal only acts while the cruise control is not active.
        driver_accel = levels["driver_accel_mps2"] if out.state.value != "ACTIVE" else 0.0
        brake_decel = -3.0 if levels["brake_pedal"] else 0.0
        vehicle.step(out.accel_request_mps2 + driver_accel + brake_decel, dt)

        if cycle % sample_every == 0:
            trace.append({
                "t": round(cycle * dt, 3),
                "state": out.state.value,
                "set_speed_kph": out.set_speed_kph,
                "speed_kph": round(vehicle.speed_kph, 2),
                "accel_mps2": round(out.accel_request_mps2, 3),
            })
    return trace


def run_scenario_file(path) -> List[Dict]:
    return run_scenario(load_scenario(Path(path)))
