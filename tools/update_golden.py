"""Regenerate the golden (reference) traces for all scenarios.

Run this ONLY when a change in behaviour is intended and reviewed:

    python tools/update_golden.py

Then check the differences with `git diff tests/golden` before committing.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ecu_sim import run_scenario_file  # noqa: E402

SCENARIOS = ROOT / "scenarios"
GOLDEN = ROOT / "tests" / "golden"


def main() -> None:
    GOLDEN.mkdir(parents=True, exist_ok=True)
    for scenario_path in sorted(SCENARIOS.glob("*.json")):
        trace = run_scenario_file(scenario_path)
        out = GOLDEN / scenario_path.name
        out.write_text(json.dumps(trace, indent=1) + "\n", encoding="utf-8")
        print(f"updated {out.relative_to(ROOT)} ({len(trace)} samples)")


if __name__ == "__main__":
    main()
