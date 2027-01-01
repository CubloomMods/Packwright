import os
import subprocess
from collections.abc import Callable
from pathlib import Path

from packwright.core.constants.devpack import NOT_THE_MOD
from packwright.core.errors import DevpackError
from packwright.features.devpack.project import Project


class ProjectBuilder:
    """Builds your own mods with their Gradle wrapper and picks the jar each one made."""

    def __init__(self, call: Callable[..., int] = subprocess.call) -> None:
        """`call` runs a command and returns its exit code; tests pass a fake."""
        self.call = call

    def build(self, project: Project) -> Path:
        """Runs the project's task, then returns its newest jar. Raises when the build fails or leaves no jar."""
        wrapper = project.path / ('gradlew.bat' if os.name == 'nt' else 'gradlew')
        if not wrapper.is_file():
            raise DevpackError(f'{project.name}: no Gradle wrapper in {project.path}')
        print(f'building {project.name} ({project.task})', flush=True)
        if self.call([str(wrapper), project.task, '-q'], cwd=project.path) != 0:
            raise DevpackError(f'{project.name}: gradlew {project.task} failed')
        jars = [jar for jar in project.path.glob(project.jar) if not jar.name.endswith(NOT_THE_MOD)]
        if not jars:
            raise DevpackError(f'{project.name}: no jar matches {project.jar}')
        return max(jars, key=lambda jar: jar.stat().st_mtime)
