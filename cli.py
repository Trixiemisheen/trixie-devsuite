"""Command-line dashboard for Trixie DevSuite.

The CLI stays independent from the PySide6 application so it can be used from a
terminal, an editor task, or a remote shell without starting the GUI.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path


APP_VERSION = "1.0.2"
EXCLUDED_FOLDERS = {".git", ".venv", "venv", "__pycache__", "node_modules"}


def default_roots() -> list[Path]:
    return [Path.home() / "Projects"]


def discover_projects(roots: list[Path]) -> list[Path]:
    projects: dict[str, Path] = {}
    for root in roots:
        try:
            if not root.is_dir():
                continue
            candidates = [root]
            candidates.extend(
                child
                for child in root.iterdir()
                if child.is_dir() and child.name not in EXCLUDED_FOLDERS
            )
            for candidate in candidates:
                if (candidate / "pyproject.toml").is_file():
                    resolved = candidate.resolve()
                    projects[str(resolved).casefold()] = resolved
        except OSError:
            continue
    return sorted(projects.values(), key=lambda project: project.name.casefold())


def find_environment_python(project: Path) -> Path | None:
    scripts = "Scripts" if os.name == "nt" else "bin"
    executable = "python.exe" if os.name == "nt" else "python"
    for folder_name in (".venv", "venv"):
        candidate = project / folder_name / scripts / executable
        if candidate.is_file():
            return candidate
    return None


def read_metadata(project: Path) -> tuple[list[str], dict[str, str]]:
    try:
        with (project / "pyproject.toml").open("rb") as handle:
            data = tomllib.load(handle)
    except (OSError, ValueError):
        return [], {}
    project_table = data.get("project", {})
    return (
        list(project_table.get("dependencies") or []),
        dict(project_table.get("scripts") or {}),
    )


def git_value(project: Path, *arguments: str) -> str:
    git = shutil.which("git")
    if not git:
        return "Git unavailable"
    try:
        result = subprocess.run(
            [git, *arguments],
            cwd=project,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return "Unavailable"
    return (result.stdout or result.stderr).strip() or "None"


def print_dashboard(roots: list[Path]) -> list[Path]:
    projects = discover_projects(roots)
    environments = sum(
        find_environment_python(project) is not None for project in projects
    )
    ready = sum(
        (project / "main.py").is_file()
        and find_environment_python(project) is not None
        for project in projects
    )
    print("\nTrixie DevSuite CLI")
    print(f"Version: {APP_VERSION}")
    print("=" * 58)
    print(f"Search roots:       {', '.join(str(root) for root in roots)}")
    print(f"Projects discovered: {len(projects)}")
    print(f"Environments found:  {environments}")
    print(f"Projects ready:      {ready}")
    print(f"Python:              {sys.version.split()[0]}")
    print(f"uv:                  {shutil.which('uv') or 'not found'}")
    print(f"Git:                 {shutil.which('git') or 'not found'}")
    print(f"pip-audit:           {shutil.which('pip-audit') or 'not found'}")
    print()
    return projects


def print_projects(projects: list[Path]) -> None:
    if not projects:
        print("No projects found. Add a search root or create a project first.")
        return
    for index, project in enumerate(projects, 1):
        environment = find_environment_python(project)
        state = "ready" if environment and (project / "main.py").is_file() else "needs setup"
        print(f"{index:>2}. {project.name:<28} {state:<12} {project}")


def choose_project(projects: list[Path], requested: str | None = None) -> Path | None:
    if requested:
        candidate = Path(requested).expanduser()
        if candidate.is_dir() and (candidate / "pyproject.toml").is_file():
            return candidate.resolve()
        matches = [project for project in projects if project.name.casefold() == requested.casefold()]
        if len(matches) == 1:
            return matches[0]
        print(f"Project not found: {requested}")
        return None

    if not projects:
        print("No projects available.")
        return None
    print_projects(projects)
    while True:
        value = input("Select a project number, or press Enter to cancel: ").strip()
        if not value:
            return None
        try:
            index = int(value) - 1
            if 0 <= index < len(projects):
                return projects[index]
        except ValueError:
            pass
        print("Enter a valid project number.")


def run_command(command: list[str], project: Path) -> int:
    print(f"\n$ {' '.join(str(part) for part in command)}\n")
    try:
        result = subprocess.run(
            command,
            cwd=project,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except OSError as error:
        print(f"Could not run command: {error}")
        return 1
    return result.returncode


def project_details(project: Path) -> int:
    dependencies, scripts = read_metadata(project)
    environment = find_environment_python(project)
    print(f"\n{project.name}")
    print("=" * len(project.name))
    print(f"Path:         {project}")
    print(f"Environment:  {environment or 'not found'}")
    print(f"Git branch:   {git_value(project, 'branch', '--show-current')}")
    print(f"Changed files:{len(git_value(project, 'status', '--short').splitlines()) if git_value(project, 'status', '--short') != 'None' else 0}")
    print(f"Dependencies: {len(dependencies)}")
    print(f"Scripts:      {', '.join(scripts) or 'none'}")
    return 0


def dependency_command(project: Path, action: str) -> int:
    uv = shutil.which("uv")
    python_executable = find_environment_python(project)
    if not uv:
        print("uv is not available on PATH.")
        return 127
    if not python_executable:
        print("No .venv or venv environment was found. Run `uv sync` first.")
        return 1
    commands = {
        "list": [uv, "pip", "list", "--python", str(python_executable)],
        "outdated": [uv, "pip", "list", "--outdated", "--python", str(python_executable)],
        "upgrade": [uv, "sync", "--directory", str(project), "--upgrade"],
    }
    return run_command(commands[action], project)


def security_scan(project: Path) -> int:
    scanner = shutil.which("pip-audit")
    python_executable = find_environment_python(project)
    if not python_executable:
        print("No .venv or venv environment was found. Run `uv sync` first.")
        return 1
    if not scanner:
        print("pip-audit is not available on PATH.")
        print(f"Install it with: {python_executable} -m pip install pip-audit")
        return 127

    environment_root = python_executable.parent.parent
    candidates = [
        environment_root / "Lib" / "site-packages",
        *environment_root.glob("lib/python*/site-packages"),
    ]
    site_packages = next((path for path in candidates if path.is_dir()), None)
    if site_packages is None:
        print("Could not locate the selected environment's site-packages folder.")
        return 1
    return run_command(
        [scanner, "--path", str(site_packages), "--format", "columns"],
        project,
    )


def interactive_menu(roots: list[Path]) -> int:
    while True:
        print("\nTrixie DevSuite")
        print("1. Dashboard")
        print("2. List projects")
        print("3. Project details")
        print("4. Installed packages")
        print("5. Check outdated packages")
        print("6. Upgrade all dependencies")
        print("7. Run security scan")
        print("8. Run tests")
        print("9. Run lint")
        print("0. Exit")
        choice = input("Choose an action: ").strip()
        projects = discover_projects(roots)
        if choice == "0":
            return 0
        if choice == "1":
            print_dashboard(roots)
        elif choice == "2":
            print_projects(projects)
        elif choice in {"3", "4", "5", "6", "7", "8", "9"}:
            project = choose_project(projects)
            if not project:
                continue
            if choice == "3":
                project_details(project)
            elif choice == "4":
                dependency_command(project, "list")
            elif choice == "5":
                dependency_command(project, "outdated")
            elif choice == "6":
                dependency_command(project, "upgrade")
            elif choice == "7":
                security_scan(project)
            elif choice == "8":
                run_command([shutil.which("uv") or "uv", "run", "pytest"], project)
            elif choice == "9":
                run_command([shutil.which("uv") or "uv", "run", "ruff", "check", "."], project)
        else:
            print("Choose a number from 0 to 9.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="devsuite",
        description="Navigate Trixie DevSuite from a terminal.",
    )
    parser.add_argument(
        "--root",
        action="append",
        type=Path,
        help="Project search root. May be supplied more than once.",
    )
    subparsers = parser.add_subparsers(dest="command")
    subparsers.add_parser("menu", help="Open the interactive terminal menu.")
    subparsers.add_parser("dashboard", help="Show workspace health and tool status.")
    subparsers.add_parser("projects", help="List discovered projects.")

    project_parser = subparsers.add_parser("details", help="Show project details.")
    project_parser.add_argument("project", help="Project path or exact project name.")

    for name, help_text in (
        ("packages", "List installed packages."),
        ("outdated", "List packages with available updates."),
        ("upgrade", "Upgrade the project's lockfile and environment."),
        ("audit", "Scan installed packages with pip-audit."),
        ("test", "Run the project's pytest suite."),
        ("lint", "Run ruff against the project."),
    ):
        command_parser = subparsers.add_parser(name, help=help_text)
        command_parser.add_argument("project", help="Project path or exact project name.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    roots = [root.expanduser() for root in (args.root or default_roots())]

    if args.command in (None, "menu"):
        return interactive_menu(roots)
    if args.command == "dashboard":
        print_dashboard(roots)
        return 0
    if args.command == "projects":
        print_projects(discover_projects(roots))
        return 0

    projects = discover_projects(roots)
    project = choose_project(projects, args.project)
    if not project:
        return 1
    if args.command == "details":
        return project_details(project)
    if args.command in {"packages", "outdated", "upgrade"}:
        return dependency_command(project, args.command)
    if args.command == "audit":
        return security_scan(project)
    if args.command == "test":
        return run_command([shutil.which("uv") or "uv", "run", "pytest"], project)
    if args.command == "lint":
        return run_command([shutil.which("uv") or "uv", "run", "ruff", "check", "."], project)
    parser.error(f"Unsupported command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
