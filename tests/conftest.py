import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ecu_sim import CCInputs, CruiseController  # noqa: E402

SCENARIO_DIR = ROOT / "scenarios"
GOLDEN_DIR = ROOT / "tests" / "golden"


@pytest.fixture
def cc():
    """A fresh cruise controller for every test."""
    return CruiseController()


@pytest.fixture
def active_cc():
    """A cruise controller that is already ACTIVE with a set speed of 100 km/h."""
    controller = CruiseController()
    controller.step(CCInputs(main_switch=True, vehicle_speed_kph=100))
    controller.step(CCInputs(main_switch=True, set_pressed=True, vehicle_speed_kph=100))
    return controller
