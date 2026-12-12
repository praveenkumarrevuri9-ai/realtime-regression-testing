# Changelog

All notable changes to this project are documented here.

\## \[1.0.1]

\### Fixed

\- Acceleration limit restored to 2.0 m/s² after an unintended calibration change, detected by the golden-trace regression tests (#2)

\- Added unit test that checks the acceleration limit directly

## \[1.0.0]

### Added

* Cruise control ECU function: OFF / STANDBY / ACTIVE state machine, edge-triggered buttons, PI speed controller with anti-windup
* Vehicle plant model with rolling resistance and air drag
* Closed-loop simulation with 10 ms cycle and JSON test scenarios
* 43 automated tests: unit, requirement (REQ-01 to REQ-06), golden-trace regression, timing, data validation
* CI pipelines for GitHub Actions and Azure DevOps
* Problem report template and release checklist

