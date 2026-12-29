"""Smoke tests for the GUI-free parts of Trixie DevSuite.

``cli`` and ``updater.engine`` are stdlib-only by design, so they can be
imported and exercised without PySide6, qtawesome, or a display. ``main``
(the PySide6 GUI) is intentionally not imported here.
"""

from __future__ import annotations

import os
import tomllib
from pathlib import Path

import pytest

import cli
from updater.engine import UpdateManager, UpdateResult

REPO_ROOT = Path(__file__).resolve().parent.parent


def make_project(root: Path, name: str, body: str = "") -> Path:
    project = root / name
    project.mkdir(parents=True)
    (project / "pyproject.toml").write_text(body, encoding="utf-8")
    return project


# ---------------------------------------------------------------------------
# cli: project discovery and metadata
# ---------------------------------------------------------------------------


def test_discover_projects_finds_projects_and_skips_excluded(tmp_path: Path) -> None:
    alpha = make_project(tmp_path, "alpha")
    beta = make_project(tmp_path, "beta")
    make_project(tmp_path, ".venv")  # excluded folder, must be skipped
    (tmp_path / "not-a-project").mkdir()  # no pyproject.toml

    found = cli.discover_projects([tmp_path])

    assert found == [alpha.resolve(), beta.resolve()]


def test_discover_projects_tolerates_missing_root(tmp_path: Path) -> None:
    assert cli.discover_projects([tmp_path / "does-not-exist"]) == []


def test_read_metadata_parses_dependencies_and_scripts(tmp_path: Path) -> None:
    project = make_project(
        tmp_path,
        "demo",
        '[project]\nname = "demo"\ndependencies = ["psutil"]\n'
        '[project.scripts]\ndemo = "demo:main"\n',
    )

    dependencies, scripts = cli.read_metadata(project)

    assert dependencies == ["psutil"]
    assert scripts == {"demo": "demo:main"}


def test_read_metadata_missing_file_returns_empty(tmp_path: Path) -> None:
    assert cli.read_metadata(tmp_path) == ([], {})


def test_find_environment_python(tmp_path: Path) -> None:
    project = make_project(tmp_path, "demo")
    assert cli.find_environment_python(project) is None

    scripts = "Scripts" if os.name == "nt" else "bin"
    executable = "python.exe" if os.name == "nt" else "python"
    python = project / ".venv" / scripts / executable
    python.parent.mkdir(parents=True)
    python.touch()

    assert cli.find_environment_python(project) == python


def test_choose_project_by_name_and_path(tmp_path: Path) -> None:
    alpha = make_project(tmp_path, "alpha")
    projects = cli.discover_projects([tmp_path])

    assert cli.choose_project(projects, "ALPHA") == alpha.resolve()
    assert cli.choose_project(projects, str(alpha)) == alpha.resolve()
    assert cli.choose_project(projects, "missing") is None


# ---------------------------------------------------------------------------
# cli: argument parsing and entry point
# ---------------------------------------------------------------------------


def test_parser_accepts_known_commands() -> None:
    parser = cli.build_parser()
    assert parser.parse_args(["dashboard"]).command == "dashboard"
    assert parser.parse_args(["projects"]).command == "projects"
    args = parser.parse_args(["--root", "/tmp", "details", "demo"])
    assert args.command == "details"
    assert args.project == "demo"


def test_main_projects_and_dashboard_return_zero(tmp_path: Path) -> None:
    make_project(tmp_path, "alpha")
    assert cli.main(["--root", str(tmp_path), "projects"]) == 0
    assert cli.main(["--root", str(tmp_path), "dashboard"]) == 0


# ---------------------------------------------------------------------------
# updater: version comparison (no network, no git)
# ---------------------------------------------------------------------------


def test_version_tuple_parsing() -> None:
    assert UpdateManager._version_tuple("1.0.2") == (1, 0, 2)
    assert UpdateManager._version_tuple("v1.2.0") == (1, 2, 0)
    with pytest.raises(ValueError):
        UpdateManager._version_tuple("not-a-version")


def test_is_newer() -> None:
    assert UpdateManager._is_newer("v1.0.3", "1.0.2") is True
    assert UpdateManager._is_newer("v1.0.2", "1.0.2") is False
    assert UpdateManager._is_newer("v0.9.9", "1.0.2") is False


def test_update_manager_defaults(tmp_path: Path) -> None:
    manager = UpdateManager(
        "1.0.2",
        repo_path=tmp_path,
        github_repository="Trixiemisheen/trixie-devsuite",
    )
    assert manager.is_source is True
    assert manager.is_executable is False
    assert manager.github_repository == "Trixiemisheen/trixie-devsuite"

    result = UpdateResult(available=False, message="up to date")
    assert result.safe_to_install is False
    assert result.commits == 0


# ---------------------------------------------------------------------------
# Repository metadata sanity
# ---------------------------------------------------------------------------


def test_pyproject_metadata_is_truthful() -> None:
    with (REPO_ROOT / "pyproject.toml").open("rb") as handle:
        project = tomllib.load(handle)["project"]

    assert project["name"] == "trixie-devsuite"
    assert project["description"] != "Add your description here"
    # cli.APP_VERSION and pyproject must not drift apart.
    assert project["version"] == cli.APP_VERSION
