# Real-Time Regression Testing – Cruise Control ECU (Python)

Automated regression testing for a simulated automotive **cruise control ECU**, written in Python with **pytest**.

The project copies, on a small scale, how real-time testing works in the automotive industry. A cyclic ECU function runs every 10 ms in a closed loop with a vehicle model. It is then checked against **unit tests**, **requirement-based tests** and **golden-trace regression tests**, with **CI pipelines** in GitHub Actions and Azure DevOps.

!\[tests](https://github.com/praveenkumarrevuri9-ai/realtime-regression-testing/actions/workflows/tests.yml/badge.svg)

\---

## What is inside

|Part|Description|
|-|-|
|`src/ecu\_sim/cruise\_control.py`|The system under test: cruise control state machine (OFF / STANDBY / ACTIVE), edge-triggered buttons, PI speed controller with anti-windup|
|`src/ecu\_sim/vehicle.py`|Plant model: longitudinal vehicle dynamics with rolling resistance and air drag|
|`src/ecu\_sim/simulation.py`|Closed-loop simulation with a fixed 10 ms cycle that runs JSON test scenarios|
|`scenarios/\*.json`|Test scenarios (driver actions over time)|
|`tests/golden/\*.json`|Golden reference traces for regression testing|
|`tests/`|43 automated tests (unit, requirement, regression, timing, data validation)|
|`azure-pipelines.yml`|Azure DevOps CI pipeline with published test results|
|`.github/workflows/tests.yml`|GitHub Actions CI pipeline|
|`.github/ISSUE\_TEMPLATE/problem\_report.md`|Template for problem reports|
|`RELEASE\_CHECKLIST.md`|Steps to secure a release or patch|
|`CHANGELOG.md`|Version history|

## Test strategy

|Test level|File|What it checks|
|-|-|-|
|Unit tests|`test\_cruise\_control.py`|Single functions: state changes, button edges, limits, controller output|
|Requirement tests|`test\_requirements.py`|Requirements REQ-01 to REQ-06 on complete closed-loop scenarios|
|Regression tests|`test\_regression\_scenarios.py`|Each scenario must reproduce its golden trace (state, set speed, speed, acceleration)|
|Timing test|`test\_requirements.py::test\_req06...`|One ECU step must fit far inside the 10 ms cycle budget|
|Data validation|`test\_scenario\_validation.py`|Broken test scenarios are rejected early|

### Requirements

|ID|Requirement|
|-|-|
|REQ-01|With cruise control active, the speed stays within ±1 km/h of the set speed|
|REQ-02|+/− change the set speed by 5 km/h per press; the new speed is reached within 10 s|
|REQ-03|Braking deactivates cruise control; Resume returns to the previous set speed|
|REQ-04|Cruise control cannot be activated below 30 km/h or above 180 km/h|
|REQ-05|Main switch off → state OFF, set speed cleared|
|REQ-06|One controller step takes less than 1 ms (cycle time 10 ms)|

## How regression testing works here

1. Every scenario in `scenarios/` is run in the closed-loop simulation.
2. The result (a trace sampled every 100 ms) is compared with the approved golden trace in `tests/golden/`.
3. If any value changes beyond tolerance, the test fails and names the first difference, for example:
`speed\_up\_down at t=5.5 s: accel 2.837 != 2.0`
4. Then you decide: it's either a **bug** (write a problem report and fix it), or an **intended change** (review it, then run `python tools/update\_golden.py` and commit the new golden files).

## Run it locally

```bash
git clone https://github.com/praveenkumarrevuri9-ai/realtime-regression-testing.git
cd realtime-regression-testing
python -m venv .venv
# Windows: .venv\\Scripts\\activate     Linux/macOS: source .venv/bin/activate
pip install -r requirements-dev.txt
pytest
```

Useful commands:

```bash
pytest -m regression        # only regression tests
pytest -m timing            # only the real-time budget test
pytest -k brake             # only tests with "brake" in the name
python tools/update\_golden.py   # regenerate golden traces after an approved change
```

## Tech stack

Python 3.10+ · pytest · Git · GitHub Actions · Azure DevOps Pipelines · Visual Studio Code

