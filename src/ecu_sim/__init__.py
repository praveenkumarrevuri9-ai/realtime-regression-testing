"""ecu_sim - a small simulated cruise control ECU for regression testing practice."""

from .cruise_control import CCConfig, CCInputs, CCOutputs, CCState, CruiseController
from .simulation import load_scenario, run_scenario, run_scenario_file
from .vehicle import Vehicle

__version__ = "1.0.1"

__all__ = [
    "CCConfig", "CCInputs", "CCOutputs", "CCState", "CruiseController",
    "Vehicle", "load_scenario", "run_scenario", "run_scenario_file",
]
