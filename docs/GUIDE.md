# Step-by-Step Guide

This guide takes you from the files on your computer to a working GitHub repository with CI. It also walks you through one complete "bug → problem report → fix → patch release" cycle, the same workflow as in the dSPACE Real-Time Testing role.

Plan about 3–5 hours in total. Do the steps yourself and make sure you understand each one: in an interview you will be asked to explain them.

---

## Part A – Prepare your computer (once)

1. **Install Python 3.10 or newer** from https://www.python.org/downloads/
   On Windows, tick **"Add Python to PATH"** during installation.
2. **Install Git** from https://git-scm.com/downloads
3. **Install Visual Studio Code** from https://code.visualstudio.com/ and add the **Python** extension (by Microsoft).
4. Tell Git who you are (in a terminal):
   ```bash
   git config --global user.name "Praveen Kumar Revuri"
   git config --global user.email "praveenrevuri32@gmail.com"
   ```

## Part B – Run the project locally

1. Unzip `realtime-regression-testing.zip` to a folder, e.g. `Documents/realtime-regression-testing`.
2. Open the folder in VS Code (**File → Open Folder**).
3. Open a terminal in VS Code (**Terminal → New Terminal**) and run:
   ```bash
   python -m venv .venv
   ```
   Then activate it. On Windows: `.venv\Scripts\activate`. On Linux/macOS: `source .venv/bin/activate`.
   ```bash
   pip install -r requirements-dev.txt
   pytest
   ```
4. You should see **43 passed**. Try the variants too:
   ```bash
   pytest -m regression
   pytest -k brake
   ```

## Part C – Put it on GitHub

1. Create an account at https://github.com if you don't have one.
2. Click **New repository**:
   - Name: `realtime-regression-testing`
   - Public
   - Do **not** add a README, .gitignore or license (they are already in the project)
3. In the VS Code terminal, inside the project folder:
   ```bash
   git init
   git add .
   git commit -m "Initial version: cruise control ECU with regression test suite"
   git branch -M main
   git remote add origin https://github.com/<your-user>/realtime-regression-testing.git
   git push -u origin main
   ```
   Git will ask you to log in. Use the browser login, or a personal access token as the password.
4. In `README.md`, replace `<your-user>` (2 places) with your GitHub username, then:
   ```bash
   git add README.md
   git commit -m "Update README links"
   git push
   ```

## Part D – See the CI pipeline in GitHub Actions

1. On GitHub, open your repository → **Actions** tab.
2. The workflow **"Regression tests"** runs automatically on every push. Wait for the green tick ✔.
3. Click the run → **test** → you can see each step and the pytest output.
4. The badge at the top of the README now shows "passing".

## Part E – Azure DevOps (pipeline + boards)

1. Go to https://dev.azure.com and sign in with a Microsoft account (free).
2. Create an organization and a project, e.g. `RealTimeTesting`.
3. **Repos → Import repository** → paste your GitHub URL → Import.
4. **Pipelines → New pipeline** → Azure Repos Git → choose the repo → **Existing Azure Pipelines YAML file** → `/azure-pipelines.yml` → **Run**.
   - The first time, free pipelines may need approval. If the run is blocked, request the free parallel job via the link Azure shows. This can take 1–3 days.
5. After the run, open the **Tests** tab of the run: pytest results are shown there (from `PublishTestResults`).
6. **Boards → Work items → New Work Item → Bug.** You will use this in Part F.

## Part F – Practice exercise: find a bug, report it, fix it, release a patch

This is the most important part. It is exactly the work in the job ad: "creating problem reports" and "securing releases and patches".

### Step 1 – Introduce a "bug" (simulates a wrong calibration change by a colleague)

In `src/ecu_sim/cruise_control.py`, change:
```python
max_accel_mps2: float = 2.0
```
to
```python
max_accel_mps2: float = 3.0
```
Commit it on a new branch:
```bash
git checkout -b change-accel-limit
git commit -am "Increase max acceleration"
git push -u origin change-accel-limit
```

### Step 2 – Run the tests and see what fails

```bash
pytest
```
Result: **2 failed, 41 passed.** Only the **regression tests** fail:
```
speed_up_down at t=5.5 s: accel 2.837 != 2.0
brake_and_resume at t=12.0 s: accel 3.0 != 2.0
```
The unit tests and requirement tests all still pass. **Remember this for the interview:** it shows why regression tests matter. They catch behaviour changes that the other tests do not cover.

On GitHub, open a **Pull request** from `change-accel-limit` to `main`. The CI check turns red ✘, so the change is blocked.

### Step 3 – Write a problem report

On GitHub: **Issues → New issue → Problem report** (the template is filled in for you). Or in Azure DevOps: **Boards → New Bug**.

Example:
- **Title:** [PR] Acceleration request exceeds comfort limit of 2.0 m/s² after calibration change
- **Affected version:** branch `change-accel-limit`, commit `<id>`
- **Severity:** Major (passengers feel stronger acceleration; behaviour no longer matches the approved reference)
- **Steps to reproduce:** 1. Check out the branch 2. Run `pytest -m regression`
- **Expected:** acceleration request is limited to 2.0 m/s² (golden traces)
- **Actual:** 2.837 m/s² at t=5.5 s in `speed_up_down`, 3.0 m/s² at t=12.0 s in `brake_and_resume`
- **Failing tests:** `test_scenario_matches_golden_trace[speed_up_down]`, `[brake_and_resume]`

### Step 4 – Fix it and add a test that protects the limit

1. Set `max_accel_mps2` back to `2.0`.
2. Add this unit test to `tests/test_cruise_control.py`, so the limit is also protected directly:
   ```python
   def test_default_accel_limit_is_comfort_value():
       """Problem report PR-1: max acceleration must stay at 2.0 m/s²."""
       assert CCConfig().max_accel_mps2 == 2.0
   ```
3. Run `pytest`: you should now see **44 passed**.
4. Commit with a reference to the issue number (e.g. #1):
   ```bash
   git commit -am "Fix #1: restore acceleration limit to 2.0 m/s², add unit test"
   git push
   ```
   CI turns green ✔. Merge the pull request. The issue closes automatically because of "Fix #1".

### Step 5 – Release the patch v1.0.1

Follow `RELEASE_CHECKLIST.md`:
1. Change the version to `1.0.1` in `src/ecu_sim/__init__.py` and `pyproject.toml`.
2. Add this to `CHANGELOG.md`:
   ```
   ## [1.0.1]
   ### Fixed
   - Acceleration limit restored to 2.0 m/s² (#1); added unit test for the limit
   ```
3. Commit, push, and wait for green CI.
4. Tag and release:
   ```bash
   git checkout main
   git pull
   git tag -a v1.0.1 -m "Patch v1.0.1"
   git push --tags
   ```
5. On GitHub: **Releases → Draft a new release** → choose tag `v1.0.1` → paste the changelog text → Publish.

You have now done a complete QA cycle: regression test → problem report → fix → verification → patch release.

## Part G – Understand the code (prepare for questions)

Be able to explain these points in your own words:

- **Cyclic execution:** the ECU function `step()` is called every 10 ms, like a task on a real ECU. Everything it needs from the last cycle (state, previous button values, integral) is stored in the object.
- **State machine:** OFF → STANDBY (main switch on) → ACTIVE (Set or Resume). Brake → STANDBY. Main switch off → OFF.
- **Edge detection:** a button held for 0.5 s must count only once. `_rising()` compares this cycle with the previous one.
- **PI controller with anti-windup:** P reacts to the current speed error. I removes the remaining error against driving resistance. The integral is limited and reset on deactivation, so it doesn't "wind up".
- **Closed loop / plant model:** `Vehicle` simulates the car, the same way a HIL (hardware-in-the-loop) system simulates the vehicle around a real ECU.
- **Golden traces:** recorded, approved results. A regression test compares new runs against them with small tolerances.
- **Why three test levels:** unit tests find *where* a bug is. Requirement tests prove the *functions* are correct. Regression tests detect *any* unintended change.

## Part H – Add it to your CV

Projects section:

> **Automated Regression Testing for a Simulated Cruise Control ECU** (Python, pytest, Azure DevOps, GitHub Actions) · github.com/<your-user>/realtime-regression-testing
> - Built a cyclic (10 ms) cruise control ECU simulation with a vehicle plant model and JSON test scenarios.
> - Designed 43 automated unit, requirement-based and golden-trace regression tests in pytest, integrated into CI pipelines (Azure DevOps, GitHub Actions).
> - Practised the full QA cycle: problem reports, fixes with verification tests, and patch releases with a release checklist.

Skills to add: **pytest, regression testing, test automation, CI/CD, Azure DevOps Pipelines & Boards, problem reports.**
