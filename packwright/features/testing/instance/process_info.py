from dataclasses import dataclass


@dataclass(frozen=True)
class ProcessInfo:
    """A running program: its id, name and full command line."""

    pid: int
    name: str
    command_line: str
