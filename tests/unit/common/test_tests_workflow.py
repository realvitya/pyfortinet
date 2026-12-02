"""The CI test workflow must cover the supported Python range and run only offline suites."""

import importlib.util
import re
import shlex
from pathlib import Path

from invoke import MockContext, Result
from ruamel.yaml import YAML

ROOT = Path(__file__).resolve().parents[3]
WORKFLOW = ROOT / ".github" / "workflows" / "tests.yml"
OFFLINE_SUITES = {"tests/unit", "tests/transport"}


def _workflow() -> dict:
    return YAML(typ="safe").load(WORKFLOW)


def _version_key(version: str) -> tuple:
    return tuple(int(part) for part in version.split("."))


def _minimum_python() -> str:
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    match = re.search(r'^requires-python\s*=\s*">=\s*(\d+\.\d+)', pyproject, re.MULTILINE)
    assert match, "requires-python must state a lower bound"
    return match.group(1)


def _invoke_test_command() -> str:
    spec = importlib.util.spec_from_file_location("project_tasks", ROOT / "tasks.py")
    tasks = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tasks)
    context = MockContext(run=Result())
    tasks.test(context)
    return context.run.call_args.args[0]


def test_matrix_covers_minimum_and_a_newer_python() -> None:
    versions = _workflow()["jobs"]["test"]["strategy"]["matrix"]["python-version"]
    assert all(isinstance(version, str) for version in versions), "quote versions so 3.10 is not read as 3.1"
    assert min(versions, key=_version_key) == _minimum_python()
    assert _version_key(max(versions, key=_version_key)) > _version_key(_minimum_python())


def test_workflow_is_read_only_and_never_selects_lab_tests() -> None:
    workflow = _workflow()
    assert workflow["permissions"] == {"contents": "read"}
    assert workflow["on"]["push"]["branches"] == ["master"]
    assert "pull_request" in workflow["on"]
    steps = [step for job in workflow["jobs"].values() for step in job["steps"]]
    commands = [step.get("run", "") for step in steps]
    assert "uv sync --locked" in commands
    assert "uv run invoke test" in commands
    for command in commands:
        assert "tests/lab" not in command
        assert "lab-test" not in command
        assert "lab_config" not in command
    assert not any("secrets." in str(step) for step in steps)


def test_invoke_test_default_selects_only_offline_suites() -> None:
    tokens = shlex.split(_invoke_test_command())
    targets = {token for token in tokens if token.startswith("tests")}
    assert targets == OFFLINE_SUITES
    assert "--lab_config" not in tokens
