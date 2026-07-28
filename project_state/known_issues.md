# Known Issues

## Active Issues

### Runtime Behavior Does Not Exist Yet

Status: Open

The project contains a package skeleton, but no article collection behavior exists yet. `collector.cli.main()` is only a placeholder that returns success.

### Workspace Is Not a Git Repository

Status: Open

The current workspace did not report as a Git repository when checked. Version control should be initialized or connected before serious implementation work if the user wants change history.

### Optional Dev Tools May Not Be Installed

Status: Open

`pyproject.toml` documents optional `pytest`, `ruff`, and `mypy` extras, but those tools have not been installed or required for the current skeleton checks.

### Central Logging Setup Does Not Exist Yet

Status: Open

`collector.logging` is still a placeholder. The next planned micro-task should define logging setup for CLI entry points while keeping imports side-effect free.

## Risks

- API design may drift if service boundaries are not established before concrete HTTP code.
- Documentation can become stale if project-state files are not updated after each micro-task.
- Beginner-focused comments can become noisy if they explain trivial syntax instead of design intent.
