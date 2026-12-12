# Release / Patch Checklist

Use this list before every release (e.g. v1.1.0) or patch (e.g. v1.0.1).

## 1. Before the release
- [ ] All planned changes are merged into `main`
- [ ] Every fixed problem report is linked to its fix (commit or pull request)
- [ ] `CHANGELOG.md` is updated with the new version and its changes
- [ ] Version number updated in `src/ecu_sim/__init__.py` and `pyproject.toml`

## 2. Testing
- [ ] Full test suite passes locally: `pytest`
- [ ] CI pipeline is green (GitHub Actions and/or Azure DevOps)
- [ ] Regression tests pass **without** regenerating golden traces
- [ ] If golden traces were updated: every change was reviewed with `git diff tests/golden` and explained in the changelog
- [ ] Timing test (REQ-06) passes

## 3. Release
- [ ] Create a tag: `git tag -a v1.0.1 -m "Patch v1.0.1"` and `git push --tags`
- [ ] Create a release on GitHub (or Azure DevOps) with the changelog text

## 4. After the release
- [ ] Close the fixed problem reports
- [ ] Note any open known issues in the release text
