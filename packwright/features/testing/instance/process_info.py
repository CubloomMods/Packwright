from dataclasses import dataclass


@dataclass(frozen=True)
class ProcessInfo:
    """A running process."""

    pid: int
    name: str
    command_line: str
