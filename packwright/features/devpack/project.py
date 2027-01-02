from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Project:
    """A mod you build yourself."""

    name: str  # what a flavour and `--with` call it
    path: Path  # its repository
    task: str  # the Gradle task that makes its jar
    jar: str  # glob, from `path`, of the jars that task writes
