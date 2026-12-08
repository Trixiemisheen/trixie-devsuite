<div align="center">

# Trixie DevSuite

### A focused Python workspace for creating, discovering, and managing projects

![Python 3.14 or newer](https://img.shields.io/badge/Python-3.14%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PySide6](https://img.shields.io/badge/PySide6-desktop%20UI-41CD52?style=for-the-badge&logo=qt&logoColor=white)
![uv powered](https://img.shields.io/badge/uv-powered-DE5FE9?style=for-the-badge)
![Windows](https://img.shields.io/badge/Platform-Windows-0078D4?style=for-the-badge&logo=windows&logoColor=white)

<p>
  <a href="#quick-start">Quick start</a> ·
  [Features](#features) ·
  <a href="#creating-a-project">Create a project</a> ·
  <a href="#development">Development</a>
</p>

</div>

> **Trixie DevSuite** is an offline-first PySide6 desktop workspace for Python
> developers. It brings project creation, environment discovery, package
> management, Git shortcuts, diagnostics, support tools, and an in-app manual
> together in one dashboard.

## Features

### Create and discover projects

- Create Basic Python, command-line, PySide6, FastAPI, and data-science projects.
- Choose the Python version, project location, and starter template.
- Receive rule-based package recommendations from the project type and idea.
- Initialize Git, `pyproject.toml`, the virtual environment, and `uv.lock`.
- Discover projects and environments in configurable folders and immediate
  subfolders.
- Pin favorite projects and reopen recent projects from the dashboard.

### Work inside projects

- Open a project folder, terminal, or VS Code.
- Run the project's `main.py` with its managed environment.
- Run `pytest` and `ruff` without freezing the GUI.
- View project metadata, Python version, environment health, Git branch, and
  changed-file count.
- Inspect installed packages, check for outdated dependencies, add or remove
  packages, and upgrade the project environment with `uv sync --upgrade`.
- Run an optional `pip-audit` security scan against a project's installed
  dependencies without changing the project automatically.
- Review Git status and recent history, then stage and commit changes.

### Monitor and troubleshoot

- View CPU and RAM percentages in the status bar and live dashboard chart.
- Track project count, selected branch, tool availability, refresh time, clock,
  and network status.
- Run system diagnostics and `uv sync` from the Troubleshooting page.
- Stream background command output and cancel long-running project operations.
- Use notifications and the activity log to follow important app actions.
- Use Panic Mode to run a safe diagnostics and workspace-refresh sequence.

### Settings, help, and support

- Choose Comfortable or Compact density and the Dev Cyan, Hacker Red, or
  Neon Sunset theme.
- Configure sidebar width, startup page, default project location and Python
  version, refresh behavior, and project search folders.
- Export and import portable JSON settings, including Developer Mode.
- Browse the searchable offline manual and open official online resources.
- Export a support report that excludes source code and credentials.
- Enable Developer Mode for runtime snapshots and advanced support tools.

## Requirements

- Python **3.14 or newer**
- [`uv`](https://docs.astral.sh/uv/) available on `PATH`
- A PySide6-compatible desktop environment

DevSuite currently targets Windows. Terminal integration also supports common
Linux and macOS terminal launchers where available.

## Quick start

### 1. Clone the repository

```powershell
git clone https://github.com/Trixiemisheen/trixie-devsuite.git
cd trixie-devsuite
```

### 2. Install dependencies

```powershell
uv sync
```

### 3. Launch DevSuite

```powershell
uv run python main.py
```

If a virtual environment is already activated and `uv` reports that
`VIRTUAL_ENV` does not match the project environment, use:

```powershell
uv run --active python main.py
```

Alternatively, run `deactivate` first and let `uv` select the project
environment automatically.

<details>
<summary>Run without uv</summary>

Install the dependencies declared in [`pyproject.toml`](pyproject.toml), then
run:

```powershell
python main.py
```

</details>

## Command-line dashboard

DevSuite also provides a terminal interface for quick navigation without
opening the PySide6 window. Start the interactive menu with:

```powershell
uv run devsuite
```

The menu provides workspace status, project discovery, project details,
installed-package inspection, outdated-package checks, dependency upgrades,
tests, linting, and `pip-audit` security scans. Direct commands are available
when you want a scriptable workflow:

```powershell
uv run devsuite dashboard
uv run devsuite projects
uv run devsuite packages C:\Users\You\Projects\my-project
uv run devsuite outdated my-project
uv run devsuite upgrade my-project
uv run devsuite audit my-project
```

Use `--root` to scan a different project folder. Repeat it to scan multiple
roots, for example `uv run devsuite --root D:\Work\Projects projects`.

## Creating a project

1. Select **New Project**.
2. Enter a name and choose a parent location.
3. Select a Python version and starter template.
4. Choose a project type and optionally describe the idea.
5. Review the recommended packages.
6. Select **Create Project**.

DevSuite uses `uv init`, `uv add`, and `uv sync` during setup. Keep `uv`
available on `PATH` before starting the wizard.

If an individual package fails, setup continues with the remaining packages and
reports the failed package names afterward.

## Dependency management and security scanning

Open **My Projects**, select a project, and choose **Dependencies** to inspect
the packages installed in its `.venv` or `venv` environment. The dependency
manager can check for outdated packages, add or remove a dependency, and run
`uv sync --upgrade` to update the project's lockfile and environment.

The **Security Scan** action uses `pip-audit` when it is available on `PATH`.
It scans the selected project's installed packages and displays advisory results
without installing tools or changing project files automatically. If
`pip-audit` is not available, DevSuite shows the command needed to install it
into the selected environment.

## Project discovery

By default, DevSuite searches the `Projects` folder in the user's home
directory. Add more locations under **Settings → Project search folders**, then
refresh **My Projects** or **Environments**.

## Keyboard shortcuts

| Shortcut | Action |
| --- | --- |
| `Ctrl+N` | New project |
| `Ctrl+1` | Dashboard |
| `Ctrl+2` | My Projects |
| `Ctrl+3` | Environments |
| `Ctrl+4` | Help |
| `Ctrl+5` | Troubleshooting |
| `Ctrl+6` | Support |
| `Ctrl+,` | Settings |
| `Ctrl+B` | Collapse or expand the sidebar |
| `Ctrl+Shift+M` | Notification center |
| `Ctrl+H` | Help and manual |

## Support-report privacy

Support reports do not include project source code or credentials. They may
include local executable paths, selected project paths, diagnostics, and recent
activity. Review the exported JSON before sharing it.

## Development

The current application entry point is [`main.py`](main.py).

Compile-check the source without launching the GUI:

```powershell
uv run python -m py_compile main.py
```

The application is currently organized as a single entry-point module. The
worker, dialog, page, and service boundaries are gradually being separated as
the feature set grows.

## Owner links

- [Website](https://trixiemisheen.site/)
- [Support center](https://trixiemisheen.site/support.html)
- [Privacy policy](https://trixiemisheen.site/privacy.html)
- [Telegram](https://t.me/Trixie_Misheen)
- [Instagram](https://instagram.com/trixiemisheen)
- [WhatsApp](https://wa.me/254791915925)
- [GitHub](https://github.com/trixiemisheen/)

## License

No license has been specified for this repository yet.
