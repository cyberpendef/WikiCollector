# Release Readiness Checklist

Before tagging a new release of WikiCollector, ensure the following checklist is completed.

## 1. Code Quality
- [ ] `python -m ruff check .` passes with zero violations.
- [ ] `python -m ruff format --check .` passes without needing changes.
- [ ] `python -m mypy collector tests main.py` passes with zero type errors.

## 2. Testing
- [ ] `python -m pytest tests/` passes with 100% test success.
- [ ] Manual smoke test: Run `python main.py collect "Python (programming language)"` and verify markdown output and SQLite index creation.
- [ ] Manual smoke test: Run `python main.py search "programming"` and verify correct search results.

## 3. Documentation
- [ ] `README.md` is up-to-date with current installation, usage, and limitation instructions.
- [ ] All public classes and functions have accurate docstrings.
- [ ] `CHANGELOG.md` is updated with all notable changes since the last release.
- [ ] Known limitations are explicitly mentioned in `project_state/known_issues.md` and `README.md`.

## 4. Packaging
- [ ] `pyproject.toml` version is bumped to the appropriate semantic version.
- [ ] `collector/__init__.py` version string matches `pyproject.toml`.
- [ ] `python -m pip install -e . --dry-run` builds without errors.

## 5. Handoff
- [ ] `AI_HANDOFF.md` correctly points to the next sprint/micro-task.
- [ ] `project_state/current_state.md` reflects the exact capabilities of this release.
- [ ] `project_state/file_manifest.md` correctly lists all files in the repository.
