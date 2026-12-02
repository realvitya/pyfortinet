"""Task"""

from typing import Literal

from pydantic import field_validator

from pyfortinet.fmg_api import FMGObject


class TaskLineHistory(FMGObject):
    """Task line history"""

    detail: str
    name: str
    percent: int
    vdom: str | None = None


TASK_SRC = Literal[
    "device manager",
    "security console",
    "global object",
    "config installation",
    "script installation",
    "check point",
    "import objects",
    "import interfaces and zones",
    "import policy",
    "ems policy",
    "policy check",
    "assignment",
    "object assignment",
    "cloning package",
    "certificate enrollment",
    "install objects",
    "unknown",
    "install device",
    "fwm",
    "integrity check",
    "cloning policy block",
    "import config",
    "generate controllers",
]

TASK_STATE = Literal[
    "pending",
    "running",
    "cancelling",
    "cancelled",
    "done",
    "error",
    "aborting",
    "aborted",
    "warning",
    "to_continue",
    "unknown",
]


class TaskLine(FMGObject):
    """Task line object"""

    detail: str | None = None
    end_tm: int | None = 0
    err: int | None = 0
    history: list[TaskLineHistory] | None
    ip: str | None = None
    name: str
    oid: int | None = 0
    percent: int | None = 0
    start_tm: int | None = 0
    state: TASK_STATE
    vdom: str | None = None

    @field_validator("state", mode="before")
    def validate_src(cls, v: int) -> TASK_STATE:
        return TASK_STATE.__dict__.get("__args__")[v] if isinstance(v, int) else v


class Task(FMGObject):
    """Task class"""

    _url = "/task/task"

    adom: int | None
    end_tm: int | None
    flags: int | None
    id: int | None
    line: list[TaskLine] | None
    num_done: int | None = 0
    num_err: int | None = 0
    num_lines: int | None = 0
    num_warn: int | None = 0
    percent: int | None = 0
    pid: int | None = 0
    src: TASK_SRC = "device manager"
    start_tm: int | None = 0
    state: TASK_STATE = "pending"
    title: str = ""
    tot_percent: int | None = 0
    user: str = ""

    @field_validator("src", mode="before")
    def validate_src(cls, v: int) -> TASK_SRC:
        return TASK_SRC.__dict__.get("__args__")[v] if isinstance(v, int) else v

    @field_validator("state", mode="before")
    def validate_state(cls, v: int) -> TASK_STATE:
        return TASK_STATE.__dict__.get("__args__")[v] if isinstance(v, int) else v
