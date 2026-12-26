from dataclasses import dataclass


@dataclass(frozen=True)
class ProcessInfo:
    """A running program: its id, name and full command line."""

    pid: int  # process id
    name: str  # program name, such as java.exe
    command_line: str  # everything it was started with
