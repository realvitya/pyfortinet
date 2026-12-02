"""The CI workflow must track the supported Python versions, stay offline, and lint all files."""

import importlib.util
import re
import shlex
import tomllib
from pathlib import Path

from invoke import MockContext, Result
from ruamel.yaml import YAML

ROOT = Path(__file__).resolve().parents[3]
WORKFLOW = ROOT / ".github" / "workflows" / "tests.yml"
PRE_COMMIT_CONFIG = ROOT / ".pre-commit-config.yaml"
RUFF_HOOK_REPO = "https://github.com/astral-sh/ruff-pre-commit"
OFFLINE_SUITES = {"tests/unit", "tests/transport"}


def _workflow() -> dict:
    return YAML(typ="safe").load(WORKFLOW)


def _project() -> dict:
    with (ROOT / "pyproject.toml").open("rb") as file:
        return tomllib.load(file)["project"]


def _version_key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def _invoke_task_command(name: str, **kwargs) -> str:
    spec = importlib.util.spec_from_file_location("project_tasks", ROOT / "tasks.py")
    tasks = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tasks)
    context = MockContext(run=Result())
    getattr(tasks, name)(context, **kwargs)
    return context.run.call_args.args[0]


def _step_using(job: dict, action: str) -> dict:
    return next(step for step in job["steps"] if step.get("uses", "").startswith(f"{action}@"))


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
    tokens = shlex.split(_invoke_task_command("test"))
    targets = {token for token in tokens if token.startswith("tests")}
    assert targets == OFFLINE_SUITES
    assert "--lab_config" not in tokens


def test_lint_job_runs_pre_commit_on_all_files() -> None:
    commands = [step.get("run", "") for step in _workflow()["jobs"]["lint"]["steps"]]
    assert commands.index("uv sync --locked") < commands.index("uv run invoke lint --all-files")
    assert shlex.split(_invoke_task_command("lint", all_files=True)) == ["pre-commit", "run", "--all-files"]


def test_lint_job_setup_matches_test_job() -> None:
    jobs = _workflow()["jobs"]
    for action in ("actions/checkout", "astral-sh/setup-uv"):
        assert _step_using(jobs["lint"], action)["uses"] == _step_using(jobs["test"], action)["uses"]
    assert _step_using(jobs["lint"], "actions/checkout")["with"]["persist-credentials"] is False
    lint_uv = _step_using(jobs["lint"], "astral-sh/setup-uv")["with"]
    test_uv = _step_using(jobs["test"], "astral-sh/setup-uv")["with"]
    assert lint_uv["version"] == test_uv["version"]
    assert lint_uv["enable-cache"] is False
    assert isinstance(lint_uv["python-version"], str), "quote versions so 3.10 is not read as 3.1"


def test_ruff_hook_matches_locked_ruff() -> None:
    """pre-commit and `uv run ruff` must use the same ruff release, or they disagree on lint and format."""
    config = YAML(typ="safe").load(PRE_COMMIT_CONFIG)
    rev = next(repo["rev"] for repo in config["repos"] if repo["repo"] == RUFF_HOOK_REPO)
    lock = (ROOT / "uv.lock").read_text(encoding="utf-8")
    match = re.search(r'^\[\[package\]\]\nname = "ruff"\nversion = "([^"]+)"', lock, re.MULTILINE)
    assert match, "uv.lock must lock ruff"
    assert rev == f"v{match.group(1)}"
