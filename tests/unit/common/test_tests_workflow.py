"""The CI test matrix must track the supported Python versions and stay offline."""

import re
import tomllib
from pathlib import Path

from ruamel.yaml import YAML

ROOT = Path(__file__).resolve().parents[3]


def _workflow() -> dict:
    return YAML(typ="safe").load(ROOT / ".github" / "workflows" / "tests.yml")


def _project() -> dict:
    with (ROOT / "pyproject.toml").open("rb") as file:
        return tomllib.load(file)["project"]


def _version_key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def test_matrix_matches_supported_python_versions() -> None:
    project = _project()
    matrix = _workflow()["jobs"]["test"]["strategy"]["matrix"]["python-version"]
    assert all(isinstance(version, str) for version in matrix), "quote versions so 3.10 is not read as 3.1"
    classified = [
        classifier.rsplit(" :: ", 1)[1]
        for classifier in project["classifiers"]
        if re.fullmatch(r"Programming Language :: Python :: 3\.\d+", classifier)
    ]
    assert sorted(matrix, key=_version_key) == sorted(classified, key=_version_key)
    minimum = re.search(r">=\s*(\d+\.\d+)", project["requires-python"]).group(1)
    assert min(matrix, key=_version_key) == minimum


def test_workflows_pin_one_exact_uv_version() -> None:
    pins = set()
    for path in sorted((ROOT / ".github" / "workflows").glob("*.yml")):
        for job in YAML(typ="safe").load(path)["jobs"].values():
            for step in job.get("steps", []):
                if step.get("uses", "").startswith("astral-sh/setup-uv@"):
                    pins.add((step["uses"], step["with"]["version"]))
    assert len(pins) == 1, f"bump setup-uv and uv together in every workflow: {sorted(pins)}"
    ((_, version),) = pins
    assert re.fullmatch(r"\d+\.\d+\.\d+", version), "pin an exact uv version, not a range or 'latest'"


def test_workflow_is_read_only_and_never_selects_lab_tests() -> None:
    workflow = _workflow()
    assert workflow["permissions"] == {"contents": "read"}
    assert workflow["on"]["push"]["branches"] == ["master"]
    assert "pull_request" in workflow["on"]
    assert workflow["concurrency"]["cancel-in-progress"] == "${{ github.event_name == 'pull_request' }}"
    commands = [step.get("run", "") for job in workflow["jobs"].values() for step in job["steps"]]
    assert "uv run pytest" in commands
    assert "uv run ruff check pyfortinet tests" in commands
    assert "uv run ruff format --check pyfortinet tests" in commands
    assert not any("tests/lab" in command or "lab-test" in command for command in commands)
